"""
POST /predict — score one engine observation, update shared state, return result.
"""

from fastapi import APIRouter
from api.schemas import SensorReading, PredictionResponse
from api import inference, state

router = APIRouter(prefix="/predict", tags=["prediction"])


@router.post("/", response_model=PredictionResponse)
def predict(body: SensorReading) -> PredictionResponse:
    rul, risk = inference.predict_rul(
        body.features,
        engine_id=body.engine_id,
        cycle=body.cycle,
    )

    # Write latest result into shared state so /engines and WebSocket can read it
    state.engine_store[body.engine_id] = {
        "engine_id":     body.engine_id,
        "last_cycle":    body.cycle,
        "predicted_rul": rul,
        "risk_level":    risk,
        "sensors":       body.features,
    }

    return PredictionResponse(
        engine_id=body.engine_id,
        cycle=body.cycle,
        predicted_rul=rul,
        risk_level=risk,
    )
