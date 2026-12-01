from pathlib import Path
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app" / "app.py")


def test_app_loads_without_errors():
    at = AppTest.from_file(APP_PATH, default_timeout=10)
    at.run()
    assert not at.exception
    assert len(at.text_area) == 1
    assert any(btn.label == "Analyse Message" for btn in at.button)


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
