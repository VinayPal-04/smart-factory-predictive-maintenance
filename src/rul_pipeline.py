import numpy as np
import pandas as pd
import feature_engineering as fe


class RULPipeline:
    """Raw engine history -> engineered features -> RUL prediction."""

    def __init__(self, fe_config, feature_names, estimator, metadata):
        self.fe_config = fe_config
        self.feature_names = list(feature_names)
        self.estimator = estimator
        self.metadata = metadata

    @property
    def required_columns(self):
        return ["engine_id", "cycle", "setting_1", "setting_3"] + self.fe_config["sensors"]

    def transform(self, history):
        missing = [c for c in self.required_columns if c not in history.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        history = history[self.required_columns].sort_values(["engine_id", "cycle"]).reset_index(drop=True)
        if not np.isfinite(history.to_numpy(dtype=float)).all():
            raise ValueError("Input contains missing or infinite values")
        # Baseline, lag and rolling features need the full history from cycle 1.
        expected = history.groupby("engine_id").cumcount() + 1
        if not (history["cycle"] == expected).all():
            raise ValueError("Each engine needs every cycle from 1 to the current one")
        features = fe.build_features(history, self.fe_config)
        return features[["engine_id", "cycle"]], features[self.feature_names]

    def predict(self, history):
        """One prediction per row, ordered by engine_id and cycle."""
        keys, X = self.transform(history)
        return keys.assign(predicted_RUL=np.clip(self.estimator.predict(X), 0, None))

    def predict_latest(self, history):
        """One prediction per engine, at its last observed cycle."""
        return self.predict(history).groupby("engine_id", as_index=False).tail(1).reset_index(drop=True)
