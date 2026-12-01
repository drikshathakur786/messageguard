import json
import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score, precision_score, recall_score, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from src.data_loader import load_dataset
from src.preprocessor import clean_text

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def build_pipeline(classifier):
    """Encapsulates TF-IDF vectorization and classification to avoid data leakage."""
    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                preprocessor=clean_text,
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True,
            ),
        ),
        ("classifier", classifier),
    ])


def evaluate_model(name: str, pipeline, X_test, y_test) -> dict:
    """Computes comprehensive evaluation metrics for a trained pipeline."""
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1] if hasattr(pipeline, "predict_proba") else None

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()

    metrics = {
        "model_name": name,
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, pos_label=1, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, pos_label=1, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, pos_label=1, zero_division=0)), 4),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "true_negatives": int(tn),
        "false_negatives": int(fn),
    }
    return metrics


def train_and_evaluate():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("        MESSAGEGUARD: MODEL TRAINING & BENCHMARKING        ")
    print("=" * 60)

    # 1. Load (downloading raw dataset on fresh environments) and deduplicate
    df = load_dataset(auto_download=True)
    initial_count = len(df)
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)
    print(f"Loaded {initial_count} records. Deduplicated to {len(df)} unique messages.")

    # 2. Stratified train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["is_spam"],
        test_size=0.20,
        random_state=42,
        stratify=df["is_spam"],
    )

    print(f"Training set: {len(X_train)} samples ({y_train.sum()} spam)")
    print(f"Test set    : {len(X_test)} samples ({y_test.sum()} spam)")
    print("-" * 60)

    # 3. Define candidate models
    candidates = {
        "Multinomial Naive Bayes": build_pipeline(MultinomialNB(alpha=0.1)),
        "Logistic Regression": build_pipeline(LogisticRegression(C=5.0, max_iter=1000, random_state=42)),
    }

    results = []
    trained_pipelines = {}

    for name, pipeline in candidates.items():
        print(f"Training {name}...")
        pipeline.fit(X_train, y_train)
        metrics = evaluate_model(name, pipeline, X_test, y_test)
        results.append(metrics)
        trained_pipelines[name] = pipeline

        print(f"  Accuracy : {metrics['accuracy'] * 100:.2f}%")
        print(f"  Precision: {metrics['precision'] * 100:.2f}% (FP: {metrics['false_positives']})")
        print(f"  Recall   : {metrics['recall'] * 100:.2f}% (FN: {metrics['false_negatives']})")
        print(f"  F1-Score : {metrics['f1_score'] * 100:.2f}%")
        print("-" * 60)

    # 4. Select winner based on F1-Score (balances Precision and Recall)
    best_result = max(results, key=lambda m: (m["f1_score"], m["precision"]))
    best_name = best_result["model_name"]
    best_pipeline = trained_pipelines[best_name]

    print(f"SELECTED MODEL: {best_name} (F1: {best_result['f1_score']:.4f})")

    # 5. Save model artifact and evaluation report
    model_path = MODELS_DIR / "best_model_pipeline.joblib"
    metrics_path = MODELS_DIR / "evaluation_report.json"

    joblib.dump(best_pipeline, model_path)
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "best_model": best_name,
                "comparison": results,
                "vocab_size": len(best_pipeline.named_steps["tfidf"].vocabulary_),
            },
            f,
            indent=2,
        )

    print(f"Model artifact saved to: {model_path}")
    print(f"Evaluation report saved to: {metrics_path}")
    print("=" * 60)
    return results


if __name__ == "__main__":
    train_and_evaluate()
