"""Environment diagnostic script checking libraries, fonts, ML model, and SQLite DB.

Run from project root:
    python scripts/check_env.py
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from backend.localization import find_multilingual_font


REQUIRED_PACKAGES = [
    "sklearn",
    "pandas",
    "numpy",
    "nltk",
    "joblib",
    "requests",
    "matplotlib",
    "kivy",
    "pytest",
    "sqlite3",
]


def main() -> None:
    print("=== Smart Farming Assistant Environment Check ===")
    print(f"Python Version : {sys.version.split()[0]}")
    print(f"Project Folder : {config.BASE_DIR}")
    print("\n--- Required Libraries ---")
    all_ok = True
    for pkg in REQUIRED_PACKAGES:
        try:
            mod = importlib.import_module(pkg)
            ver = getattr(mod, "__version__", "built-in")
            print(f"  [OK]   {pkg:<12} ({ver})")
        except ImportError:
            print(f"  [MISS] {pkg:<12}")
            all_ok = False

    print("\n--- Optional Libraries ---")
    for opt in ("speech_recognition", "pyaudio", "dotenv"):
        try:
            importlib.import_module(opt)
            print(f"  [OK]   {opt}")
        except ImportError:
            print(f"  [OPT]  {opt} (not installed)")

    print("\n--- Key Project Artifacts ---")
    for label, path in [
        ("Intents JSON", config.INTENTS_PATH),
        ("Dataset CSV", config.DATASET_CSV_PATH),
        ("ML Model", config.MODEL_PATH),
        ("TF-IDF Vectorizer", config.VECTORIZER_PATH),
        ("Model Metrics", config.METRICS_PATH),
        ("SQLite Database", config.DATABASE_PATH),
    ]:
        status = "EXISTS" if path.exists() else "MISSING"
        print(f"  [{status:<7}] {label}: {path.name}")

    print(f"\nDetected Multilingual Font: {find_multilingual_font('kn')}")
    print("\nOverall Status:", "READY!" if all_ok else "Install missing packages via requirements.txt")


if __name__ == "__main__":
    main()
