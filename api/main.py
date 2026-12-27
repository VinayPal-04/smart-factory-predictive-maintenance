"""
FastAPI application entry point.
Mounts routers, sets up CORS from CORS_ORIGINS env var, and loads ML artifacts on startup.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api import model_registry
from api.routers import engines, predict, stream
from api.schemas import ModelInfo

DEFAULT_CORS_ORIGINS = "http://localhost:5173,http://localhost:3000"


def _get_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load per-subset RULPipeline artifacts and config before serving requests."""
    model_registry.load_artifacts()
    yield


app = FastAPI(
    title="Predictive Maintenance API",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict.router)
app.include_router(engines.router)
app.include_router(stream.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


@app.get("/model/info", response_model=ModelInfo, tags=["meta"])
def model_info(subset_id: str | None = None) -> dict:
    """Return metadata, rul_cap, required sensors, and risk thresholds for a subset."""
    try:
        return model_registry.model_info(subset_id)
    except model_registry.SubsetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
