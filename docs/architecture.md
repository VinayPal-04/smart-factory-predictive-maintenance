# Architecture

Raw C-MAPSS telemetry is loaded by `predictive_maintenance.data.cmapss.load_cmapss` with 26 standardized columns (`engine_id`, `cycle`, `setting_1`..`3`, `sensor_01`..`21`). Training and inference share one preprocessing and prediction path via `src/rul_pipeline.py` (`RULPipeline`) and `src/feature_engineering.py`, loaded per subset from `artifacts/<SUBSET>/<SUBSET>_best_model.pkl` and `<SUBSET>_metadata.json`.

The FastAPI service maintains sequential per-`(subset_id, engine_id)` history in memory from cycle `1`, validates cycle continuity, and calls `RULPipeline.transform` + `estimator.predict` on the latest row. Evaluation utilities live in `predictive_maintenance.evaluation.metrics`, the replay simulator streams `data/raw/test_<SUBSET>.txt` through the API, and the React + Vite dashboard connects over relative `/api` and `/ws` proxy paths.

Raw data (`data/raw/`) is immutable and model `.pkl` binaries are distributed via GitHub Release rather than committed to Git.
