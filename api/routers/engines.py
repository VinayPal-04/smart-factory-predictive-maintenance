"""
GET /engines — return latest status for all active engines (optionally filtered by subset_id).
"""

from fastapi import APIRouter, HTTPException

from api import state
from api.model_registry import SubsetNotFoundError, get_entry

router = APIRouter(prefix="/engines", tags=["engines"])


@router.get("/")
def list_engines(subset_id: str | None = None) -> list[dict]:
    """Return active engines, optionally filtered to a single loaded subset_id."""
    if subset_id is not None:
        try:
            normalized = get_entry(subset_id).subset_id
        except SubsetNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return [
            entry for entry in state.engine_store.values()
            if entry["subset_id"] == normalized
        ]
    return list(state.engine_store.values())
