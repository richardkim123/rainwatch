"""Build supervised dataset: predict next-day rain from same-day and lagged signals."""

from __future__ import annotations

import numpy as np
import pandas as pd

from rainwatch.config import RAIN_MM_THRESHOLD

# Human-readable labels for plots and UI (column name → text)
FEATURE_DISPLAY_NAMES = {
    "precip_today": "Precipitation today (mm)",
    "precip_lag1": "Precipitation yesterday (mm)",
    "precip_lag2": "Precipitation 2 days ago (mm)",
    "precip_roll7": "7-day average precipitation (mm)",
    "tmax": "Daily high temperature (°C)",
    "tmin": "Daily low temperature (°C)",
    "wcode": "Weather code (category)",
    "wspd": "Max wind speed (km/h)",
    "rh": "Mean relative humidity (%)",
    "doy_sin": "Season (sine)",
    "doy_cos": "Season (cosine)",
    "month": "Month (1–12)",
}


def _numeric(raw: pd.Series) -> pd.Series:
    return pd.to_numeric(raw, errors="coerce")


def build_dataset(raw: pd.DataFrame) -> pd.DataFrame:
    """
    Target: rain on day t+1 if precipitation_sum >= threshold (mm).
    Features use information available through end of day t.
    """
    df = raw.sort_values("date").reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()

    p = _numeric(df["precipitation_sum"]).fillna(0.0)
    next_p = p.shift(-1)
    y = (next_p >= RAIN_MM_THRESHOLD).astype("Int64")

    # Last calendar row has no observed "tomorrow"
    df = df.iloc[:-1].copy()
    y = y.iloc[:-1]
    p = p.iloc[:-1]
    next_p = next_p.iloc[:-1]

    out = pd.DataFrame({"date": df["date"].values, "rain_next_day": y.astype(int).values})

    out["precip_today"] = p.values
    out["precip_lag1"] = p.shift(1).fillna(0.0).values
    out["precip_lag2"] = p.shift(2).fillna(0.0).values
    roll7 = p.rolling(7, min_periods=1).mean()
    out["precip_roll7"] = roll7.values

    out["tmax"] = _numeric(df["temperature_2m_max"]).values
    out["tmin"] = _numeric(df["temperature_2m_min"]).values
    out["wcode"] = _numeric(df["weathercode"]).values
    out["wspd"] = _numeric(df["windspeed_10m_max"]).values
    out["rh"] = _numeric(df["relative_humidity_2m_mean"]).values

    doy = df["date"].dt.dayofyear
    out["doy_sin"] = np.sin(2 * np.pi * (doy / 365.25)).values
    out["doy_cos"] = np.cos(2 * np.pi * (doy / 365.25)).values
    out["month"] = df["date"].dt.month.astype(float).values

    feature_cols = [
        "precip_today",
        "precip_lag1",
        "precip_lag2",
        "precip_roll7",
        "tmax",
        "tmin",
        "wcode",
        "wspd",
        "rh",
        "doy_sin",
        "doy_cos",
        "month",
    ]

    X = out[feature_cols].replace([np.inf, -np.inf], np.nan)
    medians = X.median(numeric_only=True)
    X = X.fillna(medians)
    return pd.concat([out[["date", "rain_next_day"]], X], axis=1)


def get_xy(table: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    y = table["rain_next_day"]
    X = table.drop(columns=["date", "rain_next_day"])
    return X, y
