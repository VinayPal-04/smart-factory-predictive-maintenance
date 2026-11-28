# Architecture

Raw telemetry is loaded and validated by `predictive_maintenance.data`, transformed by shared feature builders, then consumed by model training and inference. Evaluation code reports model quality independently of the API and dashboard. The simulator replays observations sequentially through the same inference boundary used by the API.

Raw data is immutable. Derived datasets and local model artifacts are generated outputs and are not committed by default. Experiments stay in notebooks; reusable logic belongs in `src/predictive_maintenance/`.
