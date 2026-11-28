"""
Causal time-series feature engineering for C-MAPSS turbofan trajectories.
Only uses current and historical observations per engine_id (no future leakage).
"""

import pandas as pd
from predictive_maintenance.data.cmapss import CONSTANT_SENSORS, INFORMATIVE_SENSORS

NON_FEATURE_COLS = ["engine_id", "cycle", "rul", "rul_capped"]


def build_features(
    df: pd.DataFrame,
    informative_sensors: list[str] | None = None,
    window_sizes: tuple[int, ...] = (5, 10),
    ewm_span: int = 10,
    lag_sensors: list[str] | None = None,
) -> pd.DataFrame:
    """
    Build causal lag, difference, rolling mean/std, and EWMA features per engine_id.
    Uses pd.concat to avoid DataFrame fragmentation.
    """
    sensors = informative_sensors or INFORMATIVE_SENSORS
    lags = lag_sensors or sensors

    base = df.sort_values(["engine_id", "cycle"]).reset_index(drop=True).copy()
    grouped = base.groupby("engine_id", sort=False)

    new_cols: dict[str, pd.Series] = {}

    for s in lags:
        new_cols[f"{s}_lag1"] = grouped[s].shift(1)

    for s in lags:
        new_cols[f"{s}_diff1"] = grouped[s].diff(1)

    for w in window_sizes:
        for s in sensors:
            rolling = grouped[s].rolling(window=w, min_periods=1)
            new_cols[f"{s}_rmean_{w}"] = rolling.mean().reset_index(level=0, drop=True)
            new_cols[f"{s}_rstd_{w}"] = rolling.std().reset_index(level=0, drop=True).fillna(0.0)

    for s in sensors:
        new_cols[f"{s}_ewma"] = grouped[s].transform(
            lambda x: x.ewm(span=ewm_span, min_periods=1).mean()
        )

    return pd.concat([base, pd.DataFrame(new_cols, index=base.index)], axis=1)


def get_feature_columns(
    df: pd.DataFrame,
    constant_sensors: list[str] | None = None,
) -> list[str]:
    """Return ordered model input feature columns, excluding IDs, targets, and constant sensors."""
    excluded = set(NON_FEATURE_COLS) | set(constant_sensors or CONSTANT_SENSORS)
    return [c for c in df.columns if c not in excluded]
