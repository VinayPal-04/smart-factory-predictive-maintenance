"""
WebSocket /ws/stream — push live prediction frames to the dashboard.
Sends a new JSON message each time a reading is committed for (subset_id, engine_id).
"""

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api import state

router = APIRouter(tags=["stream"])

# How often the server checks for new data to push (seconds)
POLL_INTERVAL = 0.5


async def _stream_engine(ws: WebSocket, subset_id: str, engine_id: int) -> None:
    await ws.accept()
    key = (subset_id.strip().upper(), engine_id)
    last_sent: dict | None = None

    try:
        while True:
            data = state.engine_store.get(key)
            if data is not None and data is not last_sent:
                last_sent = data
                await ws.send_json(data)
            await asyncio.sleep(POLL_INTERVAL)
    except WebSocketDisconnect:
        pass


@router.websocket("/ws/stream/{engine_id}")
async def stream_engine(
    ws: WebSocket,
    engine_id: int,
    subset_id: str = "FD001",
) -> None:
    await _stream_engine(ws, subset_id, engine_id)


@router.websocket("/ws/stream/{subset_id}/{engine_id}")
async def stream_subset_engine(
    ws: WebSocket,
    subset_id: str,
    engine_id: int,
) -> None:
    await _stream_engine(ws, subset_id, engine_id)
