"""
Async engine replay simulator — replays C-MAPSS test trajectories cycle-by-cycle.

Run alongside the API:
    python -m simulator.engine_stream
"""

import argparse
import asyncio
import os
import time
from collections.abc import Callable

import httpx

from simulator.data_generator import load_replay_trajectories, parse_engine_ids


def _env_int(name: str, default: int) -> int:
    val = os.getenv(name)
    return int(val) if val is not None and val.strip() != "" else default


def _env_float(name: str, default: float) -> float:
    val = os.getenv(name)
    return float(val) if val is not None and val.strip() != "" else default


async def run_engine(
    client: httpx.AsyncClient,
    engine_id: int,
    trajectory: list[tuple[int, dict[str, float]]],
    *,
    api_url: str = "http://localhost:8000",
    subset_id: str = "FD001",
    cycle_interval: float = 1.0,
    fast_forward_cycles: int = 0,
    max_requests: int | None = None,
    on_result: Callable[[int, int, float, dict], None] | None = None,
    quiet: bool = False,
) -> None:
    """
    Replay one engine from cycle 1 in order:
    - Restarts cleanly from cycle 1 when its trajectory ends.
    - Restarts from cycle 1 if the API returns 422 (e.g. lost history after restart).
    - Retries the exact same cycle without skipping if the API is unreachable.
    - Sends cycles <= fast_forward_cycles without delay.
    """
    idx = 0
    requests_sent = 0
    base_url = api_url.rstrip("/")

    while max_requests is None or requests_sent < max_requests:
        cycle, features = trajectory[idx]
        payload = {
            "subset_id": subset_id,
            "engine_id": engine_id,
            "cycle": cycle,
            "features": features,
        }

        t0 = time.perf_counter()
        try:
            resp = await client.post(f"{base_url}/predict/", json=payload, timeout=10.0)
        except httpx.RequestError as exc:
            requests_sent += 1
            if not quiet:
                print(
                    f"[{subset_id}] E{engine_id:03d} | cycle {cycle:4d} | "
                    f"API unreachable ({exc}); retrying same cycle"
                )
            if cycle_interval > 0 and (max_requests is None or requests_sent < max_requests):
                await asyncio.sleep(cycle_interval)
            continue

        latency = time.perf_counter() - t0
        requests_sent += 1

        if resp.status_code == 200:
            body = resp.json()
            if on_result is not None:
                on_result(engine_id, cycle, latency, body)
            if not quiet:
                print(
                    f"[{subset_id}] E{engine_id:03d} | cycle {cycle:4d} | "
                    f"RUL {body['predicted_rul']:6.1f} | {body['risk_level']} | "
                    f"{latency * 1000:.1f}ms"
                )
            idx = (idx + 1) % len(trajectory)
            if cycle > fast_forward_cycles and cycle_interval > 0:
                remaining = cycle_interval - latency
                if remaining > 0 and (max_requests is None or requests_sent < max_requests):
                    await asyncio.sleep(remaining)
        elif resp.status_code == 422:
            if not quiet:
                print(
                    f"[{subset_id}] E{engine_id:03d} | cycle {cycle:4d} | "
                    f"422 ({resp.text}); restarting engine from cycle 1"
                )
            idx = 0
            if cycle > fast_forward_cycles and cycle_interval > 0 and (
                max_requests is None or requests_sent < max_requests
            ):
                await asyncio.sleep(cycle_interval)
        elif resp.status_code >= 500:
            if not quiet:
                print(
                    f"[{subset_id}] E{engine_id:03d} | cycle {cycle:4d} | "
                    f"HTTP {resp.status_code}; retrying same cycle"
                )
            if cycle_interval > 0 and (max_requests is None or requests_sent < max_requests):
                await asyncio.sleep(cycle_interval)
        else:
            raise RuntimeError(
                f"Unexpected HTTP {resp.status_code} for ({subset_id}, engine {engine_id}, "
                f"cycle {cycle}): {resp.text}"
            )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="C-MAPSS engine telemetry replay simulator")
    parser.add_argument("--api-url", default=os.getenv("API_URL", "http://localhost:8000"))
    parser.add_argument("--subset-id", default=os.getenv("SUBSET_ID", "FD001"))
    parser.add_argument("--data-dir", default=os.getenv("DATA_DIR", "data/raw"))
    parser.add_argument("--num-engines", type=int, default=_env_int("NUM_ENGINES", 12))
    parser.add_argument("--engine-ids", default=os.getenv("ENGINE_IDS", ""))
    parser.add_argument("--interval", type=float, default=_env_float("CYCLE_INTERVAL", 1.0))
    parser.add_argument(
        "--fast-forward",
        type=int,
        default=_env_int("FAST_FORWARD_CYCLES", 0),
        help="Send the first N cycles of each engine without delay",
    )
    return parser


async def run_simulation(
    *,
    api_url: str,
    subset_id: str,
    data_dir: str,
    num_engines: int,
    engine_ids: list[int] | None,
    cycle_interval: float,
    fast_forward_cycles: int,
    max_requests_per_engine: int | None = None,
    on_result: Callable[[int, int, float, dict], None] | None = None,
    quiet: bool = False,
) -> None:
    trajectories = load_replay_trajectories(
        subset_id=subset_id,
        data_dir=data_dir,
        engine_ids=engine_ids,
        num_engines=num_engines,
    )
    if not quiet:
        print(
            f"[simulator] starting {len(trajectories)} {subset_id} engines "
            f"{list(trajectories.keys())}, interval={cycle_interval}s, "
            f"fast_forward={fast_forward_cycles}, target={api_url}"
        )

    async with httpx.AsyncClient() as client:
        await asyncio.gather(*[
            run_engine(
                client,
                eid,
                traj,
                api_url=api_url,
                subset_id=subset_id,
                cycle_interval=cycle_interval,
                fast_forward_cycles=fast_forward_cycles,
                max_requests=max_requests_per_engine,
                on_result=on_result,
                quiet=quiet,
            )
            for eid, traj in trajectories.items()
        ])


def main() -> None:
    args = build_arg_parser().parse_args()
    asyncio.run(
        run_simulation(
            api_url=args.api_url,
            subset_id=args.subset_id,
            data_dir=args.data_dir,
            num_engines=args.num_engines,
            engine_ids=parse_engine_ids(args.engine_ids),
            cycle_interval=args.interval,
            fast_forward_cycles=args.fast_forward,
        )
    )


if __name__ == "__main__":
    main()
