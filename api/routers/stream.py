"""
WebSocket /ws/stream/{engine_id} — push live prediction frames to the dashboard.
Sends a new JSON message each time the engine's cycle advances.
"""

import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from api import state

router = APIRouter(tags=["stream"])

# How often the server checks for new data to push (seconds)
POLL_INTERVAL = 0.5


@router.websocket("/ws/stream/{engine_id}")
async def stream_engine(ws: WebSocket, engine_id: int) -> None:
    await ws.accept()
    last_cycle = -1

    try:
        while True:
            data = state.engine_store.get(engine_id)

            # Only push when there's a new cycle — avoids duplicate frames
            if data and data.get("last_cycle", -1) != last_cycle:
                last_cycle = data["last_cycle"]
                await ws.send_json(data)

            await asyncio.sleep(POLL_INTERVAL)

    except WebSocketDisconnect:
        pass  # client disconnected cleanly
