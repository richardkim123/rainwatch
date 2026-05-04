"""Defaults for RainWatch — Santa Barbara, CA."""

# Downtown Santa Barbara (approx.)
DEFAULT_LATITUDE = 34.4208
DEFAULT_LONGITUDE = -119.6982
DEFAULT_CITY_LABEL = "Santa Barbara, CA"

# Historical archive window (Open-Meteo archive availability varies by variable)
DEFAULT_START_DATE = "2000-01-01"

# Binary rain target: next calendar day has at least this much precipitation (mm)
RAIN_MM_THRESHOLD = 0.1

# Train/test split by time (fraction of rows reserved for test, most recent dates)
TEST_FRACTION = 0.2

# Persisted artifacts
DATA_PATH = "data/daily_weather.csv"
MODEL_DIR = "models"
MODEL_PATH = "models/rain_model.joblib"
METRICS_PATH = "models/metrics.json"
