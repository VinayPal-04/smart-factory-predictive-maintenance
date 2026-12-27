import numpy as np
import pandas as pd

KEYS = ["engine_id", "cycle"]


def regime_of(df):
    return (df["setting_1"].round().astype(int).astype(str) + "_"
            + df["setting_3"].round().astype(int).astype(str))


def fit_config(df, sensors, trend_strength, base_cfg):
    # Learn regime statistics and sensor lists from TRAINING data only.
    regimes = regime_of(df)
    grouped = df.groupby(regimes)[sensors]
    nunique = grouped.nunique().max()
    varying = [s for s in sensors if nunique[s] > 1]
    means, stds = grouped.mean()[varying], grouped.std()[varying]
    cfg = dict(base_cfg)
    cfg.update({
        "sensors": varying,
        "temporal_sensors": [s for s in varying if trend_strength[s] >= base_cfg["min_trend_strength"]],
        "regimes": sorted(regimes.unique().tolist()),
        "regime_mean": means.to_dict(orient="index"),
        "regime_std": stds.to_dict(orient="index"),
    })
    return cfg


def normalise_by_regime(df, cfg):
    regimes = regime_of(df)
    unknown = set(regimes) - set(cfg["regimes"])
    if unknown:
        raise ValueError(f"Unseen operating regimes: {unknown}")
    sensors = cfg["sensors"]
    mean = pd.DataFrame.from_dict(cfg["regime_mean"], orient="index").loc[regimes, sensors].to_numpy()
    std = pd.DataFrame.from_dict(cfg["regime_std"], orient="index").loc[regimes, sensors].to_numpy()
    safe = np.where(std > 1e-8, std, np.inf)
    out = pd.DataFrame((df[sensors].to_numpy() - mean) / safe, columns=sensors, index=df.index)
    return out


def _rolling(z, ids, window, min_periods, how):
    r = z.groupby(ids, sort=False).rolling(window, min_periods=min_periods)
    return getattr(r, how)().reset_index(level=0, drop=True).sort_index()


def add_age_features(df, z, cfg):
    out = pd.DataFrame(index=df.index)
    out["history_fraction"] = (df["cycle"] / cfg["baseline_cycles"]).clip(upper=1.0)
    if len(cfg["regimes"]) > 1:
        regimes = regime_of(df)
        for r in cfg["regimes"]:
            out[f"regime_{r}"] = (regimes == r).astype(int)
    return out


def add_lag_features(df, z, cfg):
    cols = cfg["temporal_sensors"]
    grouped = z[cols].groupby(df["engine_id"], sort=False)
    first = grouped.transform("first")
    parts = [grouped.shift(k).fillna(first).add_suffix(f"__lag{k}") for k in cfg["lags"]]
    return pd.concat(parts, axis=1)


def add_rolling_features(df, z, cfg):
    cols, ids = cfg["temporal_sensors"], df["engine_id"]
    parts = [_rolling(z[cols], ids, w, 1, "mean").add_suffix(f"__mean{w}") for w in cfg["mean_windows"]]
    w = cfg["std_window"]
    parts.append(_rolling(z[cols], ids, w, 2, "std").fillna(0.0).add_suffix(f"__std{w}"))
    return pd.concat(parts, axis=1)


def add_trend_features(df, z, cfg):
    # Least-squares slope = sum((t - t_mean) * y) / sum((t - t_mean)^2) over a trailing window.
    cols, w = cfg["temporal_sensors"], cfg["slope_window"]
    result = np.zeros((len(df), len(cols)))
    values = z[cols].to_numpy()
    for pos in df.groupby("engine_id", sort=False).indices.values():
        y = values[pos]
        for i in range(cfg["slope_min_periods"] - 1, len(pos)):
            window = y[max(0, i - w + 1): i + 1]
            t = np.arange(len(window)) - (len(window) - 1) / 2
            result[pos[i]] = t @ window / (t @ t)
    return pd.DataFrame(result, columns=[f"{c}__slope{w}" for c in cols], index=df.index)


def add_baseline_features(df, z, cfg):
    cols, ids, n = cfg["temporal_sensors"], df["engine_id"], cfg["baseline_cycles"]
    # Expanding mean of the first n cycles, then frozen.
    early = z[cols].where(df["cycle"] <= n, axis=0)
    counts = early.notna().groupby(ids, sort=False).cumsum()
    baseline = early.fillna(0.0).groupby(ids, sort=False).cumsum() / counts
    recent = _rolling(z[cols], ids, cfg["mean_windows"][0], 1, "mean")
    out = (recent - baseline).add_suffix("__baseline_delta")
    out["health_deviation"] = out.abs().mean(axis=1)
    return out


STEPS = [add_age_features, add_lag_features, add_rolling_features,
         add_trend_features, add_baseline_features]


def build_features(df, cfg):
    # Returns engine_id, cycle and model features. No target column is read.
    df = df.sort_values(KEYS).reset_index(drop=True)
    z = normalise_by_regime(df, cfg)
    parts = [df[KEYS], z.add_suffix("__z")] + [step(df, z, cfg) for step in STEPS]
    return pd.concat(parts, axis=1)
