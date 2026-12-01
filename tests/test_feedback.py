import csv
import pytest
from app.feedback import load_feedback_summary, save_feedback


def test_save_feedback_creates_csv_and_appends(tmp_path):
    feedback_file = tmp_path / "feedback.csv"

    save_feedback(
        message="Win a free trip now!",
        predicted_label="Spam",
        spam_probability=0.91,
        is_correct=True,
        filepath=feedback_file,
    )
    save_feedback(
        message="Your OTP is 482910",
        predicted_label="Spam",
        spam_probability=0.62,
        is_correct=False,
        user_label="Ham",
        comment="Transactional bank OTP flagged wrongly",
        filepath=feedback_file,
    )

    with open(feedback_file, "r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 2
    assert rows[0]["is_correct"] == "True"
    assert rows[1]["user_label"] == "Ham"
    assert rows[1]["comment"] == "Transactional bank OTP flagged wrongly"


def test_save_feedback_rejects_empty_message(tmp_path):
    feedback_file = tmp_path / "feedback.csv"
    with pytest.raises(ValueError):
        save_feedback(
            message="   ",
            predicted_label="Ham",
            spam_probability=0.1,
            is_correct=True,
            filepath=feedback_file,
        )


def test_load_feedback_summary(tmp_path):
    feedback_file = tmp_path / "feedback.csv"
    assert load_feedback_summary(feedback_file) == {"total": 0, "incorrect": 0}

    save_feedback("Test ham", "Ham", 0.05, True, filepath=feedback_file)
    save_feedback("Test false positive", "Spam", 0.55, False, user_label="Ham", filepath=feedback_file)

    summary = load_feedback_summary(feedback_file)
    assert summary == {"total": 2, "incorrect": 1}
