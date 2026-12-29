"""Tests for NLP preprocessing, dataset generation, and TF-IDF + Logistic Regression model."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from ml.generate_dataset import build_dataset_dataframe
from ml.text_preprocessor import detect_language, preprocess_text


def test_detect_language_scripts():
    assert detect_language("How to grow rice?") == "en"
    assert detect_language("ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?") == "kn"
    assert detect_language("धान की खेती कैसे करें?") == "hi"


def test_preprocess_preserves_indic_and_cleans_english():
    en_clean = preprocess_text("Hello!! How to grow Rice?")
    assert "rice" in en_clean
    assert "!" not in en_clean

    kn_clean = preprocess_text("ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?")
    assert "ಭತ್ತ" in kn_clean
    assert "?" not in kn_clean

    hi_clean = preprocess_text("धान की खेती कैसे करें?")
    assert "धान" in hi_clean
    assert "खेती" in hi_clean


def test_dataset_integrity():
    df = build_dataset_dataframe()
    assert len(df) >= 200
    assert df["intent"].nunique() >= 20
    assert set(["en", "kn", "hi"]).issubset(set(df["language"].unique()))
    assert df["clean_text"].str.len().min() > 0


def test_trained_model_artifacts_exist_and_meet_accuracy():
    assert config.MODEL_PATH.exists(), "Run ml/train_model.py first"
    assert config.VECTORIZER_PATH.exists()
    assert config.METRICS_PATH.exists()
    assert config.CONFUSION_MATRIX_PATH.exists()

    with open(config.METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    assert metrics["test_accuracy"] >= 0.70
    assert metrics["cv_mean_accuracy"] >= 0.70
