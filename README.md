# RainWatch

Next-day **rain** prediction for a fixed location (default: **Santa Barbara, CA**): binary target if tomorrow’s daily precipitation is at least **0.1 mm**, using historical daily features from the [Open-Meteo Archive API](https://open-meteo.com/en/docs/historical-weather-api).

## Setup

From this directory (`rainwatch/`):

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
```

## Pipeline

1. **Download daily weather** (CSV under `data/`):

```bash
python -m rainwatch.fetch_data
```

Optional: `--lat`, `--lon`, `--start`, `--end`, `--out`.

2. **Train** (time-ordered holdout; saves `models/rain_model.joblib` and `models/metrics.json`):

```bash
python -m rainwatch.train --model hgb
```

Use `--model logistic` for a linear baseline.

3. **Dashboard**:

```bash
streamlit run rainwatch/app.py
```

## Method (resume-ready)

- **Data**: daily aggregates; reproducible API pull.
- **Target**: \(P(\text{rain tomorrow} \mid \text{features through today})\).
- **Features**: same-day and lagged precipitation, 7-day mean precip, temperature bounds, weather code, wind, humidity, seasonal encoding.
- **Validation**: last **20%** of dates as test (no random shuffle; avoids leakage).
- **Metrics**: ROC-AUC, Brier score, log loss, reliability diagram data.

## Limits

Short-horizon coastal weather is noisy; this project emphasizes **honest evaluation** and **probability calibration**, not trading advice.
