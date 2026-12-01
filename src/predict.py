import sys
from pathlib import Path
from typing import Optional

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
from src.explainer import explain_prediction

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "best_model_pipeline.joblib"
_CACHED_PIPELINE = None


def get_pipeline(model_path: Path = MODEL_PATH):
    """Loads and caches the trained model pipeline, training on demand if missing."""
    global _CACHED_PIPELINE
    if model_path != MODEL_PATH:
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Model artifact not found at {model_path}. Run 'python -m src.train' first."
            )
        return joblib.load(model_path)

    if _CACHED_PIPELINE is None:
        if not model_path.is_file():
            from src.train import train_and_evaluate

            train_and_evaluate()
        _CACHED_PIPELINE = joblib.load(model_path)
    return _CACHED_PIPELINE


def predict_message(text: str, threshold: float = 0.50) -> dict:
    """
    Classifies an input message as Ham or Spam.
    Returns predicted label, model-estimated probabilities, and explanation signals.
    """
    if not isinstance(text, str) or not text.strip():
        return {
            "text": text,
            "label": "Ham",
            "is_spam": False,
            "confidence": 0.50,
            "spam_probability": 0.0,
            "ham_probability": 1.0,
            "explanation": {"spam_signals": [], "ham_signals": []},
            "notice": "Empty or whitespace-only message provided.",
        }

    pipeline = get_pipeline()
    clean_input = text.strip()

    # Model inference
    probabilities = pipeline.predict_proba([clean_input])[0]
    ham_prob = round(float(probabilities[0]), 4)
    spam_prob = round(float(probabilities[1]), 4)

    is_spam = spam_prob >= threshold
    predicted_label = "Spam" if is_spam else "Ham"
    confidence = spam_prob if is_spam else ham_prob

    # Feature explainability signals
    explanation = explain_prediction(pipeline, clean_input, top_k=5)

    return {
        "text": clean_input,
        "label": predicted_label,
        "is_spam": is_spam,
        "confidence": confidence,
        "spam_probability": spam_prob,
        "ham_probability": ham_prob,
        "explanation": explanation,
        "notice": None,
    }


if __name__ == "__main__":
    test_messages = [
        "Hey Mom, I'm heading home now. Do you need anything from the grocery store?",
        "URGENT! You have won £1,000 cash prize. Call 08001234567 now to claim. T&Cs apply.",
        "Your bank statement is ready to view online at http://secure-banking-alert.com/login",
        "Free entry in 2 a weekly competition to win FA Cup final tkts! Text FA to 87121",
        "Can we reschedule our sync meeting to 3pm tomorrow?",
    ]

    print("=" * 70)
    print("           MESSAGEGUARD: INFERENCE & EXPLAINABILITY DEMO          ")
    print("=" * 70)

    for msg in test_messages:
        result = predict_message(msg)
        print(f"\nMessage: \"{result['text']}\"")
        print(f"Prediction : {result['label']} (Model-estimated confidence: {result['confidence'] * 100:.1f}%)")
        print(f"Probabilities: Ham = {result['ham_probability'] * 100:.1f}%, Spam = {result['spam_probability'] * 100:.1f}%")

        spam_sig = [f"{s['token']} (+{s['weight']})" for s in result["explanation"]["spam_signals"]]
        ham_sig = [f"{s['token']} ({s['weight']})" for s in result["explanation"]["ham_signals"]]

        if spam_sig:
            print(f"  Top Spam signals: {', '.join(spam_sig)}")
        if ham_sig:
            print(f"  Top Ham signals : {', '.join(ham_sig)}")
    print("=" * 70)
