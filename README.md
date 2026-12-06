# Smart Factory Predictive Maintenance

A demo predictive-maintenance system for monitoring simulated industrial engines. It estimates remaining useful life (RUL), assigns a risk level, and streams engine status to a web dashboard. The project uses the NASA C-MAPSS turbofan dataset for its model experiments.

> **Model availability:** Model artifacts may be present in your local `artifacts/` folder, but that folder is ignored by Git. They are therefore not included in a fresh GitHub clone. Without them, the API runs in mock mode and returns random demo RUL estimates.

## Features

- FastAPI service for engine predictions and live status.
- React dashboard for viewing engine health and risk.
- Simulator that streams sensor readings to the API.
- Notebooks and reusable Python modules for data preparation, feature engineering, model experiments, and evaluation.

## Run the demo locally

### Requirements

- Python 3.10 or newer
- Node.js 18 or newer and npm

### 1. Install Python dependencies

From the repository root:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the API, simulator, and development dependencies:

```bash
python -m pip install -e ".[api,simulator,dev]"
```

### 2. Start the API

In the repository root, start the API:

```bash
python run_api.py
```

The API is available at <http://localhost:8000>. Interactive API documentation is at <http://localhost:8000/docs>.

### 3. Start the engine simulator

Open a second terminal, activate the same virtual environment, and run:

```bash
python -m simulator.engine_stream
```

The simulator continuously sends readings for 12 demo engines to the API.

### 4. Start the dashboard

Open a third terminal:

```bash
cd dashboard
npm install
npm run dev
```

Open the dashboard at <http://localhost:5173>. Keep the API and simulator running while using it.

## Using a trained model

The API looks for these files when it starts:

- `artifacts/final_pipeline.joblib`
- `artifacts/feature_columns.json`

These files are present in your local workspace, but the `artifacts/` directory is ignored by Git, so they are not uploaded to GitHub and must be supplied separately to users cloning the project. If the files are missing, the API logs that it is using mock mode. See the [model card](docs/model-card.md) for the model's intended use, evaluation results, and limitations.

## Data and experiments

Raw data and generated model artifacts are not committed. To run the C-MAPSS data experiments, obtain the NASA C-MAPSS dataset and place the required source files in `data/raw/`. Keep source data unchanged; derived data belongs in `data/processed/`.

The notebooks are in `notebooks/`. Dataset configuration is in `configs/`; reusable package code is in `src/predictive_maintenance/`.

## Development

With the development dependencies installed, run tests and lint checks from the repository root:

```bash
pytest
ruff check .
```

## Project structure

| Path | Purpose |
| --- | --- |
| `api/` | FastAPI application and endpoints |
| `dashboard/` | React and Vite web interface |
| `simulator/` | Simulated engine telemetry stream |
| `src/predictive_maintenance/` | Reusable data, feature, model, evaluation, and inference code |
| `notebooks/` | Data exploration and model experiments |
| `configs/` | Experiment configuration |
| `docs/` | Architecture notes and model card |
