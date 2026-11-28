"""Shared in-memory state. Stores the latest reading per engine_id."""

# engine_id (int) -> latest data dict pushed by /predict
engine_store: dict[int, dict] = {}
