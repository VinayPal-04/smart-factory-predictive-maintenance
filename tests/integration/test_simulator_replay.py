import asyncio

import httpx
import pytest

from api import model_registry, state
from api.main import app
from simulator.data_generator import load_replay_trajectories, parse_engine_ids
from simulator.engine_stream import run_engine


@pytest.fixture(autouse=True)
def _clean_state():
    model_registry.load_artifacts()
    state.reset_state()
    yield
    state.reset_state()


def test_load_replay_trajectories_and_engine_ids():
    trajs = load_replay_trajectories("FD001", data_dir="data/raw", engine_ids=[1, 7, 12])
    assert list(trajs.keys()) == [1, 7, 12]
    assert trajs[1][0][0] == 1
    assert trajs[1][-1][0] == len(trajs[1])
    assert len(trajs[1][0][1]) == 24
    assert parse_engine_ids("1, 7, 12") == [1, 7, 12]
    assert parse_engine_ids("") is None


def test_simulator_wraps_cleanly_at_end_of_trajectory():
    trajs = load_replay_trajectories("FD001", data_dir="data/raw", engine_ids=[1])
    traj_len = len(trajs[1])
    sent_cycles: list[int] = []

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            await run_engine(
                client,
                1,
                trajs[1],
                api_url="http://test",
                subset_id="FD001",
                cycle_interval=0.0,
                max_requests=traj_len + 2,
                on_result=lambda eid, cyc, lat, body: sent_cycles.append(cyc),
                quiet=True,
            )

    asyncio.run(_run())
    assert sent_cycles == list(range(1, traj_len + 1)) + [1, 2]


def test_simulator_restarts_from_cycle_1_after_api_422_history_loss():
    trajs = load_replay_trajectories("FD001", data_dir="data/raw", engine_ids=[1])
    succeeded_cycles: list[int] = []
    wiped = False

    def _on_result(eid: int, cyc: int, lat: float, body: dict) -> None:
        nonlocal wiped
        succeeded_cycles.append(cyc)
        if not wiped and cyc == 3:
            # Simulate API restart wiping in-memory history
            state.reset_state()
            wiped = True

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # 3 successes + 1 failed (cycle 4 -> 422) + 2 successes after restart (cycles 1, 2)
            await run_engine(
                client,
                1,
                trajs[1],
                api_url="http://test",
                subset_id="FD001",
                cycle_interval=0.0,
                max_requests=6,
                on_result=_on_result,
                quiet=True,
            )

    asyncio.run(_run())
    assert succeeded_cycles == [1, 2, 3, 1, 2]


def test_simulator_retries_same_cycle_when_api_is_down():
    trajs = load_replay_trajectories("FD001", data_dir="data/raw", engine_ids=[1])
    attempted_cycles: list[int] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        import json

        payload = json.loads(request.content.decode("utf-8"))
        attempted_cycles.append(payload["cycle"])
        if len(attempted_cycles) == 2:
            raise httpx.ConnectError("connection refused", request=request)
        return httpx.Response(
            200,
            json={
                "subset_id": "FD001",
                "engine_id": 1,
                "cycle": payload["cycle"],
                "predicted_rul": 150.0,
                "risk_level": "HEALTHY",
            },
        )

    async def _run():
        transport = httpx.MockTransport(_handler)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            await run_engine(
                client,
                1,
                trajs[1],
                api_url="http://test",
                subset_id="FD001",
                cycle_interval=0.0,
                max_requests=4,
                quiet=True,
            )

    asyncio.run(_run())
    # Cycle 2 failed once, then retried as cycle 2 (not skipped), then cycle 3
    assert attempted_cycles == [1, 2, 2, 3]


def test_simulator_fast_forward_skips_delay(monkeypatch):
    trajs = load_replay_trajectories("FD001", data_dir="data/raw", engine_ids=[1])
    sleep_calls: list[float] = []

    async def _fake_sleep(delay: float) -> None:
        sleep_calls.append(delay)

    monkeypatch.setattr("simulator.engine_stream.asyncio.sleep", _fake_sleep)

    def _handler(request: httpx.Request) -> httpx.Response:
        import json

        payload = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "subset_id": "FD001",
                "engine_id": 1,
                "cycle": payload["cycle"],
                "predicted_rul": 150.0,
                "risk_level": "HEALTHY",
            },
        )

    async def _run():
        transport = httpx.MockTransport(_handler)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            await run_engine(
                client,
                1,
                trajs[1],
                api_url="http://test",
                subset_id="FD001",
                cycle_interval=1.0,
                fast_forward_cycles=3,
                max_requests=5,
                quiet=True,
            )

    asyncio.run(_run())
    # Cycles 1, 2, 3 have no delay; cycle 4 sleeps (~1.0s); cycle 5 is last request so no trailing sleep
    assert len(sleep_calls) == 1
    assert sleep_calls[0] > 0.0
