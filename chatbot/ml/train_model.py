"""Train, evaluate, and save the TF-IDF + Logistic Regression intent classifier.

Run from project root:
    python ml/train_model.py
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend so plotting works everywhere
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import FeatureUnion

# Ensure project root is importable when executed directly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from ml.generate_dataset import save_dataset_csv
from ml.text_preprocessor import preprocess_text


def create_vectorizer() -> FeatureUnion:
    """Combine word n-grams and character n-grams using TF-IDF.

    Why both?
    - Word n-grams capture exact phrases like "pm kisan" or "leaf blight".
    - Character n-grams (char_wb) handle typos, word endings, and Kannada/Hindi
      scripts gracefully without needing complex language-specific stemmers.
    """
    return FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    token_pattern=r"(?u)\S+",
                    sublinear_tf=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(2, 5),
                    sublinear_tf=True,
                ),
            ),
        ]
    )


def plot_confusion_matrix(y_true, y_pred, labels, output_path: Path) -> None:
    """Save a readable confusion matrix image for reports and presentations."""
    fig, ax = plt.subplots(figsize=(13, 11))
    disp = ConfusionMatrixDisplay.from_predictions(
        y_true,
        y_pred,
        labels=labels,
        cmap="Greens",
        xticks_rotation=90,
        ax=ax,
        colorbar=False,
    )
    disp.ax_.set_title(
        "Smart Farming Chatbot - Intent Classification Confusion Matrix",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def train_and_save() -> dict:
    """Execute the full ML training, evaluation, and artifact-saving pipeline."""
    # Step 1: Build/refresh dataset CSV
    df = save_dataset_csv(config.DATASET_CSV_PATH)
    df["clean_text"] = df["text"].apply(preprocess_text)

    X_text = df["clean_text"].values
    y = df["intent"].values
    classes = sorted(df["intent"].unique().tolist())

    # Stratify by (intent, language) when every combo has >=2 samples so EN/KN/HI
    # are represented fairly in both training and test splits.
    combo = df["intent"].astype(str) + "__" + df["language"].astype(str)
    stratify_target = combo.values if combo.value_counts().min() >= 2 else y

    # Step 2: Train/Test split (80% training, 20% testing)
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        X_text,
        y,
        test_size=0.20,
        random_state=42,
        stratify=stratify_target,
    )

    # Step 3: TF-IDF Vectorization
    vectorizer = create_vectorizer()
    X_train_vec = vectorizer.fit_transform(X_train_text)
    X_test_vec = vectorizer.transform(X_test_text)

    # Step 4: Train Logistic Regression Classifier
    model = LogisticRegression(
        C=12.0,
        max_iter=2000,
        class_weight="balanced",
        random_state=42,
    )
    model.fit(X_train_vec, y_train)

    # Step 5: Evaluate on hold-out test set
    y_pred = model.predict(X_test_vec)
    test_accuracy = float(accuracy_score(y_test, y_pred))
    macro_precision = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    macro_recall = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    macro_f1 = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

    # Step 6: 5-fold Stratified Cross-Validation on full dataset
    cv_vectorizer = create_vectorizer()
    X_all_vec = cv_vectorizer.fit_transform(X_text)
    min_class_count = int(df["intent"].value_counts().min())
    n_splits = max(2, min(5, min_class_count))
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    cv_model = LogisticRegression(
        C=12.0, max_iter=2000, class_weight="balanced", random_state=42
    )
    cv_scores = cross_val_score(cv_model, X_all_vec, y, cv=cv, scoring="accuracy")

    # Step 7: Refit final model on 100% of dataset so production chatbot has maximum knowledge
    final_vectorizer = create_vectorizer()
    X_full_vec = final_vectorizer.fit_transform(X_text)
    final_model = LogisticRegression(
        C=12.0, max_iter=2000, class_weight="balanced", random_state=42
    )
    final_model.fit(X_full_vec, y)

    # Step 8: Save confusion matrix image from the hold-out test split
    plot_confusion_matrix(y_test, y_pred, classes, config.CONFUSION_MATRIX_PATH)

    # Step 9: Save Joblib artifacts
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_model, config.MODEL_PATH)
    joblib.dump(final_vectorizer, config.VECTORIZER_PATH)

    metadata = {
        "classes": final_model.classes_.tolist(),
        "total_samples": int(len(df)),
        "train_samples": int(len(X_train_text)),
        "test_samples": int(len(X_test_text)),
        "num_intents": int(len(classes)),
        "test_accuracy": round(test_accuracy, 4),
        "macro_precision": round(macro_precision, 4),
        "macro_recall": round(macro_recall, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "cv_folds": int(n_splits),
        "cv_mean_accuracy": round(float(np.mean(cv_scores)), 4),
        "cv_std_accuracy": round(float(np.std(cv_scores)), 4),
        "language_distribution": df["language"].value_counts().to_dict(),
        "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    joblib.dump(metadata, config.LABEL_METADATA_PATH)

    with open(config.METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("=" * 65)
    print("Smart Farming Intent Classifier - Training Complete!")
    print("=" * 65)
    print(f"Dataset size        : {len(df)} samples across {len(classes)} intents")
    print(f"Train / Test split  : {len(X_train_text)} / {len(X_test_text)}")
    print(f"Hold-out Accuracy   : {test_accuracy * 100:.2f}%")
    print(f"Macro Precision     : {macro_precision * 100:.2f}%")
    print(f"Macro Recall        : {macro_recall * 100:.2f}%")
    print(f"Macro F1-Score      : {macro_f1 * 100:.2f}%")
    print(f"Weighted F1-Score   : {weighted_f1 * 100:.2f}%")
    print(
        f"{n_splits}-Fold CV Accuracy  : {np.mean(cv_scores) * 100:.2f}% "
        f"(+/- {np.std(cv_scores) * 100:.2f}%)"
    )
    print("\nClassification Report (Hold-out Test Set):")
    print(classification_report(y_test, y_pred, zero_division=0))
    print(f"Saved model         : {config.MODEL_PATH}")
    print(f"Saved vectorizer    : {config.VECTORIZER_PATH}")
    print(f"Saved metrics JSON  : {config.METRICS_PATH}")
    print(f"Saved matrix chart  : {config.CONFUSION_MATRIX_PATH}")
    return metadata


if __name__ == "__main__":
    train_and_save()
