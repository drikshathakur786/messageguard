import pytest
from src.predict import predict_message
from src.explainer import explain_prediction
from src.predict import get_pipeline


def test_predict_structure_and_keys():
    result = predict_message("Hey, are we still meeting today?")
    expected_keys = {
        "text", "label", "is_spam", "confidence",
        "spam_probability", "ham_probability", "explanation", "notice"
    }
    assert expected_keys.issubset(result.keys())
    assert result["label"] in {"Ham", "Spam"}
    assert isinstance(result["is_spam"], bool)
    assert 0.0 <= result["confidence"] <= 1.0


def test_predict_empty_message():
    result = predict_message("   ")
    assert result["label"] == "Ham"
    assert result["is_spam"] is False
    assert result["notice"] is not None


def test_predict_probabilities_sum_to_one():
    result = predict_message("Claim your free gift voucher now")
    total_prob = result["spam_probability"] + result["ham_probability"]
    assert pytest.approx(total_prob, 0.01) == 1.0


def test_predict_distinguishes_clear_cases():
    spam_result = predict_message("URGENT! You have won £1000 cash. Call 0800123456 now to claim.")
    ham_result = predict_message("Could you please review the attached document when you have time?")

    assert spam_result["is_spam"] is True
    assert ham_result["is_spam"] is False
    assert spam_result["spam_probability"] > ham_result["spam_probability"]


def test_explainer_produces_signals():
    pipeline = get_pipeline()
    text = "Free prize draw! Win cash today call now"
    explanation = explain_prediction(pipeline, text, top_k=3)

    assert "spam_signals" in explanation
    assert "ham_signals" in explanation
    assert len(explanation["spam_signals"]) > 0

    top_signal = explanation["spam_signals"][0]
    assert "token" in top_signal
    assert "weight" in top_signal
    assert top_signal["weight"] > 0


def test_get_pipeline_raises_on_custom_missing_path(tmp_path):
    with pytest.raises(FileNotFoundError):
        get_pipeline(tmp_path / "missing_model.joblib")
