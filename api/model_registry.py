"""
Model registry — the single place to configure trained ML artifacts.

Loads the joblib pipeline and feature column order from artifacts/ on API startup.
"""

import json
import pickle
from pathlib import Path
import joblib

# ── ARTIFACT PATHS ────────────────────────────────────────────────────────────
MODEL_PATH = Path("artifacts/final_pipeline.joblib")
FEATURE_COLS_PATH = Path("artifacts/feature_columns.json")
SCALER_PATH = Path("artifacts/scaler.pkl")  # optional; pipeline already includes preprocessing

# Ordered feature column names — populated from feature_columns.json on startup
FEATURE_COLS: list[str] = []

# RUL cutoffs for risk classification
RISK_THRESHOLDS = {
    "CRITICAL": 30,   # RUL <= 30 cycles -> CRITICAL
    "WARNING":  60,   # RUL <= 60 cycles -> WARNING
    # above WARNING threshold -> HEALTHY
}

# Module-level singletons — populated by load_artifacts() at startup
_model = None
_scaler = None


def load_artifacts() -> None:
    """Load model, feature schema, and optional scaler from disk on API startup."""
    global _model, _scaler, FEATURE_COLS

    if FEATURE_COLS_PATH.exists():
        with open(FEATURE_COLS_PATH, "r", encoding="utf-8") as f:
            FEATURE_COLS = json.load(f)
        print(f"[registry] loaded {len(FEATURE_COLS)} feature columns from {FEATURE_COLS_PATH}")

    if MODEL_PATH.exists():
        if MODEL_PATH.suffix == ".joblib":
            _model = joblib.load(MODEL_PATH)
        else:
            with open(MODEL_PATH, "rb") as f:
                _model = pickle.load(f)
        print(f"[registry] model loaded from {MODEL_PATH}")
    else:
        _model = None
        print(f"[registry] {MODEL_PATH} not found — running in MOCK mode")

    if SCALER_PATH.exists():
        with open(SCALER_PATH, "rb") as f:
            _scaler = pickle.load(f)
        print(f"[registry] scaler loaded from {SCALER_PATH}")
    else:
        _scaler = None


# Simple accessors used by inference.py
def get_model():        return _model
def get_scaler():       return _scaler
def get_feature_cols(): return FEATURE_COLS
def get_thresholds():   return RISK_THRESHOLDS


def model_info() -> dict:
    """Returns a summary dict — exposed via GET /model/info."""
    return {
        "model_loaded":    _model is not None,
        "scaler_loaded":   _scaler is not None,
        "model_path":      str(MODEL_PATH),
        "feature_count":   len(FEATURE_COLS),
        "risk_thresholds": RISK_THRESHOLDS,
    }
