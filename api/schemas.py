"""Pydantic request/response schemas for all API routes."""

from typing import Any, Literal

from pydantic import BaseModel


class SensorReading(BaseModel):
    """One engine observation — sent by the simulator or any external caller."""

    subset_id: str = "FD001"
    engine_id: int
    cycle: int
    features: dict[str, float]


class PredictionResponse(BaseModel):
    """Prediction result returned by POST /predict."""

    subset_id: str
    engine_id: int
    cycle: int
    predicted_rul: float
    risk_level: Literal["HEALTHY", "WARNING", "CRITICAL"]


class EngineStatus(BaseModel):
    """Latest known state for one engine — returned by GET /engines."""

    subset_id: str
    engine_id: int
    last_cycle: int
    predicted_rul: float
    risk_level: str


class ModelInfo(BaseModel):
    """Metadata and configuration for a loaded subset model."""

    subset_id: str
    loaded_subsets: list[str]
    model_loaded: bool
    model_path: str
    rul_cap: int | float | None
    required_sensors: list[str]
    risk_thresholds: dict[str, int]
    metadata: dict[str, Any]
