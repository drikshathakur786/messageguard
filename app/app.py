import json
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.components import (
    inject_ios_styles,
    render_brand_header,
    render_result_card,
    render_technical_details,
)
from app.feedback import load_feedback_summary, save_feedback
from src.predict import MODEL_PATH, get_pipeline, predict_message

REPORT_PATH = PROJECT_ROOT / "models" / "evaluation_report.json"
LOGO_PATH = PROJECT_ROOT / "assets" / "logo.svg"

SAMPLE_MESSAGES = {
    "Prize Scam": "Congratulations! You have won a free iPhone. Click http://claim-prize-now.com or call 0800123456 to claim your £1000 reward.",
    "Account Alert": "Your account alert: unusual login attempt detected. Verify your details immediately at http://verify-account-login.com",
    "Normal SMS": "Hey, are we still meeting near the library at 4pm? Let me know if you're running late.",
}


@st.cache_data
def load_model_metadata() -> dict | None:
    if not REPORT_PATH.is_file():
        return None
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def set_sample_message(sample_text: str) -> None:
    st.session_state["message_input"] = sample_text
    st.session_state["latest_result"] = predict_message(sample_text)
    st.session_state["feedback_submitted"] = False
    _append_history(st.session_state["latest_result"])


def _append_history(result: dict) -> None:
    if result.get("notice"):
        return
    history = st.session_state.setdefault("history", [])
    preview = result["text"][:64] + ("..." if len(result["text"]) > 64 else "")
    verdict = "Likely Spam" if result["is_spam"] else "Safe"
    entry = {
        "Message": preview,
        "Result": verdict,
        "Spam Score": f"{result['spam_probability'] * 100:.0f}%",
    }
    if not history or history[0]["Message"] != entry["Message"]:
        history.insert(0, entry)
        st.session_state["history"] = history[:6]


def main() -> None:
    st.set_page_config(
        page_title="MessageGuard",
        page_icon=str(LOGO_PATH) if LOGO_PATH.is_file() else None,
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    inject_ios_styles()

    if "message_input" not in st.session_state:
        st.session_state["message_input"] = ""
    if "latest_result" not in st.session_state:
        st.session_state["latest_result"] = None
    if "feedback_submitted" not in st.session_state:
        st.session_state["feedback_submitted"] = False

    render_brand_header()

    if not MODEL_PATH.is_file():
        with st.spinner("Preparing spam detection model on first startup..."):
            get_pipeline()

    st.caption("Try an example")
    sample_cols = st.columns(len(SAMPLE_MESSAGES))
    for col, (label, sample_text) in zip(sample_cols, SAMPLE_MESSAGES.items()):
        with col:
            st.button(
                label,
                use_container_width=True,
                on_click=set_sample_message,
                args=(sample_text,),
            )

    user_text = st.text_area(
        "Message text",
        key="message_input",
        height=130,
        placeholder="Paste an SMS or suspicious text message here...",
        label_visibility="collapsed",
    )

    analyse_clicked = st.button("Analyse Message", type="primary", use_container_width=True)

    if analyse_clicked:
        if not user_text.strip():
            st.warning("Paste a message above to analyse it.")
            st.session_state["latest_result"] = None
        else:
            result = predict_message(user_text)
            st.session_state["latest_result"] = result
            st.session_state["feedback_submitted"] = False
            _append_history(result)

    result = st.session_state.get("latest_result")
    if result and not result.get("notice"):
        render_result_card(result)

        if st.session_state.get("feedback_submitted"):
            st.success("Thanks — your feedback has been saved.")
        else:
            fb_left, fb_right = st.columns([1, 1.3])
            with fb_left:
                if st.button("Prediction looks right", use_container_width=True):
                    save_feedback(
                        message=result["text"],
                        predicted_label=result["label"],
                        spam_probability=result["spam_probability"],
                        is_correct=True,
                    )
                    st.session_state["feedback_submitted"] = True
                    st.rerun()
            with fb_right:
                with st.expander("Report wrong result"):
                    default_idx = 0 if result["label"] == "Spam" else 1
                    actual_label = st.radio(
                        "Correct category",
                        options=["Ham", "Spam"],
                        format_func=lambda x: "Safe (Legitimate)" if x == "Ham" else "Spam",
                        index=default_idx,
                        horizontal=True,
                    )
                    comment = st.text_input(
                        "Note (optional)",
                        placeholder="e.g. Real delivery update from courier",
                    )
                    if st.button("Submit feedback", type="secondary", use_container_width=True):
                        save_feedback(
                            message=result["text"],
                            predicted_label=result["label"],
                            spam_probability=result["spam_probability"],
                            is_correct=False,
                            user_label=actual_label,
                            comment=comment,
                        )
                        st.session_state["feedback_submitted"] = True
                        st.rerun()

        render_technical_details(result, load_model_metadata(), load_feedback_summary())

    history = st.session_state.get("history", [])
    if history:
        with st.expander(f"Recent checks ({len(history)})"):
            st.dataframe(history, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
