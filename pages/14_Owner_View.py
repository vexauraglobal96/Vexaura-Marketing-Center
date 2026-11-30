import pandas as pd
import streamlit as st

from ai.owner_advisor import fallback_owner_summary, generate_owner_summary
from utils.data_loader import load_json
from utils.owner_metrics import (
    attention_items,
    health_label,
    health_scores,
    owner_kpis,
)

overall, parts = health_scores()
items = attention_items()
kpis = owner_kpis(items)
label, color = health_label(overall)


def stat_card(title, value, note=""):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{title}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{note}</div></div>',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="hero-title">Business Owner View</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Your whole marketing operation in plain English. '
    "No marketing knowledge needed. All data shown here is simulated.</p>",
    unsafe_allow_html=True,
)

# ---------- HEALTH SCORE ----------
left, right = st.columns([1, 2])

with left:
    st.markdown(
        '<div class="kpi-card" style="text-align:center;padding:30px 20px;">'
        '<div class="kpi-label">Overall Marketing Health</div>'
        f'<div style="font-size:4rem;font-weight:800;line-height:1.1;color:{color};">{overall}</div>'
        f'<div style="font-weight:700;color:{color};">{label}</div>'
        '<div class="kpi-label" style="margin-top:6px;">out of 100</div>'
        "</div>",
        unsafe_allow_html=True,
    )

with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">What makes up the score</div>', unsafe_allow_html=True)
        for part in parts:
            st.markdown(f'**{part["name"]}** · {part["score"]}/100')
            st.progress(part["score"] / 100)
            st.caption(part["why"])

with st.expander("How is this score calculated?"):
    st.markdown(
        "This is a simple demo scoring model. The overall score is the average of six scores, "
        "each from 0 to 100:\n"
        "- **Website growth:** 50 plus 2.5 points for every 1% of visitor growth.\n"
        "- **Social media:** 70 plus 4 points for every 1% of average engagement change.\n"
        "- **SEO:** the SEO health score.\n"
        "- **Advertising:** return on ad spend divided by 4, so a 4x return scores 100.\n"
        "- **Lead conversion:** 3 points for every 1% of leads that became customers.\n"
        "- **Team productivity:** 100 minus 2 points for every 1% of tasks that are overdue.\n\n"
        "It is a demonstration, not a real analytics result."
    )

st.write("")

# ---------- KPI CARDS ----------
for row_start in (0, 4):
    cols = st.columns(4)
    for col, (title, value, note) in zip(cols, kpis[row_start:row_start + 4]):
        with col:
            stat_card(title, value, note)
    st.write("")

# ---------- WHAT NEEDS MY ATTENTION ----------
st.markdown("### 🚨 WHAT NEEDS MY ATTENTION?")

if not items:
    st.success("Nothing needs your attention right now. Great work!")

LEVELS = {"critical": st.error, "warning": st.warning, "info": st.info}
for item in items:
    LEVELS[item["level"]](f'**{item["title"]}**  \n{item["detail"]}')

st.write("")

# ---------- CAMPAIGN RESULTS ----------
st.markdown("### 🎯 Campaign Results")

campaigns = st.session_state.get("campaigns") or load_json("campaigns.json")
rows = []
for c in campaigns:
    roi = (c["revenue"] - c["spend"]) / c["spend"] * 100 if c["spend"] else None
    rows.append(
        {
            "Campaign": c["name"],
            "Status": c["status"],
            "Spent": f'${c["spend"]:,.0f}',
            "Leads": f'{c["leads"]:,}',
            "Return on spend": f"{roi:,.0f}%" if roi is not None else "—",
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.write("")

# ---------- AI ADVISOR ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🤖 AI Business Marketing Advisor</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Powered by Gemini. A monthly summary in plain English.</div>',
        unsafe_allow_html=True,
    )

    button_label = (
        "Regenerate summary" if "ai_owner" in st.session_state else "Generate monthly summary"
    )
    if st.button(button_label, key="ai_owner_btn"):
        with st.spinner("Writing your monthly summary..."):
            text, error = generate_owner_summary(overall, parts, kpis, items)
        if error:
            st.session_state["ai_owner"] = {"text": fallback_owner_summary(), "error": error}
        else:
            st.session_state["ai_owner"] = {"text": text, "error": None}

    if "ai_owner" in st.session_state:
        result = st.session_state["ai_owner"]
        if result["error"]:
            st.warning("Live AI is unavailable right now, so a demo summary is shown instead.")
            st.caption(result["error"])
        st.markdown(result["text"])