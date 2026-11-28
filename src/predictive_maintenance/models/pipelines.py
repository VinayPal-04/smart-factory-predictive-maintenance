"""
Scikit-learn regression pipelines for FD001 RUL prediction.
"""

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    ExtraTreesRegressor,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def build_baseline_models(random_state: int = 42) -> dict[str, Pipeline]:
    """Return the dictionary of baseline regression pipelines."""
    return {
        "Dummy (mean)": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", DummyRegressor(strategy="mean")),
        ]),
        "Ridge": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=1.0, random_state=random_state)),
        ]),
        "RandomForest": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", RandomForestRegressor(
                n_estimators=200, max_depth=15, min_samples_leaf=5,
                n_jobs=-1, random_state=random_state,
            )),
        ]),
        "ExtraTrees": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", ExtraTreesRegressor(
                n_estimators=200, max_depth=15, min_samples_leaf=5,
                n_jobs=-1, random_state=random_state,
            )),
        ]),
        "HistGradientBoosting": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", HistGradientBoostingRegressor(
                max_iter=300, max_depth=8, learning_rate=0.05,
                min_samples_leaf=20, random_state=random_state,
            )),
        ]),
    }


def build_best_hgb_pipeline(random_state: int = 42) -> Pipeline:
    """Return the tuned HistGradientBoosting pipeline selected in FD001 experiments."""
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", HistGradientBoostingRegressor(
            max_iter=500,
            max_depth=8,
            learning_rate=0.02,
            min_samples_leaf=20,
            random_state=random_state,
        )),
    ])
