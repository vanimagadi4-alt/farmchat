"""Standalone evaluation and test script for the trained intent model.

Run from project root:
    python ml/evaluate_model.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from ml.text_preprocessor import preprocess_text


SAMPLE_QUERIES = [
    "Hello good morning",
    "How to grow rice in kharif season?",
    "Best fertilizer for wheat crop",
    "Tomato leaves have brown spots",
    "How to test my farm soil pH?",
    "Will it rain today?",
    "Tell me about PM Kisan 6000 scheme",
    "How to apply for crop insurance PMFBY?",
    "ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?",
    "ಪಿಎಂ ಕಿಸಾನ್ ಯೋಜನೆ ಮಾಹಿತಿ",
    "धान की खेती कैसे करें",
    "पीएम किसान योजना की जानकारी",
    "Tell me a joke about space rockets",
]


def evaluate_samples() -> None:
    model = joblib.load(config.MODEL_PATH)
    vectorizer = joblib.load(config.VECTORIZER_PATH)
    with open(config.METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    print("=== Stored Model Metrics ===")
    print(f"Hold-out Accuracy : {metrics['test_accuracy'] * 100:.2f}%")
    print(f"CV Mean Accuracy  : {metrics['cv_mean_accuracy'] * 100:.2f}%")
    print(f"Intents           : {metrics['num_intents']}")
    print(f"Trained at        : {metrics['trained_at']}")

    print("\n=== Sample Predictions ===")
    print(f"{'Query':<44} {'Predicted Intent':<24} {'Confidence':>10}")
    print("-" * 82)
    for query in SAMPLE_QUERIES:
        cleaned = preprocess_text(query)
        vec = vectorizer.transform([cleaned])
        probs = model.predict_proba(vec)[0]
        best_idx = int(probs.argmax())
        intent = model.classes_[best_idx]
        conf = float(probs[best_idx])
        status = intent if conf >= config.CONFIDENCE_THRESHOLD else "fallback (unknown)"
        print(f"{query:<44} {status:<24} {conf * 100:>9.1f}%")


if __name__ == "__main__":
    evaluate_samples()
