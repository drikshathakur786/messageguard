import json
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.components import inject_custom_styles, render_explanation_section, render_prediction_card
from app.feedback import load_feedback_summary, save_feedback
from src.predict import predict_message

REPORT_PATH = PROJECT_ROOT / "models" / "evaluation_report.json"

SAMPLE_MESSAGES = {
    "Prize Scam": "Congratulations! You have won a free iPhone. Click http://claim-prize-now.com or call 0800123456 to claim your £1000 reward.",
    "Bank Link": "Your account alert: unusual login attempt detected. Verify your details immediately at http://verify-account-login.com",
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
    preview = result["text"][:75] + ("..." if len(result["text"]) > 75 else "")
    entry = {
        "Message": preview,
        "Prediction": result["label"],
        "Spam Prob": f"{result['spam_probability'] * 100:.1f}%",
    }
    if not history or history[0]["Message"] != entry["Message"]:
        history.insert(0, entry)
        st.session_state["history"] = history[:8]


def main() -> None:
    st.set_page_config(
        page_title="MessageGuard | SMS Spam Detector",
        page_icon="🛡️",
        layout="centered",
    )
    inject_custom_styles()

    if "message_input" not in st.session_state:
        st.session_state["message_input"] = ""
    if "latest_result" not in st.session_state:
        st.session_state["latest_result"] = None
    if "feedback_submitted" not in st.session_state:
        st.session_state["feedback_submitted"] = False

    # Sidebar with real model benchmark stats
    with st.sidebar:
        st.header("Model Details")
        meta = load_model_metadata()
        if meta:
            best_name = meta.get("best_model", "Logistic Regression")
            best_stats = next(
                (m for m in meta.get("comparison", []) if m["model_name"] == best_name),
                None,
            )
            st.markdown(f"**Active Model:** {best_name}")
            st.markdown(f"**Vocabulary Size:** {meta.get('vocab_size', 0):,} n-grams")
            if best_stats:
                c1, c2 = st.columns(2)
                c1.metric("Precision", f"{best_stats['precision'] * 100:.1f}%")
                c2.metric("Recall", f"{best_stats['recall'] * 100:.1f}%")
                st.caption(
                    f"Evaluated on 1,032 unseen test messages "
                    f"(FP: {best_stats['false_positives']}, FN: {best_stats['false_negatives']})."
                )
        else:
            st.caption("Evaluation report not found. Run `python -m src.train`.")

        st.divider()
        fb_summary = load_feedback_summary()
        st.markdown("**Community Feedback**")
        st.caption(
            f"Logged responses: {fb_summary['total']} "
            f"(Mistakes flagged: {fb_summary['incorrect']})"
        )
        st.caption(
            "Note: Trained on English SMS data. Phishing messages that mimic conversational tone may score lower."
        )

    # Header
    st.markdown(
        """
        <div class="mg-header">
            <h1 class="mg-title">MessageGuard</h1>
            <p class="mg-subtitle">
                Analyse suspicious SMS or text messages using a TF-IDF and Logistic Regression classifier,
                with transparent token-level signals.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sample chips
    st.caption("Try an example message:")
    sample_cols = st.columns(len(SAMPLE_MESSAGES))
    for col, (label, sample_text) in zip(sample_cols, SAMPLE_MESSAGES.items()):
        with col:
            st.button(
                label,
                use_container_width=True,
                on_click=set_sample_message,
                args=(sample_text,),
            )

    # Main input area
    user_text = st.text_area(
        "Message text",
        key="message_input",
        height=140,
        placeholder="Paste an SMS, promotional text, or suspicious message here...",
        label_visibility="collapsed",
    )

    analyse_clicked = st.button("Analyse Message", type="primary", use_container_width=True)

    if analyse_clicked:
        if not user_text.strip():
            st.warning("Please enter a message to analyse.")
            st.session_state["latest_result"] = None
        else:
            result = predict_message(user_text)
            st.session_state["latest_result"] = result
            st.session_state["feedback_submitted"] = False
            _append_history(result)

    # Prediction & Explainability Output
    result = st.session_state.get("latest_result")
    if result and not result.get("notice"):
        render_prediction_card(result)
        render_explanation_section(result["explanation"])

        st.divider()
        st.subheader("Feedback")
        if st.session_state.get("feedback_submitted"):
            st.success("Thanks for your feedback. It has been recorded for future model review.")
        else:
            st.caption("Help improve future iterations by reporting whether this prediction was accurate.")
            fb_col1, fb_col2 = st.columns([1, 2])
            with fb_col1:
                if st.button("Prediction is accurate", use_container_width=True):
                    save_feedback(
                        message=result["text"],
                        predicted_label=result["label"],
                        spam_probability=result["spam_probability"],
                        is_correct=True,
                    )
                    st.session_state["feedback_submitted"] = True
                    st.rerun()

            with fb_col2:
                with st.expander("Report incorrect prediction"):
                    default_idx = 0 if result["label"] == "Spam" else 1
                    actual_label = st.radio(
                        "What should the correct label be?",
                        options=["Ham", "Spam"],
                        index=default_idx,
                        horizontal=True,
                    )
                    comment = st.text_input(
                        "Optional note",
                        placeholder="e.g., This is a legitimate bank OTP",
                    )
                    if st.button("Submit correction", type="secondary"):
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

    # Recent session history
    history = st.session_state.get("history", [])
    if history:
        st.divider()
        st.subheader("Recent Analyses (This Session)")
        st.dataframe(history, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
