# Smart Factory Predictive Maintenance

A workspace for exploring and serving predictive maintenance models using the NASA C-MAPSS turbofan engine degradation datasets.

## Project layout

- `configs/`: dataset and experiment configuration.
- `data/raw/`: immutable source data. Keep original downloads here; do not edit them.
- `data/processed/`: generated datasets, excluded from version control.
- `notebooks/`: ordered exploration and experiment notebooks.
- `src/predictive_maintenance/`: reusable data, feature, model, evaluation, and inference code.
- `api/`, `simulator/`, `dashboard/`: service, sequential replay, and UI.
- `artifacts/`: local model outputs, excluded from version control.
- `docs/`: architecture notes, model card, and decision records.

## Getting started

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -e ".[dev]"
```

Place source data in `data/raw/`. Notebooks and package code should read raw data without modifying it; write derived data to `data/processed/`.

## Development

Install the project with the `dev` extra for notebook and test dependencies. Run checks with `pytest` and `ruff check .`.
