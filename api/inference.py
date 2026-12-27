"""
Inference layer — validates sequential engine cycles, runs RULPipeline, and commits state.
"""

import math
from typing import Any

import numpy as np
import pandas as pd

from api import state
from api.model_registry import get_entry, get_thresholds


class InferenceValidationError(ValueError):
    """Raised when incoming cycle or feature payload fails validation (HTTP 422)."""

    def __init__(self, detail: dict[str, Any]) -> None:
        self.detail = detail
        super().__init__(detail.get("message", "Invalid inference request"))


def classify_risk(rul: float) -> str:
    """Map a numeric RUL to CRITICAL / WARNING / HEALTHY using configured thresholds."""
    t = get_thresholds()
    if rul <= t["CRITICAL"]:
        return "CRITICAL"
    if rul <= t["WARNING"]:
        return "WARNING"
    return "HEALTHY"


def _validate_features(
    required_columns: list[str],
    features: dict[str, float],
    subset_id: str,
    engine_id: int,
    cycle: int,
    expected_cycle: int,
) -> dict[str, float]:
    feature_cols = [c for c in required_columns if c not in ("engine_id", "cycle")]
    missing = [c for c in feature_cols if c not in features]
    if missing:
        raise InferenceValidationError(
            {
                "message": (
                    f"Missing required feature columns for ({subset_id}, engine {engine_id}) "
                    f"at cycle {cycle}: {missing}."
                ),
                "missing_columns": missing,
                "expected_cycle": expected_cycle,
                "received_cycle": cycle,
                "subset_id": subset_id,
                "engine_id": engine_id,
            }
        )

    row: dict[str, float] = {"engine_id": float(engine_id), "cycle": float(cycle)}
    non_finite: list[str] = []
    for col in feature_cols:
        val = float(features[col])
        if not math.isfinite(val):
            non_finite.append(col)
        row[col] = val

    if non_finite:
        raise InferenceValidationError(
            {
                "message": (
                    f"Non-finite values in required columns for ({subset_id}, engine {engine_id}) "
                    f"at cycle {cycle}: {non_finite}."
                ),
                "invalid_columns": non_finite,
                "expected_cycle": expected_cycle,
                "received_cycle": cycle,
                "subset_id": subset_id,
                "engine_id": engine_id,
            }
        )

    return row


def predict_rul(
    features: dict[str, float],
    engine_id: int,
    cycle: int,
    subset_id: str = "FD001",
) -> tuple[str, float, str]:
    """
    Validate cycle sequence & features, score full history via RULPipeline.predict_latest(),
    and commit state only after both validation and prediction succeed.

    Returns: (normalized_subset_id, predicted_rul, risk_level)
    """
    entry = get_entry(subset_id)
    subset = entry.subset_id
    key = (subset, engine_id)
    prev_rows = state.engine_history.get(key, [])

    if cycle < 1:
        expected_cycle = 1 if not prev_rows else int(prev_rows[-1]["cycle"]) + 1
        raise InferenceValidationError(
            {
                "message": (
                    f"Invalid cycle {cycle} for ({subset}, engine {engine_id}): "
                    f"expected cycle {expected_cycle}."
                ),
                "expected_cycle": expected_cycle,
                "received_cycle": cycle,
                "subset_id": subset,
                "engine_id": engine_id,
            }
        )

    if cycle == 1:
        expected_cycle = 1
        prior_rows: list[dict[str, float]] = []
    elif not prev_rows:
        raise InferenceValidationError(
            {
                "message": (
                    f"Engine history not initialized for ({subset}, engine {engine_id}): "
                    f"expected cycle 1, got cycle {cycle}."
                ),
                "expected_cycle": 1,
                "received_cycle": cycle,
                "subset_id": subset,
                "engine_id": engine_id,
            }
        )
    else:
        last_cycle = int(prev_rows[-1]["cycle"])
        expected_cycle = last_cycle + 1
        if cycle <= last_cycle:
            raise InferenceValidationError(
                {
                    "message": (
                        f"Duplicate or out-of-order cycle for ({subset}, engine {engine_id}): "
                        f"expected cycle {expected_cycle}, got cycle {cycle}."
                    ),
                    "expected_cycle": expected_cycle,
                    "received_cycle": cycle,
                    "subset_id": subset,
                    "engine_id": engine_id,
                }
            )
        if cycle > expected_cycle:
            raise InferenceValidationError(
                {
                    "message": (
                        f"Cycle gap for ({subset}, engine {engine_id}): "
                        f"expected cycle {expected_cycle}, got cycle {cycle}."
                    ),
                    "expected_cycle": expected_cycle,
                    "received_cycle": cycle,
                    "subset_id": subset,
                    "engine_id": engine_id,
                }
            )
        prior_rows = prev_rows

    row = _validate_features(
        entry.required_columns,
        features,
        subset_id=subset,
        engine_id=engine_id,
        cycle=cycle,
        expected_cycle=expected_cycle,
    )

    candidate_rows = [*prior_rows, row]
    history_df = pd.DataFrame(candidate_rows, columns=entry.required_columns)

    try:
        _, X = entry.pipeline.transform(history_df)
        raw_pred = entry.pipeline.estimator.predict(X.iloc[[-1]])
    except ValueError as exc:
        raise InferenceValidationError(
            {
                "message": str(exc),
                "expected_cycle": expected_cycle,
                "received_cycle": cycle,
                "subset_id": subset,
                "engine_id": engine_id,
            }
        ) from exc

    rul = float(np.clip(raw_pred[0], 0, None))
    risk = classify_risk(rul)

    # Commit only after validation and prediction both succeed
    state.engine_history[key] = candidate_rows
    state.engine_store[key] = {
        "subset_id": subset,
        "engine_id": engine_id,
        "last_cycle": cycle,
        "predicted_rul": rul,
        "risk_level": risk,
        "sensors": dict(features),
    }

    return subset, rul, risk
