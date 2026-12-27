"""Shared in-memory state keyed by (subset_id, engine_id)."""

# (subset_id, engine_id) -> latest status dict pushed by POST /predict
engine_store: dict[tuple[str, int], dict] = {}

# (subset_id, engine_id) -> full cycle-by-cycle raw history from cycle 1
engine_history: dict[tuple[str, int], list[dict[str, float]]] = {}


def reset_state() -> None:
    """Clear all in-memory engine status and history."""
    engine_store.clear()
    engine_history.clear()
