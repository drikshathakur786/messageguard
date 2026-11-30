from src.preprocessor import clean_text


def test_clean_text_preserves_url_token():
    raw = "Click here to claim: http://scam-site.com/win"
    cleaned = clean_text(raw)
    assert "_url_" in cleaned


def test_clean_text_preserves_currency_token():
    raw = "You won £500 in cash! Call now."
    cleaned = clean_text(raw)
    assert "_currency_" in cleaned


def test_clean_text_preserves_number_token():
    raw = "Call 08000930705 now to claim prize."
    cleaned = clean_text(raw)
    assert "_number_" in cleaned


def test_clean_text_handles_exclamation_urgency():
    raw = "URGENT!!! Your account is suspended"
    cleaned = clean_text(raw)
    assert "_excl_" in cleaned
    assert "urgent" in cleaned


def test_clean_text_handles_empty_and_none():
    assert clean_text("") == ""
    assert clean_text(None) == ""


def test_clean_text_lowercases():
    raw = "FREE ENTRY FOR ALL"
    assert clean_text(raw) == "free entry for all"
