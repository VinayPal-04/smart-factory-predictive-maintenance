"""
Async engine simulator — runs N engines concurrently.
Each engine posts one sensor reading per second to POST /predict.

Run alongside the API:
    python -m simulator.engine_stream
"""

import asyncio
import httpx
from simulator.data_generator import generate_sensor_reading

# ── CONFIG ────────────────────────────────────────────────────────────────────
API_URL        = "http://localhost:8000"  # FastAPI server URL
NUM_ENGINES    = 12                       # number of engines to simulate
CYCLE_INTERVAL = 1.0                      # seconds between cycles
# ─────────────────────────────────────────────────────────────────────────────


async def run_engine(client: httpx.AsyncClient, engine_id: int) -> None:
    """Simulate one engine: post a new sensor reading each cycle."""
    cycle = 1
    while True:
        sensors = generate_sensor_reading(engine_id, cycle)
        payload = {"engine_id": engine_id, "cycle": cycle, "features": sensors}

        try:
            resp = await client.post(
                f"{API_URL}/predict/",
                json=payload,
                timeout=5.0,
            )
            if resp.status_code == 200:
                r = resp.json()
                print(f"E{engine_id:03d} | cycle {cycle:4d} | RUL {r['predicted_rul']:6.1f} | {r['risk_level']}")
        except httpx.RequestError:
            # API not ready or unreachable — skip this cycle, retry next
            pass

        cycle += 1
        await asyncio.sleep(CYCLE_INTERVAL)


async def main() -> None:
    print(f"[simulator] starting {NUM_ENGINES} engines, {CYCLE_INTERVAL}s per cycle")
    async with httpx.AsyncClient() as client:
        # Run all engines concurrently
        await asyncio.gather(*[
            run_engine(client, i + 1) for i in range(NUM_ENGINES)
        ])


if __name__ == "__main__":
    asyncio.run(main())
