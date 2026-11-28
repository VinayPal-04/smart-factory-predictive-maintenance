"""
Inference layer — converts raw or engineered sensor features -> (RUL, risk_level).
Falls back to random mock values when no model artifact is loaded yet.
"""

from collections import defaultdict, deque
import random
import numpy as np
import pandas as pd

from api.model_registry import get_feature_cols, get_model, get_scaler, get_thresholds
from predictive_maintenance.data.cmapss import INFORMATIVE_SENSORS
from predictive_maintenance.features.engineering import build_features

# Rolling per-engine history for computing causal lag/rolling/EWMA features on live snapshots
_engine_history: dict[int, deque[dict[str, float]]] = defaultdict(lambda: deque(maxlen=30))


def classify_risk(rul: float) -> str:
    """Map a numeric RUL to CRITICAL / WARNING / HEALTHY."""
    t = get_thresholds()
    if rul <= t["CRITICAL"]:
        return "CRITICAL"
    if rul <= t["WARNING"]:
        return "WARNING"
    return "HEALTHY"


def _normalize_raw_snapshot(engine_id: int, cycle: int, features: dict[str, float]) -> dict[str, float]:
    """Normalize raw sensor payload keys (including op_setting_i -> setting_i)."""
    row: dict[str, float] = {"engine_id": float(engine_id), "cycle": float(cycle)}
    for i in range(1, 4):
        key = f"setting_{i}"
        alt = f"op_setting_{i}"
        row[key] = float(features.get(key, features.get(alt, np.nan)))
    for s in INFORMATIVE_SENSORS:
        row[s] = float(features[s]) if s in features else np.nan
    return row


def predict_rul(
    features: dict[str, float],
    engine_id: int | None = None,
    cycle: int | None = None,
) -> tuple[float, str]:
    """
    Run inference on one sensor snapshot.
    Returns: (predicted_rul, risk_level)
    """
    model = get_model()
    scaler = get_scaler()
    cols = get_feature_cols()

    if model is None:
        mock_rul = round(random.uniform(15, 130), 2)
        return mock_rul, classify_risk(mock_rul)

    # If pre-engineered features are provided directly, score without buffering
    if cols and all(c in features for c in cols):
        X = pd.DataFrame([{c: features[c] for c in cols}])
    elif cols and engine_id is not None and cycle is not None:
        # Build causal time-series features from rolling per-engine history
        row = _normalize_raw_snapshot(engine_id, cycle, features)
        buf = _engine_history[engine_id]
        if buf and buf[-1]["cycle"] == float(cycle):
            buf[-1] = row
        else:
            buf.append(row)
        hist_df = pd.DataFrame(list(buf))
        feat_df = build_features(hist_df, informative_sensors=INFORMATIVE_SENSORS)
        X = feat_df.iloc[[-1]].reindex(columns=cols)
    elif cols:
        X = pd.DataFrame([{c: features.get(c, np.nan) for c in cols}])
    else:
        X = np.array([list(features.values())])

    if scaler is not None:
        X = scaler.transform(X)

    rul = float(model.predict(X)[0])
    rul = round(max(rul, 0.0), 2)  # clamp: RUL cannot be negative
    return rul, classify_risk(rul)
