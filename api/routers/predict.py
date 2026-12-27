"""
POST /predict — validate cycle, score via RULPipeline, commit state, return result.
"""

from fastapi import APIRouter, HTTPException

from api import inference
from api.model_registry import SubsetNotFoundError
from api.schemas import PredictionResponse, SensorReading

router = APIRouter(prefix="/predict", tags=["prediction"])


@router.post("/", response_model=PredictionResponse)
def predict(body: SensorReading) -> PredictionResponse:
    try:
        subset_id, rul, risk = inference.predict_rul(
            body.features,
            engine_id=body.engine_id,
            cycle=body.cycle,
            subset_id=body.subset_id,
        )
    except SubsetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except inference.InferenceValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.detail) from exc

    return PredictionResponse(
        subset_id=subset_id,
        engine_id=body.engine_id,
        cycle=body.cycle,
        predicted_rul=rul,
        risk_level=risk,
    )
