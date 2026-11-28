"""Pydantic request/response schemas for all API routes."""

from typing import Literal
from pydantic import BaseModel


class SensorReading(BaseModel):
    """One engine observation — sent by the simulator or any external caller."""
    engine_id: int
    cycle:     int
    features:  dict[str, float]  # sensor name -> value


class PredictionResponse(BaseModel):
    """Prediction result returned by POST /predict."""
    engine_id:     int
    cycle:         int
    predicted_rul: float
    risk_level:    Literal["HEALTHY", "WARNING", "CRITICAL"]


class EngineStatus(BaseModel):
    """Latest known state for one engine — returned by GET /engines."""
    engine_id:     int
    last_cycle:    int
    predicted_rul: float
    risk_level:    str


class ModelInfo(BaseModel):
    """Metadata about the currently loaded model artifact."""
    model_loaded:    bool
    scaler_loaded:   bool
    model_path:      str
    feature_count:   int
    risk_thresholds: dict[str, int]
