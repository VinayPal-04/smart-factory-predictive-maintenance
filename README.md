# Smart Factory Predictive Maintenance
 
Predicts the Remaining Useful Life (RUL) of turbofan engines and shows their health on a live dashboard. It replays NASA C-MAPSS test data through a FastAPI service to a React frontend, with a risk level for each engine.
 
**Stack:** Python, scikit-learn, FastAPI, React, Vite
 
## Model
 
The current model covers the **FD001** subset and uses Extra Trees regression on time-series sensor features.
 
| Validation metric (20 engines) | Value |
| --- | --- |
| MAE | 18.01 cycles |
| RMSE | 26.37 cycles |
| R² | 0.839 |
 
**Known limitation:** On the official FD001 test set, the model has a mean bias of +7.6 cycles (overestimates remaining useful life on average).
 
See the [model card](docs/model-card.md) for details.
 
## Requirements
 
- Python 3.13
- Node.js 18+ and npm
 
## Setup
 
### 1. Clone the repository
 
```bash
git clone https://github.com/VinayPal-04/smart-factory-predictive-maintenance.git
cd smart-factory-predictive-maintenance
```
 
### 2. Download the model and data
 
Download these files from the repository's **GitHub Release**:
 
| File | Put it in |
| --- | --- |
| `FD001_best_model.pkl` | `artifacts/FD001/` |
| `train_FD001.txt` | `data/raw/` |
| `test_FD001.txt` | `data/raw/` |
| `RUL_FD001.txt` | `data/raw/` |
 
Create the folders if they don't exist.
 
### 3. Install Python dependencies
 
Windows PowerShell:
 
```powershell
py -3.13 -m venv .venv313
Set-ExecutionPolicy -Scope Process RemoteSigned
.\.venv313\Scripts\Activate.ps1
python -m pip install -e ".[api,simulator,dev]"
```
 
macOS / Linux:
 
```bash
python3.13 -m venv .venv313
source .venv313/bin/activate
python -m pip install -e ".[api,simulator,dev]"
```
 
## Run Locally
 
Use three terminals, starting each one in the repository root. Activate `.venv313` in the first two.
 
### 1. API
 
```bash
python run_api.py
```
 
API docs: <http://localhost:8000/docs>
 
### 2. Simulator
 
```bash
python -m simulator.engine_stream --fast-forward 25
```
 
| Option | Environment variable | Purpose |
| --- | --- | --- |
| `--interval` | `CYCLE_INTERVAL` | Seconds between cycles (default `3.0`) |
| `--fast-forward` | `FAST_FORWARD_CYCLES` | Send the first N cycles without delay |
| `--num-engines` | | Number of engines to replay |
| `--engine-ids` | | Specific engines to replay |
 
### 3. Dashboard
 
```bash
cd dashboard
npm install
npm run dev
```
 
Open <http://localhost:5173>.
 
## Configuration
 
- Risk thresholds are set in [configs/api.json](configs/api.json): **Critical** at 30 cycles or fewer, **Warning** at 60 or fewer.
- Set `CORS_ORIGINS` (comma-separated) to change the allowed browser origins.
- Engine history is held in memory and is lost when the API restarts.
 
## Docker Compose
 
A setup for the API, simulator and dashboard is defined in [docker-compose.yml](docker-compose.yml). **It has not been tested yet.**
 
```bash
docker compose up --build
```
 
## Development
 
From the repository root:
 
```bash
pytest -v
ruff check api simulator src/predictive_maintenance tests
```
 
Build the frontend:
 
```bash
cd dashboard
npm run build
```
 
## Project Structure
 
| Path | Purpose |
| --- | --- |
| `api/` | FastAPI service, model registry, cycle validation and WebSocket stream |
| `artifacts/<SUBSET>/` | Model `.pkl` (from the Release) and its metadata |
| `configs/` | API settings and risk thresholds |
| `dashboard/` | React + Vite dashboard |
| `data/raw/` | NASA C-MAPSS files (not stored in Git) |
| `docs/` | Architecture notes and model card |
| `notebooks/` | EDA, feature engineering and model training |
| `simulator/` | Replays C-MAPSS test data cycle by cycle |
| `src/rul_pipeline.py`, `src/feature_engineering.py` | Prediction pipeline and features, required to load the model |
| `src/predictive_maintenance/` | Data loader and evaluation metrics |
| `tests/` | Unit, API and simulator tests |
 
## Data
 
NASA C-MAPSS turbofan engine degradation dataset. It is simulated data, so results do not transfer directly to real factory equipment.
 
