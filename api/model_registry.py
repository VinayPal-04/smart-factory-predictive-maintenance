"""
Model registry — loads per-subset RULPipeline artifacts and API thresholds config.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib

DEFAULT_ARTIFACTS_DIR = Path("artifacts")
DEFAULT_API_CONFIG_PATH = Path("configs/api.json")
DEFAULT_RISK_THRESHOLDS = {
    "CRITICAL": 30,
    "WARNING": 60,
}


class SubsetNotFoundError(KeyError):
    """Raised when a requested subset_id has no loaded model."""


@dataclass
class ModelEntry:
    subset_id: str
    pipeline: Any
    metadata: dict[str, Any]
    model_path: Path
    required_columns: list[str]
    required_sensors: list[str]
    rul_cap: int | float | None


_registry: dict[str, ModelEntry] = {}
_risk_thresholds: dict[str, int] = dict(DEFAULT_RISK_THRESHOLDS)
_default_subset: str = "FD001"


def _load_api_config(config_path: Path) -> None:
    global _risk_thresholds, _default_subset
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        thresholds = cfg.get("risk_thresholds", DEFAULT_RISK_THRESHOLDS)
        _risk_thresholds = {k: int(v) for k, v in thresholds.items()}
        _default_subset = str(cfg.get("default_subset", "FD001")).upper()
        print(f"[registry] loaded API config from {config_path}")
    else:
        _risk_thresholds = dict(DEFAULT_RISK_THRESHOLDS)
        _default_subset = "FD001"
        print(f"[registry] {config_path} not found — using default risk thresholds")


def _configure_single_request_jobs(pipeline: Any) -> None:
    estimator = getattr(pipeline, "estimator", None)
    if estimator is not None and hasattr(estimator, "n_jobs"):
        estimator.n_jobs = 1


def load_artifacts(
    artifacts_dir: Path | str | None = None,
    config_path: Path | str | None = None,
) -> None:
    """Load per-subset RULPipeline artifacts from artifacts/<subset>/ and config."""
    global _registry

    cfg_path = Path(config_path or os.getenv("API_CONFIG_PATH", str(DEFAULT_API_CONFIG_PATH)))
    _load_api_config(cfg_path)

    base_dir = Path(artifacts_dir or os.getenv("ARTIFACTS_DIR", str(DEFAULT_ARTIFACTS_DIR)))
    loaded: dict[str, ModelEntry] = {}

    if base_dir.exists():
        for subdir in sorted(p for p in base_dir.iterdir() if p.is_dir()):
            subset_id = subdir.name.upper()
            model_path = subdir / f"{subset_id}_best_model.pkl"
            if not model_path.exists():
                continue

            pipeline = joblib.load(model_path)
            _configure_single_request_jobs(pipeline)

            metadata_path = subdir / f"{subset_id}_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
            else:
                metadata = dict(getattr(pipeline, "metadata", {}) or {})

            required_columns = list(pipeline.required_columns)
            required_sensors = [c for c in required_columns if c.startswith("sensor_")]
            rul_cap = metadata.get("rul_cap")

            loaded[subset_id] = ModelEntry(
                subset_id=subset_id,
                pipeline=pipeline,
                metadata=metadata,
                model_path=model_path,
                required_columns=required_columns,
                required_sensors=required_sensors,
                rul_cap=rul_cap,
            )
            print(f"[registry] loaded {subset_id} model from {model_path}")

    _registry = loaded
    if not _registry:
        print(f"[registry] no subset models found in {base_dir}")


def get_entry(subset_id: str) -> ModelEntry:
    """Return the loaded ModelEntry for subset_id or raise SubsetNotFoundError."""
    key = subset_id.strip().upper()
    if key not in _registry:
        raise SubsetNotFoundError(f"Unknown or unloaded subset '{subset_id}'.")
    return _registry[key]


def list_subsets() -> list[str]:
    """Return sorted list of loaded subset IDs."""
    return sorted(_registry.keys())


def get_thresholds() -> dict[str, int]:
    """Return configured risk thresholds."""
    return dict(_risk_thresholds)


def get_default_subset() -> str:
    return _default_subset


def model_info(subset_id: str | None = None) -> dict[str, Any]:
    """Return model metadata, rul_cap, required sensors, and risk thresholds."""
    target_subset = (subset_id or _default_subset).strip().upper()
    entry = get_entry(target_subset)
    return {
        "subset_id": entry.subset_id,
        "loaded_subsets": list_subsets(),
        "model_loaded": True,
        "model_path": str(entry.model_path),
        "rul_cap": entry.rul_cap,
        "required_sensors": entry.required_sensors,
        "risk_thresholds": get_thresholds(),
        "metadata": entry.metadata,
    }
