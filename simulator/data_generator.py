"""
C-MAPSS telemetry replay loader — reads official test trajectories from data/raw/.
"""

from pathlib import Path

from predictive_maintenance.data.cmapss import SENSOR_COLS, SETTING_COLS, load_cmapss

FEATURE_COLS = SETTING_COLS + SENSOR_COLS


def parse_engine_ids(raw: str | None) -> list[int] | None:
    """Parse a comma-separated list of engine IDs, returning None if empty."""
    if not raw or not raw.strip():
        return None
    return [int(part.strip()) for part in raw.split(",") if part.strip()]


def load_replay_trajectories(
    subset_id: str = "FD001",
    data_dir: str | Path = "data/raw",
    engine_ids: list[int] | None = None,
    num_engines: int = 12,
) -> dict[int, list[tuple[int, dict[str, float]]]]:
    """
    Load per-engine (cycle, features) trajectories from test_<subset_id>.txt.
    Every trajectory is sorted by cycle and verified to run consecutively from cycle 1.
    """
    _, test_df, _ = load_cmapss(subset=subset_id, data_dir=data_dir)
    available_ids = sorted(int(eid) for eid in test_df["engine_id"].unique())

    if engine_ids is not None:
        missing = [eid for eid in engine_ids if eid not in available_ids]
        if missing:
            raise ValueError(f"Engine IDs {missing} not found in {subset_id} test data.")
        selected_ids = list(engine_ids)
    else:
        if num_engines < 1:
            raise ValueError("num_engines must be >= 1.")
        selected_ids = available_ids[:num_engines]

    trajectories: dict[int, list[tuple[int, dict[str, float]]]] = {}
    for eid in selected_ids:
        sub = test_df[test_df["engine_id"] == eid].sort_values("cycle")
        cycles = [int(c) for c in sub["cycle"].tolist()]
        expected = list(range(1, len(cycles) + 1))
        if cycles != expected:
            raise ValueError(
                f"Engine {eid} in {subset_id} does not have consecutive cycles from 1."
            )

        rows: list[tuple[int, dict[str, float]]] = []
        for _, row in sub.iterrows():
            cycle = int(row["cycle"])
            features = {col: float(row[col]) for col in FEATURE_COLS}
            rows.append((cycle, features))
        trajectories[eid] = rows

    return trajectories
