import shutil
from pathlib import Path

import joblib
import pytest
from fastapi.testclient import TestClient

from api import model_registry, state
from api.main import _get_cors_origins, app
from predictive_maintenance.data.cmapss import load_cmapss


def _fd001_engine_rows(engine_id: int = 1, n_cycles: int = 10) -> list[dict[str, float]]:
    _, test_df, _ = load_cmapss("FD001", data_dir="data/raw")
    sub = test_df[test_df["engine_id"] == engine_id].sort_values("cycle").iloc[:n_cycles]
    rows: list[dict[str, float]] = []
    for _, r in sub.iterrows():
        d = r.to_dict()
        features = {k: float(v) for k, v in d.items() if k not in ("engine_id", "cycle")}
        rows.append(features)
    return rows


@pytest.fixture(autouse=True)
def _clean_api_state():
    state.reset_state()
    yield
    state.reset_state()


def test_n_jobs_one_in_memory_matches_original_predictions():
    model_path = Path("artifacts/FD001/FD001_best_model.pkl")
    mtime_before = model_path.stat().st_mtime_ns
    direct_pipeline = joblib.load(model_path)

    _, test_df, _ = load_cmapss("FD001", data_dir="data/raw")
    hist = test_df[test_df["engine_id"] == 1].sort_values("cycle").iloc[:5][
        direct_pipeline.required_columns
    ]
    expected = float(direct_pipeline.predict_latest(hist).loc[0, "predicted_RUL"])

    model_registry.load_artifacts()
    entry = model_registry.get_entry("FD001")
    assert entry.pipeline.estimator.n_jobs == 1
    assert model_path.stat().st_mtime_ns == mtime_before

    actual = float(entry.pipeline.predict_latest(hist).loc[0, "predicted_RUL"])
    assert actual == pytest.approx(expected, rel=1e-12, abs=1e-12)


def test_api_prediction_equals_direct_pipeline():
    direct_pipeline = joblib.load("artifacts/FD001/FD001_best_model.pkl")
    _, test_df, _ = load_cmapss("FD001", data_dir="data/raw")
    # Engine 12 has 217 cycles, covering 1, 5, 100, and 200
    hist_df = test_df[test_df["engine_id"] == 12].sort_values("cycle").iloc[:200][
        direct_pipeline.required_columns
    ]
    rows = _fd001_engine_rows(engine_id=12, n_cycles=200)
    check_cycles = {1, 5, 100, 200}

    with TestClient(app) as client:
        for cycle, features in enumerate(rows, start=1):
            resp = client.post(
                "/predict/",
                json={"subset_id": "FD001", "engine_id": 12, "cycle": cycle, "features": features},
            )
            assert resp.status_code == 200
            if cycle in check_cycles:
                body = resp.json()
                expected = float(
                    direct_pipeline.predict_latest(hist_df.iloc[:cycle]).loc[0, "predicted_RUL"]
                )
                assert body["subset_id"] == "FD001"
                assert body["engine_id"] == 12
                assert body["cycle"] == cycle
                assert body["predicted_rul"] == pytest.approx(expected, rel=1e-12, abs=1e-12)


def test_cycle_one_resets_engine_history():
    rows = _fd001_engine_rows(engine_id=1, n_cycles=3)

    with TestClient(app) as client:
        for cycle, features in enumerate(rows, start=1):
            r = client.post(
                "/predict/",
                json={"engine_id": 1, "cycle": cycle, "features": features},
            )
            assert r.status_code == 200

        # Cycle 1 again resets history
        r_reset = client.post(
            "/predict/",
            json={"engine_id": 1, "cycle": 1, "features": rows[0]},
        )
        assert r_reset.status_code == 200
        assert len(state.engine_history[("FD001", 1)]) == 1
        assert state.engine_store[("FD001", 1)]["last_cycle"] == 1


def test_gap_duplicate_and_invalid_payload_return_422_without_corrupting_history():
    rows = _fd001_engine_rows(engine_id=1, n_cycles=4)
    direct_pipeline = joblib.load("artifacts/FD001/FD001_best_model.pkl")
    _, test_df, _ = load_cmapss("FD001", data_dir="data/raw")
    hist_3 = test_df[test_df["engine_id"] == 1].sort_values("cycle").iloc[:3][
        direct_pipeline.required_columns
    ]
    expected_3 = float(direct_pipeline.predict_latest(hist_3).loc[0, "predicted_RUL"])

    with TestClient(app) as client:
        # Engine with no history starting at cycle 2 -> 422 expected_cycle=1
        r_no_init = client.post(
            "/predict/",
            json={"engine_id": 1, "cycle": 2, "features": rows[1]},
        )
        assert r_no_init.status_code == 422
        assert r_no_init.json()["detail"]["expected_cycle"] == 1
        assert ("FD001", 1) not in state.engine_history

        # Send valid cycles 1 and 2
        assert client.post("/predict/", json={"engine_id": 1, "cycle": 1, "features": rows[0]}).status_code == 200
        assert client.post("/predict/", json={"engine_id": 1, "cycle": 2, "features": rows[1]}).status_code == 200

        # Gap (cycle 4) -> 422 with expected_cycle=3
        r_gap = client.post("/predict/", json={"engine_id": 1, "cycle": 4, "features": rows[3]})
        assert r_gap.status_code == 422
        assert r_gap.json()["detail"]["expected_cycle"] == 3

        # Duplicate (cycle 2) -> 422 with expected_cycle=3
        r_dup = client.post("/predict/", json={"engine_id": 1, "cycle": 2, "features": rows[1]})
        assert r_dup.status_code == 422
        assert r_dup.json()["detail"]["expected_cycle"] == 3

        # Bad features on cycle 1 must NOT wipe existing history 1..2
        bad_features = dict(rows[0])
        bad_features.pop("sensor_02")
        r_bad_reset = client.post("/predict/", json={"engine_id": 1, "cycle": 1, "features": bad_features})
        assert r_bad_reset.status_code == 422
        assert len(state.engine_history[("FD001", 1)]) == 2

        # Next valid cycle 3 still succeeds and matches clean 3-cycle prediction
        r_ok3 = client.post("/predict/", json={"engine_id": 1, "cycle": 3, "features": rows[2]})
        assert r_ok3.status_code == 200
        assert r_ok3.json()["predicted_rul"] == pytest.approx(expected_3, rel=1e-12, abs=1e-12)


def test_unknown_subset_returns_404_and_model_info_contract():
    rows = _fd001_engine_rows(engine_id=1, n_cycles=1)

    with TestClient(app) as client:
        r_pred = client.post(
            "/predict/",
            json={"subset_id": "FD999", "engine_id": 1, "cycle": 1, "features": rows[0]},
        )
        assert r_pred.status_code == 404

        r_info_bad = client.get("/model/info", params={"subset_id": "FD999"})
        assert r_info_bad.status_code == 404

        r_eng_bad = client.get("/engines/", params={"subset_id": "FD999"})
        assert r_eng_bad.status_code == 404

        r_info = client.get("/model/info")
        assert r_info.status_code == 200
        info = r_info.json()
        assert info["subset_id"] == "FD001"
        assert "FD001" in info["loaded_subsets"]
        assert info["model_loaded"] is True
        assert info["rul_cap"] is None
        assert info["risk_thresholds"] == {"CRITICAL": 30, "WARNING": 60}
        assert "sensor_02" in info["required_sensors"]
        assert len(info["required_sensors"]) == 15
        assert info["metadata"]["model_name"] == "ExtraTrees"


def test_two_subsets_same_engine_id_never_share_history(tmp_path: Path, monkeypatch):
    for sub in ("FD001", "FD002"):
        sub_dir = tmp_path / sub
        sub_dir.mkdir(parents=True)
        shutil.copy2("artifacts/FD001/FD001_best_model.pkl", sub_dir / f"{sub}_best_model.pkl")
        shutil.copy2("artifacts/FD001/FD001_metadata.json", sub_dir / f"{sub}_metadata.json")

    monkeypatch.setenv("ARTIFACTS_DIR", str(tmp_path))
    rows = _fd001_engine_rows(engine_id=1, n_cycles=3)

    with TestClient(app) as client:
        for cycle in (1, 2, 3):
            assert client.post(
                "/predict/",
                json={"subset_id": "FD001", "engine_id": 1, "cycle": cycle, "features": rows[cycle - 1]},
            ).status_code == 200

        # Engine 1 in FD002 starts independently at cycle 1
        assert client.post(
            "/predict/",
            json={"subset_id": "FD002", "engine_id": 1, "cycle": 1, "features": rows[0]},
        ).status_code == 200

        assert len(state.engine_history[("FD001", 1)]) == 3
        assert len(state.engine_history[("FD002", 1)]) == 1

        all_engines = client.get("/engines/").json()
        assert len(all_engines) == 2
        fd002_only = client.get("/engines/", params={"subset_id": "FD002"}).json()
        assert len(fd002_only) == 1
        assert fd002_only[0]["subset_id"] == "FD002"
        assert fd002_only[0]["last_cycle"] == 1


def test_cors_origins_from_env(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://factory.example.com, http://127.0.0.1:5173")
    assert _get_cors_origins() == ["https://factory.example.com", "http://127.0.0.1:5173"]
