"""
Regression evaluation metrics and RUL-range error analysis.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(y_true, y_pred) -> dict[str, float]:
    """Return MAE, RMSE, and R² for RUL predictions."""
    return {
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred)),
    }


def evaluate_by_rul_range(
    y_true: pd.Series | np.ndarray,
    y_pred: np.ndarray,
) -> pd.DataFrame:
    """Break down absolute prediction error across 0-30, 31-60, and >60 RUL buckets."""
    df = pd.DataFrame({"y_true": np.asarray(y_true), "y_pred": np.asarray(y_pred)})
    df["abs_error"] = np.abs(df["y_true"] - df["y_pred"])
    df["rul_range"] = pd.cut(
        df["y_true"],
        bins=[0, 30, 60, float("inf")],
        labels=["0-30", "31-60", ">60"],
        right=True,
    )
    return (
        df.groupby("rul_range", observed=False)
        .agg(
            count=("abs_error", "size"),
            mean_abs_error=("abs_error", "mean"),
            median_abs_error=("abs_error", "median"),
        )
        .round(2)
    )
