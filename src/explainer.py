import numpy as np


def explain_prediction(pipeline, text: str, top_k: int = 5) -> dict:
    """
    Extracts token-level feature contributions for a given text.
    For linear models (Logistic Regression), the contribution of term i
    is simply: weight_i * tfidf_i.
    """
    if not text or not isinstance(text, str):
        return {"spam_signals": [], "ham_signals": []}

    vectorizer = pipeline.named_steps.get("tfidf")
    classifier = pipeline.named_steps.get("classifier")

    if not vectorizer or not classifier:
        return {"spam_signals": [], "ham_signals": []}

    # Extract coefficients and vocabulary
    feature_names = vectorizer.get_feature_names_out()
    coefs = classifier.coef_[0]  # Shape: (num_features,)

    # Transform single text into TF-IDF sparse vector
    tfidf_vector = vectorizer.transform([text])
    non_zero_indices = tfidf_vector.nonzero()[1]

    if len(non_zero_indices) == 0:
        return {"spam_signals": [], "ham_signals": []}

    # Compute contribution = weight * tfidf_value
    contributions = []
    for idx in non_zero_indices:
        token = feature_names[idx]
        weight = coefs[idx]
        tfidf_val = tfidf_vector[0, idx]
        score = weight * tfidf_val
        contributions.append((token, round(float(score), 4)))

    # Sort: positive scores push towards Spam, negative scores push towards Ham
    spam_signals = [
        {"token": token, "weight": score}
        for token, score in sorted(contributions, key=lambda x: x[1], reverse=True)
        if score > 0
    ][:top_k]

    ham_signals = [
        {"token": token, "weight": score}
        for token, score in sorted(contributions, key=lambda x: x[1])
        if score < 0
    ][:top_k]

    return {
        "spam_signals": spam_signals,
        "ham_signals": ham_signals,
    }
