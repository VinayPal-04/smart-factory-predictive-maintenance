"""
Production inference wrapper for FD001 RUL prediction.
Supports both batch DataFrame scoring and live streaming per-engine snapshots.
"""

from collections import defaultdict, deque
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from predictive_maintenance.data.cmapss import INFORMATIVE_SENSORS, SETTING_COLS
from predictive_maintenance.features.engineering import build_features


class RULPredictor:
    """Loads a saved joblib pipeline + feature schema and predicts RUL."""

    def __init__(
        self,
        pipeline_path: str | Path = "artifacts/final_pipeline.joblib",
        feature_columns_path: str | Path = "artifacts/feature_columns.json",
        history_window: int = 30,
    ) -> None:
        self.pipeline = joblib.load(pipeline_path)
        with open(feature_columns_path, "r", encoding="utf-8") as f:
            self.feature_columns: list[str] = json.load(f)
        self._history: dict[int, deque[dict[str, float]]] = defaultdict(
            lambda: deque(maxlen=history_window)
        )

    @staticmethod
    def _normalize_raw_row(engine_id: int, cycle: int, features: dict[str, float]) -> dict[str, float]:
        """Map op_setting_i -> setting_i and ensure all base sensor/setting keys exist."""
        row: dict[str, float] = {"engine_id": float(engine_id), "cycle": float(cycle)}
        for i in range(1, 4):
            key = f"setting_{i}"
            alt = f"op_setting_{i}"
            row[key] = float(features.get(key, features.get(alt, np.nan)))
        for s in INFORMATIVE_SENSORS:
            row[s] = float(features[s]) if s in features else np.nan
        return row

    def predict_dataframe(self, df_features: pd.DataFrame) -> np.ndarray:
        """Predict non-negative RUL for a pre-engineered DataFrame."""
        X = df_features.reindex(columns=self.feature_columns)
        preds = self.pipeline.predict(X)
        return np.clip(preds, 0.0, None)

    def predict_snapshot(self, engine_id: int, cycle: int, features: dict[str, float]) -> float:
        """
        Score a single (engine_id, cycle, features) observation.
        Maintains a per-engine rolling buffer so lag/diff/rolling/EWMA features
        are computed causally for live streaming callers.
        """
        if all(col in features for col in self.feature_columns):
            X = pd.DataFrame([{c: features[c] for c in self.feature_columns}])
            return float(np.clip(self.pipeline.predict(X)[0], 0.0, None))

        row = self._normalize_raw_row(engine_id, cycle, features)
        buf = self._history[engine_id]
        # Avoid duplicate cycle entries if retried
        if buf and buf[-1]["cycle"] == float(cycle):
            buf[-1] = row
        else:
            buf.append(row)

        hist_df = pd.DataFrame(list(buf))
        feat_df = build_features(hist_df, informative_sensors=INFORMATIVE_SENSORS)
        last_row = feat_df.iloc[[-1]]
        return float(self.predict_dataframe(last_row)[0])
