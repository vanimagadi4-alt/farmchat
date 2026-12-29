"""Generate a clean tabular CSV dataset from farming_intents.json.

Run from project root:
    python ml/generate_dataset.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

# Allow running directly as a script from any directory
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from ml.text_preprocessor import detect_language, preprocess_text


def build_dataset_dataframe(intents_path: Path = config.INTENTS_PATH) -> pd.DataFrame:
    """Load JSON intents and flatten every pattern into a labeled DataFrame."""
    with open(intents_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    for intent in data["intents"]:
        tag = intent["tag"]
        category = intent.get("category", "general")
        for pattern in intent["patterns"]:
            cleaned = preprocess_text(pattern)
            lang = detect_language(pattern)
            rows.append(
                {
                    "text": pattern.strip(),
                    "clean_text": cleaned,
                    "intent": tag,
                    "category": category,
                    "language": lang,
                }
            )

    df = pd.DataFrame(rows).drop_duplicates(subset=["text", "intent"]).reset_index(drop=True)
    return df


def save_dataset_csv(output_path: Path = config.DATASET_CSV_PATH) -> pd.DataFrame:
    """Build and save the training CSV dataset."""
    df = build_dataset_dataframe()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    dataset_df = save_dataset_csv()
    print("=" * 60)
    print("Smart Farming Dataset Generated Successfully!")
    print("=" * 60)
    print(f"Saved to       : {config.DATASET_CSV_PATH}")
    print(f"Total samples  : {len(dataset_df)}")
    print(f"Total intents  : {dataset_df['intent'].nunique()}")
    print("\nSamples by language:")
    print(dataset_df["language"].value_counts().to_string())
    print("\nSamples per intent:")
    print(dataset_df["intent"].value_counts().sort_index().to_string())
