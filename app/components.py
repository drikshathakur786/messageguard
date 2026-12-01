import html
import streamlit as st

TOKEN_LABELS = {
    "_url_": "Web link (_url_)",
    "_currency_": "Currency amount (_currency_)",
    "_number_": "Phone / numeric code (_number_)",
    "_excl_": "Repeated exclamation (_excl_)",
}


def inject_custom_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 860px;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }
        .mg-header {
            margin-bottom: 1.25rem;
        }
        .mg-title {
            font-size: 2rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #0F172A;
            margin: 0;
        }
        .mg-subtitle {
            font-size: 1rem;
            color: #475569;
            margin-top: 0.35rem;
            line-height: 1.5;
        }
        .mg-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.25rem 1.4rem;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }
        .mg-result-spam {
            border-left: 5px solid #DC2626;
            background: #FEF2F2;
        }
        .mg-result-ham {
            border-left: 5px solid #059669;
            background: #ECFDF5;
        }
        .mg-result-borderline {
            border-left: 5px solid #D97706;
            background: #FFFBEB;
        }
        .mg-badge {
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            margin-bottom: 0.5rem;
        }
        .mg-badge-spam {
            background: #FEE2E2;
            color: #991B1B;
        }
        .mg-badge-ham {
            background: #D1FAE5;
            color: #065F46;
        }
        .mg-badge-borderline {
            background: #FEF3C7;
            color: #92400E;
        }
        .mg-result-heading {
            font-size: 1.35rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0.1rem 0 0.35rem 0;
        }
        .mg-muted {
            font-size: 0.88rem;
            color: #475569;
            line-height: 1.45;
        }
        .mg-signal-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.45rem 0.7rem;
            border-radius: 8px;
            margin-bottom: 0.4rem;
            font-size: 0.9rem;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
        }
        .mg-signal-token {
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-weight: 600;
            color: #0F172A;
        }
        .mg-weight-pos {
            color: #B91C1C;
            font-weight: 600;
        }
        .mg-weight-neg {
            color: #047857;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_token_label(token: str) -> str:
    return TOKEN_LABELS.get(token, token)


def render_prediction_card(result: dict) -> None:
    is_spam = result["is_spam"]
    spam_pct = result["spam_probability"] * 100
    ham_pct = result["ham_probability"] * 100
    is_borderline = 0.35 <= result["spam_probability"] <= 0.65

    if is_borderline:
        card_class = "mg-result-borderline"
        badge_class = "mg-badge-borderline"
        badge_text = "Borderline Signal"
        headline = f"Classified as {result['label']} (Low Margin)"
    elif is_spam:
        card_class = "mg-result-spam"
        badge_class = "mg-badge-spam"
        badge_text = "Spam Detected"
        headline = "Likely Spam / Promotional Scam"
    else:
        card_class = "mg-result-ham"
        badge_class = "mg-badge-ham"
        badge_text = "Legitimate"
        headline = "Likely Genuine (Ham)"

    st.markdown(
        f"""
        <div class="mg-card {card_class}">
            <span class="mg-badge {badge_class}">{badge_text}</span>
            <div class="mg-result-heading">{html.escape(headline)}</div>
            <div class="mg-muted">
                Model-estimated probabilities: <strong>Spam {spam_pct:.1f}%</strong> &middot;
                <strong>Ham {ham_pct:.1f}%</strong><br>
                These values come from the trained classifier's sigmoid score and indicate model confidence, not a guarantee of correctness.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(min(max(result["spam_probability"], 0.0), 1.0), text=f"Estimated Spam Score: {spam_pct:.1f}%")


def render_explanation_section(explanation: dict) -> None:
    st.subheader("Model Signals")
    st.caption(
        "Tokens below show how individual words or normalized patterns in your text contributed to the linear decision score (weight x TF-IDF)."
    )

    spam_signals = explanation.get("spam_signals", [])
    ham_signals = explanation.get("ham_signals", [])

    if not spam_signals and not ham_signals:
        st.info("No matching vocabulary tokens from the training set were found in this message.")
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Pushing Toward Spam (+)**")
        if not spam_signals:
            st.caption("No strong spam tokens detected.")
        for item in spam_signals:
            label = html.escape(format_token_label(item["token"]))
            st.markdown(
                f"""
                <div class="mg-signal-row">
                    <span class="mg-signal-token">{label}</span>
                    <span class="mg-weight-pos">+{item['weight']:.3f}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col2:
        st.markdown("**Pushing Toward Legitimate (-)**")
        if not ham_signals:
            st.caption("No strong legitimate tokens detected.")
        for item in ham_signals:
            label = html.escape(format_token_label(item["token"]))
            st.markdown(
                f"""
                <div class="mg-signal-row">
                    <span class="mg-signal-token">{label}</span>
                    <span class="mg-weight-neg">{item['weight']:.3f}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
