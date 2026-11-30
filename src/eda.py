import os
import re
import sys
from collections import Counter
from pathlib import Path

# Ensure project root is in sys.path when script is executed directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_loader import load_dataset


def extract_text_features(df):
    """Computes basic text length and character statistics for EDA."""
    df = df.copy()
    df["char_length"] = df["text"].str.len()
    df["word_count"] = df["text"].str.split().str.len()
    df["num_digits"] = df["text"].apply(lambda t: len(re.findall(r"\d", t)))
    df["has_currency"] = df["text"].apply(
        lambda t: bool(re.search(r"[\$£€]|(?:rs|inr|usd)", t, re.IGNORECASE))
    )
    df["has_url"] = df["text"].apply(
        lambda t: bool(re.search(r"https?://\S+|www\.\S+|\b\w+\.(?:com|org|net|uk|biz|tv)\b", t, re.IGNORECASE))
    )
    return df


def get_top_tokens(texts, n=10):
    """Finds the most frequent words in a collection of texts."""
    tokens = []
    stop_words = {
        "i", "me", "my", "you", "your", "he", "she", "it", "we", "they",
        "to", "the", "a", "an", "in", "on", "at", "for", "of", "and", "is",
        "are", "was", "have", "has", "do", "that", "this", "be", "with",
        "so", "not", "but", "if", "or", "as", "by", "from", "u", "ur", "2", "4"
    }
    for text in texts:
        words = re.findall(r"\b[a-zA-Z]{2,}\b", text.lower())
        for w in words:
            if w not in stop_words:
                tokens.append(w)
    return Counter(tokens).most_common(n)


def run_eda():
    df = load_dataset()
    df_feat = extract_text_features(df)

    print("=" * 60)
    print("           MESSAGEGUARD: EXPLORATORY DATA ANALYSIS           ")
    print("=" * 60)

    # 1. Class Distribution
    total = len(df)
    counts = df["label"].value_counts()
    print("\n1. CLASS DISTRIBUTION:")
    for label, count in counts.items():
        pct = (count / total) * 100
        print(f"   - {label.upper():<5}: {count:,} messages ({pct:.1f}%)")

    # 2. Text Length Statistics
    print("\n2. MESSAGE LENGTH COMPARISON (Median values):")
    grouped = df_feat.groupby("label")
    for label, group in grouped:
        med_char = group["char_length"].median()
        med_words = group["word_count"].median()
        med_digits = group["num_digits"].median()
        print(f"   - {label.upper():<5}: Median chars = {med_char:.0f}, Median words = {med_words:.0f}, Median digits = {med_digits:.0f}")

    # 3. Structural Signals (Currency & URLs)
    print("\n3. SUSPICIOUS SIGNALS DENSITY:")
    for label, group in grouped:
        url_pct = (group["has_url"].sum() / len(group)) * 100
        curr_pct = (group["has_currency"].sum() / len(group)) * 100
        print(f"   - {label.upper():<5}: Messages with URLs = {url_pct:.1f}% | with Currency symbols = {curr_pct:.1f}%")

    # 4. Top Distinctive Keywords
    print("\n4. TOP DISTINCTIVE TOKENS:")
    ham_texts = df[df["label"] == "ham"]["text"]
    spam_texts = df[df["label"] == "spam"]["text"]

    print("   - Top Ham terms :", [w for w, _ in get_top_tokens(ham_texts, 10)])
    print("   - Top Spam terms:", [w for w, _ in get_top_tokens(spam_texts, 10)])

    # 5. Duplicates Analysis
    duplicates = df.duplicated(subset=["text"]).sum()
    print(f"\n5. DUPLICATES: {duplicates} identical messages found across the dataset.")
    print("=" * 60)


if __name__ == "__main__":
    run_eda()
