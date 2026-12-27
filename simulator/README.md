# Sequential replay simulator

Replays official C-MAPSS test trajectories from `data/raw/` cycle by cycle from cycle 1 through the API.

- Default interval is `3.0` seconds (`CYCLE_INTERVAL` / `--interval`) because with 12 concurrent engines past cycle 150, single-worker `RULPipeline.transform` + `ExtraTrees` prediction exceeds a 1-second budget (`avg ~1.55s`, `max ~3.00s` at cycles 151–155).
- Use `--fast-forward N` (or `FAST_FORWARD_CYCLES=N`) to send the first `N` cycles without delay.
- Use `--engine-ids 1,7,12` (or `ENGINE_IDS`) to select specific engine IDs, or `--num-engines` to take the first `N` engines.
