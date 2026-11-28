"""
Data loading, RUL target generation, and engine-level splitting for NASA C-MAPSS FD001.
"""

from pathlib import Path
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

INDEX_COLS = ["engine_id", "cycle"]
SETTING_COLS = [f"setting_{i}" for i in range(1, 4)]
SENSOR_COLS = [f"sensor_{i}" for i in range(1, 22)]
ALL_COLS = INDEX_COLS + SETTING_COLS + SENSOR_COLS

# Sensors with ~0 variance in FD001
CONSTANT_SENSORS = [
    "sensor_1",
    "sensor_5",
    "sensor_10",
    "sensor_16",
    "sensor_18",
    "sensor_19",
]

INFORMATIVE_SENSORS = [s for s in SENSOR_COLS if s not in CONSTANT_SENSORS]


def load_fd001(data_dir: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load train_FD001.txt, test_FD001.txt, and RUL_FD001.txt from data_dir."""
    base = Path(data_dir)
    train_df = pd.read_csv(base / "train_FD001.txt", sep=r"\s+", header=None, names=ALL_COLS)
    test_df = pd.read_csv(base / "test_FD001.txt", sep=r"\s+", header=None, names=ALL_COLS)
    rul_df = pd.read_csv(base / "RUL_FD001.txt", sep=r"\s+", header=None, names=["rul"])
    rul_df["engine_id"] = range(1, len(rul_df) + 1)
    return train_df, test_df, rul_df


def add_rul_target(df: pd.DataFrame, rul_cap: int = 125) -> pd.DataFrame:
    """Compute uncapped (`rul`) and capped (`rul_capped`) targets per engine."""
    out = df.copy()
    max_cycles = out.groupby("engine_id")["cycle"].transform("max")
    out["rul"] = max_cycles - out["cycle"]
    out["rul_capped"] = out["rul"].clip(upper=rul_cap)
    return out


def engine_level_split(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a trajectory DataFrame into train and validation sets by engine_id."""
    gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_idx, val_idx = next(gss.split(df, groups=df["engine_id"].values))
    return df.iloc[train_idx].copy(), df.iloc[val_idx].copy()
