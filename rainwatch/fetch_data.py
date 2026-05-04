"""Download daily historical weather from Open-Meteo Archive API."""

from __future__ import annotations

import argparse
from datetime import date

import pandas as pd
import requests

from rainwatch.config import (
    DATA_PATH,
    DEFAULT_LATITUDE,
    DEFAULT_LONGITUDE,
    DEFAULT_START_DATE,
)


ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

DAILY_VARS = [
    "precipitation_sum",
    "temperature_2m_max",
    "temperature_2m_min",
    "weathercode",
    "windspeed_10m_max",
    "relative_humidity_2m_mean",
]


def fetch_daily_archive(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> pd.DataFrame:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(DAILY_VARS),
    }
    r = requests.get(ARCHIVE_URL, params=params, timeout=120)
    r.raise_for_status()
    payload = r.json()
    daily = payload.get("daily") or {}
    if not daily.get("time"):
        raise ValueError("Unexpected API response: missing daily.time")

    df = pd.DataFrame({"date": pd.to_datetime(daily["time"]).normalize()})
    for key in DAILY_VARS:
        if key in daily:
            df[key] = daily[key]
        else:
            df[key] = pd.NA

    df = df.sort_values("date").reset_index(drop=True)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch historical daily weather for RainWatch.")
    parser.add_argument("--lat", type=float, default=DEFAULT_LATITUDE)
    parser.add_argument("--lon", type=float, default=DEFAULT_LONGITUDE)
    parser.add_argument("--start", type=str, default=DEFAULT_START_DATE)
    parser.add_argument(
        "--end",
        type=str,
        default=date.today().isoformat(),
        help="End date inclusive (YYYY-MM-DD).",
    )
    parser.add_argument("--out", type=str, default=DATA_PATH)
    args = parser.parse_args()

    df = fetch_daily_archive(args.lat, args.lon, args.start, args.end)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df)} rows to {args.out}")


if __name__ == "__main__":
    main()
