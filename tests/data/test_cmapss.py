from pathlib import Path

import pytest

from predictive_maintenance.data.cmapss import ALL_COLS, load_cmapss


def test_load_cmapss_fd001_columns():
    data_dir = Path("data/raw")
    if not (data_dir / "train_FD001.txt").exists():
        pytest.skip("FD001 raw data files not present")

    train_df, test_df, rul_df = load_cmapss("FD001", data_dir=data_dir)

    expected_cols = (
        ["engine_id", "cycle", "setting_1", "setting_2", "setting_3"]
        + [f"sensor_{i:02d}" for i in range(1, 22)]
    )
    assert len(expected_cols) == 26
    assert ALL_COLS == expected_cols
    assert list(train_df.columns) == expected_cols
    assert list(test_df.columns) == expected_cols
    assert list(rul_df.columns) == ["rul", "engine_id"]
    assert len(rul_df) == test_df["engine_id"].nunique()


def test_load_cmapss_invalid_subset():
    with pytest.raises(ValueError, match="Unsupported subset"):
        load_cmapss("FD999")
