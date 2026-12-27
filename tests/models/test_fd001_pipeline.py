import warnings
from pathlib import Path

import joblib
import numpy as np
import pytest

from predictive_maintenance.data.cmapss import load_cmapss
from rul_pipeline import RULPipeline


@pytest.mark.parametrize("history_len", [1, 5, 100])
def test_fd001_pkl_predicts_for_history_lengths(history_len: int):
    model_path = Path("artifacts/FD001/FD001_best_model.pkl")
    data_dir = Path("data/raw")
    if not model_path.exists() or not (data_dir / "test_FD001.txt").exists():
        pytest.skip("FD001 model artifact or raw data not present")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        pipeline = joblib.load(model_path)

    assert len(caught) == 0, f"Unexpected warnings loading model: {[str(w.message) for w in caught]}"
    assert isinstance(pipeline, RULPipeline)

    _, test_df, _ = load_cmapss("FD001", data_dir=data_dir)
    engine_counts = test_df.groupby("engine_id")["cycle"].max()
    eligible_engines = engine_counts[engine_counts >= 100].index
    assert len(eligible_engines) > 0

    engine_id = int(eligible_engines[0])
    engine_df = (
        test_df[test_df["engine_id"] == engine_id]
        .sort_values("cycle")
        .iloc[:history_len]
        .copy()
    )
    input_df = engine_df[pipeline.required_columns]

    pred = pipeline.predict_latest(input_df)

    assert list(pred.columns) == ["engine_id", "cycle", "predicted_RUL"]
    assert len(pred) == 1
    assert int(pred.loc[0, "engine_id"]) == engine_id
    assert int(pred.loc[0, "cycle"]) == history_len
    rul = float(pred.loc[0, "predicted_RUL"])
    assert np.isfinite(rul)
    assert rul >= 0.0
