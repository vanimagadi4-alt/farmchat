"""Central configuration for the Smart Farming Assistant Chatbot.

All paths, theme colors, ML thresholds, and API settings live here so
beginners can customize the application from a single file.
"""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Project Directories & File Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
DB_DIR = BASE_DIR / "database"
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

INTENTS_PATH = DATA_DIR / "farming_intents.json"
DATASET_CSV_PATH = DATA_DIR / "farming_dataset.csv"
CROPS_DATA_PATH = DATA_DIR / "crops_data.json"
DISEASES_DATA_PATH = DATA_DIR / "diseases_data.json"
SOIL_DATA_PATH = DATA_DIR / "soil_data.json"
SCHEMES_DATA_PATH = DATA_DIR / "schemes_data.json"

MODEL_PATH = MODELS_DIR / "intent_model.joblib"
VECTORIZER_PATH = MODELS_DIR / "tfidf_vectorizer.joblib"
LABEL_METADATA_PATH = MODELS_DIR / "label_encoder.joblib"
METRICS_PATH = MODELS_DIR / "model_metrics.json"
CONFUSION_MATRIX_PATH = MODELS_DIR / "confusion_matrix.png"

DATABASE_PATH = DB_DIR / "smart_farming.db"

# Ensure runtime directories exist
for _directory in (DATA_DIR, MODELS_DIR, DB_DIR, FONTS_DIR):
    _directory.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Application Metadata
# ---------------------------------------------------------------------------
APP_TITLE = "Smart Farming Assistant Chatbot"
APP_VERSION = "1.0.0"
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "en")
SUPPORTED_LANGUAGES = ("en", "kn", "hi")
LANGUAGE_NAMES = {
    "en": "English",
    "kn": "ಕನ್ನಡ (Kannada)",
    "hi": "हिंदी (Hindi)",
}


# ---------------------------------------------------------------------------
# Chatbot / ML Settings
# ---------------------------------------------------------------------------
# Minimum probability needed before accepting a predicted intent.
# Below this threshold the chatbot replies politely that it didn't understand.
CONFIDENCE_THRESHOLD = 0.22
HIGH_CONFIDENCE_THRESHOLD = 0.45


# ---------------------------------------------------------------------------
# Weather API Settings (OpenWeatherMap)
# ---------------------------------------------------------------------------
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
OPENWEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Bengaluru")
WEATHER_TIMEOUT_SECONDS = 8


# ---------------------------------------------------------------------------
# Theme Colors (Modern Agricultural Green & White Palette, RGBA 0..1)
# ---------------------------------------------------------------------------
COLORS = {
    "primary": (0.11, 0.37, 0.13, 1.0),          # Deep forest green  #1B5E20
    "primary_mid": (0.18, 0.49, 0.20, 1.0),      # Leaf green         #2E7D32
    "primary_light": (0.30, 0.69, 0.31, 1.0),    # Fresh green        #4CAF50
    "accent": (0.98, 0.66, 0.15, 1.0),           # Harvest amber      #FAA826
    "bg": (0.95, 0.97, 0.95, 1.0),               # Soft mint-white    #F2F8F2
    "surface": (1.0, 1.0, 1.0, 1.0),             # Pure white         #FFFFFF
    "surface_alt": (0.91, 0.96, 0.91, 1.0),      # Light green tint   #E8F5E9
    "user_bubble": (0.18, 0.49, 0.20, 1.0),      # User message green #2E7D32
    "bot_bubble": (1.0, 1.0, 1.0, 1.0),          # Bot message white  #FFFFFF
    "text_dark": (0.11, 0.17, 0.12, 1.0),        # Charcoal green     #1C2B1E
    "text_muted": (0.35, 0.43, 0.36, 1.0),       # Muted slate green  #596E5C
    "border": (0.80, 0.87, 0.80, 1.0),           # Subtle border      #CCDECC
    "danger": (0.78, 0.16, 0.16, 1.0),           # Alert red          #C62828
    "warning": (0.90, 0.49, 0.00, 1.0),          # Caution orange     #E67D00
    "info": (0.08, 0.40, 0.75, 1.0),             # Sky blue           #1565C0
    "white": (1.0, 1.0, 1.0, 1.0),
}
