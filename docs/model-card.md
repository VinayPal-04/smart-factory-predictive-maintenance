# Model Card — FD001 Remaining Useful Life (RUL) Regression

## Model Overview
- **Task:** Regression (Remaining Useful Life in operating cycles)
- **Model:** `HistGradientBoostingRegressor` wrapped in a `scikit-learn` `Pipeline` (`SimpleImputer(strategy="median")` + `HistGradientBoostingRegressor`)
- **Hyperparameters:** `max_iter=500`, `max_depth=8`, `learning_rate=0.02`, `min_samples_leaf=20`, `random_state=42`
- **Target:** Capped RUL (`rul_capped`, cap = `125` cycles)
- **Input Features:** `123` causal features (3 operational settings, 15 informative sensors, lag-1, diff-1, rolling mean/std over windows 5 and 10, and EWMA with span 10; 6 constant sensors excluded)

## Training & Evaluation Data
- **Dataset:** NASA C-MAPSS Turbofan Engine Degradation Simulation (`FD001`)
- **Training set:** 100 run-to-failure engines (20,631 rows); split 80/20 by `engine_id` (`GroupShuffleSplit`) for validation
- **Test set:** 100 partial-trajectory engines (evaluated once on the last observed cycle against `RUL_FD001.txt`)

## Evaluation Results

### Validation (Engine-Level 80/20 Split)
| Model | MAE | RMSE | R² |
| :--- | :---: | :---: | :---: |
| **HGB (iter=500, d=8, lr=0.02, leaf=20)** | **10.07** | **14.88** | **0.8728** |
| HistGradientBoosting (baseline) | 10.18 | 15.01 | 0.8706 |
| RandomForest (baseline) | 11.19 | 16.18 | 0.8495 |
| ExtraTrees (baseline) | 11.29 | 16.06 | 0.8517 |
| Ridge (baseline) | 14.30 | 17.51 | 0.8238 |
| Dummy (mean) | 36.93 | 41.72 | -0.0002 |

### Official Test Set (`RUL_FD001.txt`, 100 engines)
- **MAE:** `13.77` cycles
- **RMSE:** `17.77` cycles
- **R²:** `0.8172`

## Intended Use & Limitations
- **Intended Use:** Predictive maintenance RUL estimation and risk tiering (`CRITICAL <= 30`, `WARNING <= 60`, `HEALTHY > 60`) for FD001-like single-operating-condition turbofan engines.
- **Limitations:** Trained only on FD001 (single operating condition, single HPC fault mode). Predictions are capped at 125 cycles and less accurate for early-life high-RUL regimes (>60 cycles) where degradation signals are weak.

## Versioned Artifact Location
- `artifacts/final_pipeline.joblib`
- `artifacts/feature_columns.json`
- `artifacts/model_config.json`
