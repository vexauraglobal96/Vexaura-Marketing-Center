import utils.env_bridge
import os
import sys

import pandas as pd
import streamlit as st

from ai.gemini_engine import BACKUP_MODELS, generate_text
from utils.data_loader import DATA_DIR

STYLES = ["Brief", "Standard", "Detailed"]

DATA_FILES = [
    "overview_metrics.json",
    "content_calendar.json",
    "social_analytics.json",
    "website_analytics.json",
    "seo_data.json",
    "campaigns.json",
    "ads_data.json",
    "leads.json",
    "competitors.json",
    "tasks.json",
    "brand.json",
]

# Everything the demo keeps in memory while you click around
RESET_KEYS = {
    "content_items",
    "campaigns",
    "leads",
    "tasks",
    "assets",
    "upload_round",
    "chat",
    "report_result",
}


def reset_demo_data():
    for key in list(st.session_state.keys()):
        if key in RESET_KEYS or key.startswith("ai_") or key.startswith("plan_pick_"):
            del st.session_state[key]


def stat_card(label, value, note=""):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value" style="font-size:1.3rem;">{value}</div>'
        f'<div class="kpi-label">{note}</div></div>',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="hero-title">Settings</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Control the AI, reset the demo and check that everything is healthy.</p>',
    unsafe_allow_html=True,
)

# ---------- AI CONNECTION ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🤖 AI Connection</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Your API key is read from the .env file and is never shown here.</div>',
        unsafe_allow_html=True,
    )

    has_key = bool(os.getenv("GEMINI_API_KEY"))
    main_model = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")

    c1, c2, c3 = st.columns(3)
    with c1:
        stat_card("API key", "✅ Found" if has_key else "❌ Missing", "Stored in the .env file")
    with c2:
        stat_card("Main model", main_model, "Used first for every AI request")
    with c3:
        stat_card("Backup models", str(len(BACKUP_MODELS)), ", ".join(BACKUP_MODELS))

    st.write("")
    if st.button("Test AI connection", key="settings_test_ai"):
        with st.spinner("Contacting Gemini..."):
            text, error = generate_text("Reply with the single word OK.")
        if error:
            st.error("The AI test failed.")
            st.caption(error)
        else:
            st.success(f"The AI is working. It replied: {text.strip()[:60]}")

st.write("")

# ---------- AI RESPONSE STYLE ----------
with st.container(border=True):
    st.markdown('<div class="card-title">✍️ AI Response Style</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Choose how long the AI answers are across the whole dashboard.</div>',
        unsafe_allow_html=True,
    )
    current = st.session_state.get("response_style", "Standard")
    style = st.selectbox(
        "Response style",
        STYLES,
        index=STYLES.index(current),
        key="settings_style_select",
    )
    st.session_state["response_style"] = style
    st.caption(
        {
            "Brief": "Short and direct answers (about 150 words).",
            "Standard": "Balanced answers, as designed on each page.",
            "Detailed": "Longer answers with more explanation (up to about 450 words).",
        }[style]
    )

st.write("")

# ---------- RESET DEMO DATA ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🔄 Reset Demo Data</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Clears everything you added or changed during this session '
        "(tasks, leads, campaigns, content, uploaded assets, chat and AI results). "
        "Use it before every client presentation.</div>",
        unsafe_allow_html=True,
    )
    confirmed = st.checkbox(
        "I understand that all changes made in this demo will be cleared.",
        key="settings_confirm_reset",
    )
    if st.button("Reset demo data", key="settings_reset_btn", disabled=not confirmed):
        reset_demo_data()
        st.toast("Demo data was reset to the original sample data.")
        st.rerun()

st.write("")

# ---------- SYSTEM INFO ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🩺 System Info</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">If a page ever shows an error, check this list first.</div>',
        unsafe_allow_html=True,
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        stat_card("Streamlit", st.__version__, "Dashboard framework")
    with s2:
        stat_card("Python", sys.version.split()[0], "Language version")
    with s3:
        stat_card("Mode", "DEMO", "All data is simulated")

    st.write("")
    rows = [
        {
            "Data file": name,
            "Status": "✅ Found" if (DATA_DIR / name).exists() else "❌ Missing",
        }
        for name in DATA_FILES
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")