# Model Card — FD001 Remaining Useful Life (RUL) Regression

## Model Overview
- **Dataset / Experiment:** NASA C-MAPSS `FD001` (`et_200_d15_allfeat`)
- **Model:** `ExtraTrees` (`ExtraTreesRegressor`) wrapped in `rul_pipeline.RULPipeline` with `feature_engineering.build_features`
- **Hyperparameters (`FD001_metadata.json`):** `n_estimators=200`, `max_depth=15`, `min_samples_leaf=5`, `max_features=1.0`, `random_state=42`, `n_jobs=-1` *(set to `n_jobs=1` in memory by the API at startup to avoid per-request parallel overhead without modifying the `.pkl`)*
- **Target:** Uncapped RUL (`rul_cap: null`), refit on all 100 training engines (`fit_engines: 1..100`) after validation
- **Input Features:** `102` engineered features (`cycle`, 15 regime-normalized sensors `sensor_02`..`sensor_21`, `history_fraction`, plus lag-5, rolling mean 5 & 20, rolling std 20, trailing slope 20, baseline delta, and `health_deviation` across 14 temporal sensors with `min_trend_strength >= 0.3`; `sensor_06` is included as a regime-normalized sensor only)
- **Runtime Environment (`FD001_metadata.json`):** Python `3.13.18`, `scikit-learn 1.6.1`, `numpy 2.4.6`, `pandas 2.2.3`, `joblib 1.6.0`

## Training & Validation Data
- **Training set:** 100 run-to-failure engines from `train_FD001.txt`
- **Validation split:** 80/20 engine-level split (`seed=42`, `val_size=0.2`) with 20 held-out `validation_engines`: `[1, 5, 11, 13, 19, 23, 31, 32, 34, 40, 45, 46, 54, 71, 74, 77, 78, 81, 84, 91]`

## Evaluation Results

### Validation Metrics (`FD001_metadata.json`, 20 validation engines)
| Metric | Validation Value |
| :--- | :---: |
| **MAE** | `18.01` (`18.0068`) |
| **RMSE** | `26.37` (`26.3668`) |
| **R²** | `0.8387` (`0.838706`) |

### Official Test Set Note
On the official FD001 test set, the model has a mean bias of +7.6 cycles (overestimates remaining useful life on average).

## Intended Use & Limitations
- **Intended Use:** Remaining Useful Life estimation and risk tiering (`CRITICAL <= 30`, `WARNING <= 60`, `HEALTHY > 60` via `configs/api.json`) for FD001 turbofan trajectories supplied sequentially from cycle 1.
- **Limitations:** Trained only on FD001. Requires complete sequential history from cycle `1` to the current cycle for every engine (no gaps or truncated rolling windows).

## Artifact Location
- `artifacts/FD001/FD001_best_model.pkl` (downloaded from GitHub Release; ignored by Git)
- `artifacts/FD001/FD001_metadata.json` (tracked in Git)
