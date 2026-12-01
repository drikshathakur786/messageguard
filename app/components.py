import html
import re
import streamlit as st

LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="44" height="44" fill="none">
  <defs>
    <linearGradient id="mgGrad" x1="8" y1="4" x2="56" y2="60" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0A84FF"/>
      <stop offset="100%" stop-color="#1D4ED8"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="60" height="60" rx="16" fill="url(#mgGrad)"/>
  <path d="M32 14L18 20V31C18 40.2 23.95 48.55 32 51C40.05 48.55 46 40.2 46 31V20L32 14Z" stroke="white" stroke-width="2.75" stroke-linejoin="round" fill="rgba(255,255,255,0.12)"/>
  <path d="M26.5 32.5L30.2 36.2L38 28.4" stroke="white" stroke-width="2.75" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

STATUS_ICONS = {
    "spam": """
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
      <circle cx="12" cy="12" r="10" fill="#FF3B30"/>
      <path d="M12 7.5V13" stroke="white" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="12" cy="16.5" r="1.2" fill="white"/>
    </svg>
    """,
    "ham": """
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
      <circle cx="12" cy="12" r="10" fill="#34C759"/>
      <path d="M7.8 12.3L10.6 15.1L16.4 9.3" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """,
    "borderline": """
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
      <circle cx="12" cy="12" r="10" fill="#FF9500"/>
      <path d="M12 8V12.5" stroke="white" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="12" cy="16.2" r="1.2" fill="white"/>
    </svg>
    """,
}

TOKEN_PLAIN_DESCRIPTIONS = {
    "_url_": "Includes a web link, a common pattern in unsolicited texts",
    "_currency_": "Mentions money, currency, or a reward amount",
    "_number_": "Includes a phone number or numeric shortcode",
    "_excl_": "Uses repeated exclamation marks to create urgency",
}


def _render_html(markup: str) -> None:
    """Strip indentation and blank lines so CommonMark never parses HTML as a code block."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_ios_styles() -> None:
    _render_html(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] {
            background: transparent;
            height: 2rem;
        }

        .stApp {
            background-color: #F2F2F7;
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", sans-serif;
        }

        .block-container {
            max-width: 680px;
            padding-top: 1.5rem;
            padding-bottom: 3.5rem;
        }

        .ios-brand-bar {
            display: flex;
            align-items: center;
            gap: 14px;
            margin-bottom: 1.4rem;
        }
        .ios-brand-text h1 {
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            color: #1C1C1E;
            margin: 0;
            line-height: 1.15;
        }
        .ios-brand-text p {
            font-size: 0.94rem;
            color: #636366;
            margin: 3px 0 0 0;
            line-height: 1.35;
        }

        .ios-card {
            background: #FFFFFF;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            border: 1px solid rgba(0, 0, 0, 0.05);
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.035);
            margin-bottom: 1rem;
        }

        div[data-testid="stHorizontalBlock"] .stButton button {
            border-radius: 999px;
            border: 1px solid rgba(0, 0, 0, 0.08);
            background-color: #FFFFFF;
            color: #1C1C1E;
            font-size: 0.85rem;
            font-weight: 500;
            padding: 0.42rem 0.75rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
            transition: all 0.15s ease;
        }
        div[data-testid="stHorizontalBlock"] .stButton button:hover {
            border-color: #007AFF;
            color: #007AFF;
            background-color: #F5F9FF;
        }

        .stButton button[kind="primary"] {
            border-radius: 14px;
            background: #007AFF;
            border: none;
            color: #FFFFFF;
            font-size: 0.98rem;
            font-weight: 600;
            padding: 0.65rem 1.2rem;
            box-shadow: 0 4px 12px rgba(0, 122, 255, 0.22);
        }
        .stButton button[kind="primary"]:hover {
            background: #0066D6;
        }

        textarea[aria-label="Message text"] {
            border-radius: 16px !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
            background-color: #FFFFFF !important;
            padding: 0.9rem 1rem !important;
            font-size: 0.98rem !important;
            line-height: 1.5 !important;
            color: #1C1C1E !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.025) !important;
        }
        textarea[aria-label="Message text"]:focus {
            border-color: #007AFF !important;
            box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.15) !important;
        }

        .ios-verdict-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
        }
        .ios-verdict-left {
            display: flex;
            align-items: flex-start;
            gap: 12px;
        }
        .ios-verdict-title {
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #1C1C1E;
            margin: 0;
            line-height: 1.2;
        }
        .ios-verdict-sub {
            font-size: 0.88rem;
            color: #636366;
            margin-top: 4px;
            line-height: 1.4;
        }

        .ios-meter-wrap {
            margin-top: 1rem;
            background: #F2F2F7;
            border-radius: 12px;
            padding: 0.75rem 0.9rem;
        }
        .ios-meter-top {
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            font-weight: 600;
            color: #3A3A3C;
            margin-bottom: 6px;
        }
        .ios-meter-track {
            height: 7px;
            background: #E5E5EA;
            border-radius: 999px;
            overflow: hidden;
        }
        .ios-meter-fill {
            height: 100%;
            border-radius: 999px;
        }
        .ios-meter-note {
            font-size: 0.76rem;
            color: #8E8E93;
            margin-top: 6px;
        }

        .ios-bubble-section {
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #F2F2F7;
        }
        .ios-section-label {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #8E8E93;
            margin-bottom: 0.55rem;
        }
        .ios-sms-bubble {
            background: #E9E9EB;
            color: #1C1C1E;
            padding: 0.85rem 1.05rem;
            border-radius: 18px 18px 18px 4px;
            font-size: 0.94rem;
            line-height: 1.5;
            word-break: break-word;
        }
        .hl-spam {
            background: rgba(255, 59, 48, 0.16);
            color: #B91C1C;
            padding: 1px 5px;
            border-radius: 6px;
            font-weight: 600;
        }
        .hl-ham {
            background: rgba(52, 199, 89, 0.18);
            color: #15803D;
            padding: 1px 5px;
            border-radius: 6px;
            font-weight: 600;
        }

        .ios-reason-list {
            margin-top: 0.85rem;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }
        .ios-reason-item {
            display: flex;
            align-items: center;
            gap: 9px;
            font-size: 0.88rem;
            color: #3A3A3C;
            background: #F9F9FB;
            padding: 0.52rem 0.8rem;
            border-radius: 11px;
        }
        .ios-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            flex-shrink: 0;
        }

        .ios-tech-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.4rem 0.65rem;
            background: #F9F9FB;
            border-radius: 9px;
            margin-bottom: 0.35rem;
            font-size: 0.84rem;
        }
        .ios-mono {
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-weight: 600;
            color: #1C1C1E;
        }
        </style>
        """
    )


def render_brand_header() -> None:
    _render_html(
        f"""
        <div class="ios-brand-bar">
            {LOGO_SVG}
            <div class="ios-brand-text">
                <h1>MessageGuard</h1>
                <p>Check whether a text looks like spam before you click or reply.</p>
            </div>
        </div>
        """
    )


def _highlight_message_html(text: str, spam_signals: list[dict], ham_signals: list[dict]) -> str:
    """Safely highlights top unigram tokens inside the escaped SMS preview."""
    spam_words = {
        s["token"] for s in spam_signals if " " not in s["token"] and not s["token"].startswith("_")
    }
    ham_words = {
        s["token"] for s in ham_signals if " " not in s["token"] and not s["token"].startswith("_")
    }

    parts = re.split(r"(\b[A-Za-z0-9']+\b)", text)
    rendered = []
    for part in parts:
        lower = part.lower()
        escaped = html.escape(part)
        if lower in spam_words:
            rendered.append(f'<span class="hl-spam">{escaped}</span>')
        elif lower in ham_words:
            rendered.append(f'<span class="hl-ham">{escaped}</span>')
        else:
            rendered.append(escaped)
    return "".join(rendered)


def _build_plain_reasons(result: dict) -> list[tuple[str, str]]:
    """Translates model signals into plain-English observations with dot color."""
    spam_signals = result["explanation"].get("spam_signals", [])
    ham_signals = result["explanation"].get("ham_signals", [])
    is_spam = result["is_spam"]
    reasons: list[tuple[str, str]] = []

    seen_placeholders = set()
    for item in spam_signals:
        tok = item["token"]
        for placeholder, desc in TOKEN_PLAIN_DESCRIPTIONS.items():
            if placeholder in tok and placeholder not in seen_placeholders:
                reasons.append((desc, "#FF3B30"))
                seen_placeholders.add(placeholder)

    # Only surface individual spam words when they have meaningful weight (> 0.35)
    flagged_words = [
        f'"{s["token"]}"'
        for s in spam_signals
        if not s["token"].startswith("_") and "_" not in s["token"] and s["weight"] >= 0.35
    ][:3]
    if flagged_words:
        reasons.append((f"Spam-linked phrasing detected: {', '.join(flagged_words)}", "#FF3B30"))

    safe_words = [
        f'"{s["token"]}"'
        for s in ham_signals
        if not s["token"].startswith("_") and "_" not in s["token"]
    ][:3]
    if safe_words and (not is_spam or not reasons):
        reasons.append((f"Conversational wording detected: {', '.join(safe_words)}", "#34C759"))

    if not is_spam and not seen_placeholders:
        reasons.append(("No suspicious links, currency offers, or callback numbers detected.", "#34C759"))

    if not reasons:
        reasons.append(("No strong vocabulary matches found in the training data.", "#8E8E93"))

    return reasons[:3]


def render_result_card(result: dict) -> None:
    spam_prob = result["spam_probability"]
    ham_prob = result["ham_probability"]
    spam_pct = spam_prob * 100
    ham_pct = ham_prob * 100
    is_spam = result["is_spam"]
    is_borderline = 0.35 <= spam_prob <= 0.65

    if is_borderline:
        icon_svg = STATUS_ICONS["borderline"]
        verdict = "Uncertain — Review Carefully"
        sub = "This text mixes everyday language with suspicious elements."
        bar_color = "#FF9500"
        meter_label = f"Estimated Spam Likelihood: {spam_pct:.1f}%"
        section_label = "What the model noticed"
    elif is_spam:
        icon_svg = STATUS_ICONS["spam"]
        verdict = "Likely Spam"
        sub = "This message shares strong patterns with promotional or scam texts."
        bar_color = "#FF3B30"
        meter_label = f"Estimated Spam Likelihood: {spam_pct:.1f}%"
        section_label = "Why it was flagged"
    else:
        icon_svg = STATUS_ICONS["ham"]
        verdict = "Looks Safe"
        sub = "This reads like an ordinary personal or legitimate message."
        bar_color = "#34C759"
        meter_label = f"Estimated Safe Likelihood: {ham_pct:.1f}%"
        section_label = "Why it looks safe"

    bar_width = spam_pct if (is_spam or is_borderline) else ham_pct
    bar_width = max(4.0, min(100.0, bar_width))

    highlighted_sms = _highlight_message_html(
        result["text"],
        result["explanation"].get("spam_signals", []) if is_spam or is_borderline else [],
        result["explanation"].get("ham_signals", []),
    )
    reasons = _build_plain_reasons(result)
    reasons_html = "".join(
        f'<div class="ios-reason-item"><span class="ios-dot" style="background:{color};"></span><span>{html.escape(desc)}</span></div>'
        for desc, color in reasons
    )

    _render_html(
        f"""
        <div class="ios-card">
            <div class="ios-verdict-row">
                <div class="ios-verdict-left">
                    <div style="margin-top:2px;">{icon_svg}</div>
                    <div>
                        <div class="ios-verdict-title">{html.escape(verdict)}</div>
                        <div class="ios-verdict-sub">{html.escape(sub)}</div>
                    </div>
                </div>
            </div>

            <div class="ios-meter-wrap">
                <div class="ios-meter-top">
                    <span>{html.escape(meter_label)}</span>
                    <span>Spam {spam_pct:.1f}% / Safe {ham_pct:.1f}%</span>
                </div>
                <div class="ios-meter-track">
                    <div class="ios-meter-fill" style="width:{bar_width:.1f}%; background:{bar_color};"></div>
                </div>
                <div class="ios-meter-note">
                    Model-estimated probability based on training patterns — not a guarantee of safety.
                </div>
            </div>

            <div class="ios-bubble-section">
                <div class="ios-section-label">{html.escape(section_label)}</div>
                <div class="ios-sms-bubble">{highlighted_sms}</div>
                <div class="ios-reason-list">
                    {reasons_html}
                </div>
            </div>
        </div>
        """
    )


def render_technical_details(result: dict, model_meta: dict | None, feedback_summary: dict) -> None:
    """Optional collapsed technical drawer for engineers and recruiters."""
    with st.expander("Technical details & model metrics"):
        spam_signals = result["explanation"].get("spam_signals", [])
        ham_signals = result["explanation"].get("ham_signals", [])

        c1, c2 = st.columns(2)
        with c1:
            st.caption("Top Spam Signals (weight x TF-IDF)")
            if not spam_signals:
                st.caption("None")
            for item in spam_signals:
                tok = html.escape(item["token"])
                _render_html(
                    f'<div class="ios-tech-row"><span class="ios-mono">{tok}</span>'
                    f'<span style="color:#B91C1C;font-weight:600;">+{item["weight"]:.3f}</span></div>'
                )

        with c2:
            st.caption("Top Legitimate Signals (weight x TF-IDF)")
            if not ham_signals:
                st.caption("None")
            for item in ham_signals:
                tok = html.escape(item["token"])
                _render_html(
                    f'<div class="ios-tech-row"><span class="ios-mono">{tok}</span>'
                    f'<span style="color:#15803D;font-weight:600;">{item["weight"]:.3f}</span></div>'
                )

        if model_meta:
            best_name = model_meta.get("best_model", "Logistic Regression")
            best_stats = next(
                (m for m in model_meta.get("comparison", []) if m["model_name"] == best_name),
                None,
            )
            if best_stats:
                st.caption(
                    f"Model: {best_name} | Vocab: {model_meta.get('vocab_size', 0):,} n-grams | "
                    f"Test Precision: {best_stats['precision'] * 100:.1f}% | "
                    f"Test Recall: {best_stats['recall'] * 100:.1f}% | "
                    f"User feedback logged: {feedback_summary['total']}"
                )
