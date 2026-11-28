"""
GET /engines — return latest status for all active engines.
"""

from fastapi import APIRouter
from api import state

router = APIRouter(prefix="/engines", tags=["engines"])


@router.get("/")
def list_engines() -> list[dict]:
    """Returns all engines that have posted at least one prediction."""
    return list(state.engine_store.values())
