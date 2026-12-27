# Smart Factory Predictive Maintenance

A predictive-maintenance system for monitoring turbofan engines. It estimates Remaining Useful Life (RUL), assigns a risk level, replays C-MAPSS test telemetry, and streams engine status to a React dashboard.

## Model Artifact Download

`artifacts/FD001/FD001_metadata.json` is tracked in Git, while trained `.pkl` binaries are ignored by `.gitignore` and **not** committed to the repository.

1. Download `FD001_best_model.pkl` from the repository's **GitHub Release**.
2. Place it at:
   ```text
   artifacts/FD001/FD001_best_model.pkl
   ```
3. Additional subsets (`FD002`–`FD004`) can be added later by placing `<SUBSET>_best_model.pkl` and `<SUBSET>_metadata.json` inside `artifacts/<SUBSET>/`.

## Requirements

- Python `3.13` (uses `.venv313` with pinned `numpy==2.4.6`, `pandas==2.2.3`, `scikit-learn==1.6.1`, `joblib==1.6.0`)
- Node.js 18+ and npm

## Run Locally

### 1. Install Python dependencies

Activate `.venv313` (or create a Python 3.13 virtual environment):

```powershell
# Windows PowerShell
.\.venv313\Scripts\Activate.ps1
```

Install the package and API, simulator, and development dependencies:

```bash
python -m pip install -e ".[api,simulator,dev]"
```

### 2. Start the API

```bash
python run_api.py
```

The API loads all subset pipelines found under `artifacts/<SUBSET>/` and reads risk thresholds from [configs/api.json](configs/api.json). Interactive API docs are at <http://localhost:8000/docs>. Use `CORS_ORIGINS` (comma-separated) to override allowed browser origins.

### 3. Start the replay simulator

In a second terminal (with `.venv313` active):

```bash
python -m simulator.engine_stream
```

The simulator replays `data/raw/test_FD001.txt` cycle by cycle from cycle `1` (default interval `3.0` seconds, configurable via `--interval` / `CYCLE_INTERVAL`, `--fast-forward` / `FAST_FORWARD_CYCLES`, `--num-engines`, and `--engine-ids`).

### 4. Start the dashboard

In a third terminal:

```bash
cd dashboard
npm install
npm run dev
```

Open <http://localhost:5173>. The Vite dev server proxies `/api/*` and `/ws/*` to the backend.

## Docker Compose (Untested)

A multi-service setup (`api`, `simulator`, `dashboard`) is defined in [docker-compose.yml](docker-compose.yml), mounting `artifacts/`, `configs/`, and `data/raw/` read-only (`:ro`):

```bash
docker compose up --build
```

> **Note:** Docker and Docker Compose are **untested** in this workspace because Docker is not installed in the verification environment.

## Development

Run tests, lint checks, and the frontend production build from the repository root:

```bash
pytest -v
ruff check api simulator src/predictive_maintenance tests
cd dashboard && npm run build
```

## Project Structure

| Path | Purpose |
| --- | --- |
| `api/` | FastAPI service, multi-subset model registry, cycle validation, and WebSocket stream |
| `artifacts/<SUBSET>/` | Per-subset `RULPipeline` `.pkl` (from GitHub Release) and tracked `*_metadata.json` |
| `configs/api.json` | API default subset and risk classification thresholds |
| `dashboard/` | React + Vite dashboard with relative proxy API/WebSocket client |
| `data/raw/` | Immutable NASA C-MAPSS raw `.txt` files (ignored by Git) |
| `docs/` | Architecture notes and model card |
| `notebooks/` | Data exploration and model training notebooks |
| `simulator/` | Sequential C-MAPSS test-set replay simulator |
| `src/rul_pipeline.py` & `src/feature_engineering.py` | Top-level pipeline and causal regime-aware feature engineering modules required to unpickle `RULPipeline` |
| `src/predictive_maintenance/` | Reusable C-MAPSS loader (`data/cmapss.py`) and evaluation metrics (`evaluation/metrics.py`) |
| `tests/` | Unit, API, and simulator integration tests |
