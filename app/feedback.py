import csv
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_FEEDBACK_PATH = Path(__file__).resolve().parent.parent / "data" / "feedback.csv"
FIELDNAMES = [
    "timestamp",
    "message",
    "predicted_label",
    "spam_probability",
    "is_correct",
    "user_label",
    "comment",
]


def save_feedback(
    message: str,
    predicted_label: str,
    spam_probability: float,
    is_correct: bool,
    user_label: str | None = None,
    comment: str = "",
    filepath: str | Path = DEFAULT_FEEDBACK_PATH,
) -> Path:
    """Append a user feedback entry to CSV for future model review."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Cannot log feedback for an empty message.")

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = path.is_file() and path.stat().st_size > 0

    resolved_label = user_label if user_label in {"Ham", "Spam"} else predicted_label
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "message": message.strip(),
        "predicted_label": predicted_label,
        "spam_probability": round(float(spam_probability), 4),
        "is_correct": bool(is_correct),
        "user_label": resolved_label,
        "comment": (comment or "").strip(),
    }

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(entry)

    return path


def load_feedback_summary(filepath: str | Path = DEFAULT_FEEDBACK_PATH) -> dict:
    """Return total logged feedback count and number of reported mistakes."""
    path = Path(filepath)
    if not path.is_file():
        return {"total": 0, "incorrect": 0}

    total = 0
    incorrect = 0
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            if str(row.get("is_correct", "")).lower() == "false":
                incorrect += 1

    return {"total": total, "incorrect": incorrect}
