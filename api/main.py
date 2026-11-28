"""
FastAPI application entry point.
Mounts routers, sets up CORS, loads ML artifacts on startup.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import model_registry
from api.routers import predict, engines, stream


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs on startup: load model pkl files before serving any request."""
    model_registry.load_artifacts()
    yield
    # Add teardown logic here if needed


app = FastAPI(
    title="Predictive Maintenance API",
    version="0.1.0",
    lifespan=lifespan,
)

# Allow the Vite dev server (port 5173) — restrict origins in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route groups
app.include_router(predict.router)
app.include_router(engines.router)
app.include_router(stream.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


@app.get("/model/info", tags=["meta"])
def model_info() -> dict:
    """Shows what artifacts are currently loaded."""
    return model_registry.model_info()
