"""
Data loading, RUL target generation, and engine-level splitting for NASA C-MAPSS subsets.
"""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

VALID_SUBSETS = ("FD001", "FD002", "FD003", "FD004")

INDEX_COLS = ["engine_id", "cycle"]
SETTING_COLS = [f"setting_{i}" for i in range(1, 4)]
SENSOR_COLS = [f"sensor_{i:02d}" for i in range(1, 22)]
ALL_COLS = INDEX_COLS + SETTING_COLS + SENSOR_COLS

# Legacy FD001 sensor lists retained temporarily until Phase 2/5 cleanup
CONSTANT_SENSORS = [
    "sensor_1",
    "sensor_5",
    "sensor_10",
    "sensor_16",
    "sensor_18",
    "sensor_19",
]

INFORMATIVE_SENSORS = [f"sensor_{i}" for i in range(1, 22) if f"sensor_{i}" not in CONSTANT_SENSORS]


def load_cmapss(
    subset: str = "FD001",
    data_dir: str | Path = "data/raw",
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load train_<subset>.txt, test_<subset>.txt, and RUL_<subset>.txt with 26 columns."""
    subset_id = subset.strip().upper()
    if subset_id not in VALID_SUBSETS:
        raise ValueError(f"Unsupported subset '{subset}'. Expected one of {VALID_SUBSETS}.")

    base = Path(data_dir)
    train_path = base / f"train_{subset_id}.txt"
    test_path = base / f"test_{subset_id}.txt"
    rul_path = base / f"RUL_{subset_id}.txt"

    for p in (train_path, test_path, rul_path):
        if not p.exists():
            raise FileNotFoundError(f"Required C-MAPSS file not found: {p}")

    train_df = pd.read_csv(train_path, sep=r"\s+", header=None, names=ALL_COLS)
    test_df = pd.read_csv(test_path, sep=r"\s+", header=None, names=ALL_COLS)
    rul_df = pd.read_csv(rul_path, sep=r"\s+", header=None, names=["rul"])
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
