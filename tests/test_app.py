from pathlib import Path
from streamlit.testing.v1 import AppTest
from app.components import _build_plain_reasons, _highlight_message_html
from src.predict import predict_message

APP_PATH = str(Path(__file__).resolve().parent.parent / "app" / "app.py")


def test_app_loads_without_errors():
    at = AppTest.from_file(APP_PATH, default_timeout=10)
    at.run()
    assert not at.exception
    assert len(at.text_area) == 1
    assert any(btn.label == "Analyse Message" for btn in at.button)
    for md in at.markdown:
        for line in md.value.splitlines():
            assert not line.startswith("    "), f"Indented HTML line would render as code block: {line}"


def test_app_analyse_spam_message():
    at = AppTest.from_file(APP_PATH, default_timeout=10)
    at.run()

    at.text_area[0].set_value(
        "URGENT! You have won £1000 cash. Call 08001234567 now to claim."
    ).run()
    analyse_btn = next(b for b in at.button if b.label == "Analyse Message")
    analyse_btn.click().run()

    assert not at.exception
    result = at.session_state["latest_result"]
    assert result is not None
    assert result["is_spam"] is True
    assert len(result["explanation"]["spam_signals"]) > 0
    assert len(at.session_state["history"]) == 1


def test_app_sample_button_populates_and_predicts():
    at = AppTest.from_file(APP_PATH, default_timeout=10)
    at.run()

    normal_btn = next(b for b in at.button if b.label == "Normal SMS")
    normal_btn.click().run()

    assert not at.exception
    result = at.session_state["latest_result"]
    assert result is not None
    assert result["is_spam"] is False
    assert at.text_area[0].value != ""


def test_highlight_escapes_html_and_builds_plain_reasons():
    raw = "<script>alert(1)</script> Win cash now http://example.com"
    res = predict_message(raw)
    highlighted = _highlight_message_html(
        raw,
        res["explanation"]["spam_signals"],
        res["explanation"]["ham_signals"],
    )
    assert "<script>" not in highlighted
    assert "&lt;script&gt;" in highlighted

    reasons = _build_plain_reasons(res)
    assert len(reasons) >= 1
