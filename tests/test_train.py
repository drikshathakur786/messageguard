import json
from pathlib import Path
import joblib
import numpy as np


def test_saved_model_artifact_exists():
    model_path = Path("models/best_model_pipeline.joblib")
    assert model_path.is_file(), "Saved model pipeline artifact not found."


def test_model_pipeline_structure():
    model_path = Path("models/best_model_pipeline.joblib")
    pipeline = joblib.load(model_path)
    assert hasattr(pipeline, "named_steps")
    assert "tfidf" in pipeline.named_steps
    assert "classifier" in pipeline.named_steps


def test_model_prediction_and_probability_calibration():
    model_path = Path("models/best_model_pipeline.joblib")
    pipeline = joblib.load(model_path)

    sample_ham = ["Hey, are we still meeting for lunch today?"]
    sample_spam = ["URGENT! You have won £1000 cash. Call 0800123456 now to claim your prize."]

    pred_ham = pipeline.predict(sample_ham)[0]
    pred_spam = pipeline.predict(sample_spam)[0]

    proba_ham = pipeline.predict_proba(sample_ham)[0]
    proba_spam = pipeline.predict_proba(sample_spam)[0]

    # Verify predictions
    assert pred_ham == 0
    assert pred_spam == 1

    # Verify probabilities are valid probability distributions (sum to 1)
    assert np.isclose(np.sum(proba_ham), 1.0)
    assert np.isclose(np.sum(proba_spam), 1.0)
    assert proba_spam[1] > proba_ham[1]


def test_evaluation_report_exists_and_valid():
    metrics_path = Path("models/evaluation_report.json")
    assert metrics_path.is_file()

    with open(metrics_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "best_model" in data
    assert "comparison" in data
    assert len(data["comparison"]) == 2
    for model_stats in data["comparison"]:
        assert 0.0 <= model_stats["precision"] <= 1.0
        assert 0.0 <= model_stats["recall"] <= 1.0
        assert 0.0 <= model_stats["f1_score"] <= 1.0
