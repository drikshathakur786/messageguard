import re
import string


def clean_text(text: str) -> str:
    """
    Normalizes SMS text for spam classification.
    Preserves structural signals (URLs, currency, phone numbers) using tokens.
    """
    if not isinstance(text, str):
        return ""

    # Normalize URLs
    text = re.sub(
        r"https?://\S+|www\.\S+|\b\S+\.(?:com|org|net|co|uk|biz|tv)\b",
        " _url_ ",
        text,
        flags=re.IGNORECASE,
    )

    # Normalize currency symbols and amounts (e.g. £500, $1000, 500 dollars)
    text = re.sub(r"[\$£€¥]\s*\d+(?:[.,]\d+)?", " _currency_ ", text)
    text = re.sub(r"[\$£€¥]", " _currency_ ", text)
    text = re.sub(r"\b\d+\s*(?:dollars?|pounds?|euros?|cash|prize)\b", " _currency_ ", text, flags=re.IGNORECASE)

    # Normalize phone numbers and numeric codes (5 or more digits)
    text = re.sub(r"\b\d{5,}\b", " _number_ ", text)
    text = re.sub(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", " _number_ ", text)
    text = re.sub(r"\b\d+\b", " _number_ ", text)

    # Normalize repeated exclamation marks to a single token (urgency marker)
    text = re.sub(r"!{2,}", " _excl_ ", text)

    # Lowercase
    text = text.lower()

    # Remove non-alphanumeric punctuation except our placeholder tokens
    allowed_chars = string.ascii_lowercase + string.digits + " _"
    text = "".join(ch for ch in text if ch in allowed_chars)

    # Collapse multiple whitespaces
    text = re.sub(r"\s+", " ", text).strip()
    return text
