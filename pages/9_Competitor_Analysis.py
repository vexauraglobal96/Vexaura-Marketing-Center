import pandas as pd
import streamlit as st

from ai.competitor_analyzer import (
    FOCUS_OPTIONS,
    analyze_competitors,
    fallback_competitors,
)
from components.charts import platform_comparison_chart
from utils.data_loader import load_json

data = load_json("competitors.json")
brand = data["your_brand"]
competitors = data["competitors"]


def stat_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def bullet_list(items):
    return "\n".join(f"- {item}" for item in items)


st.markdown('<h1 class="hero-title">Competitor Analysis</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">See how you compare and where you can win.</p>',
    unsafe_allow_html=True,
)
st.info(
    "All competitors and numbers on this page are fictional sample data. "
    "No real competitor data was collected."
)

# ---------- COMPARISON TABLE ----------
st.markdown("### 📋 Competitor Overview")

rows = [
    {
        "Company": f'⭐ {brand["name"]}',
        "Followers": f'{brand["followers"]:,}',
        "Posts per Week": brand["posts_per_week"],
        "Engagement Rate": f'{brand["engagement_rate"]}%',
        "Content Formats": ", ".join(brand["formats"]),
    }
]
for c in competitors:
    rows.append(
        {
            "Company": c["name"],
            "Followers": f'{c["followers"]:,}',
            "Posts per Week": c["posts_per_week"],
            "Engagement Rate": f'{c["engagement_rate"]}%',
            "Content Formats": ", ".join(c["formats"]),
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.write("")

# ---------- COMPARISON CHART ----------
st.markdown("### 📊 Comparison Chart")

METRICS = {
    "Followers": "followers",
    "Posts per week": "posts_per_week",
    "Engagement rate (%)": "engagement_rate",
}
chosen_label = st.selectbox("Compare by", list(METRICS.keys()), index=2, key="comp_metric")
chosen_key = METRICS[chosen_label]

names = [brand["name"]] + [c["name"] for c in competitors]
values = [brand[chosen_key]] + [c[chosen_key] for c in competitors]

with st.container(border=True):
    st.plotly_chart(
        platform_comparison_chart(names, values, chosen_label),
        width="stretch",
        config={"displayModeBar": False},
        key="comp_chart",
    )

st.write("")

# ---------- COMPETITOR DETAILS ----------
st.markdown("### 🔍 Competitor Details")

tabs = st.tabs([c["name"] for c in competitors])
for tab, c in zip(tabs, competitors):
    with tab:
        cols = st.columns(3)
        with cols[0]:
            stat_card("Followers", f'{c["followers"]:,}')
        with cols[1]:
            stat_card("Posts per Week", f'{c["posts_per_week"]}')
        with cols[2]:
            stat_card("Engagement Rate", f'{c["engagement_rate"]}%')
        st.write("")

        with st.container(border=True):
            st.markdown('<div class="card-title">🏆 Top Performing Content</div>', unsafe_allow_html=True)
            top = c["top_content"]
            st.write(f'**{top["title"]}**')
            st.caption(f'{top["format"]} · Engagement {top["engagement"]}')
            st.caption("Content formats: " + ", ".join(c["formats"]))

        st.write("")
        s1, s2, s3 = st.columns(3)
        with s1:
            with st.container(border=True):
                st.markdown('<div class="card-title">✅ Strengths</div>', unsafe_allow_html=True)
                st.markdown(bullet_list(c["strengths"]))
        with s2:
            with st.container(border=True):
                st.markdown('<div class="card-title">⚠️ Weaknesses</div>', unsafe_allow_html=True)
                st.markdown(bullet_list(c["weaknesses"]))
        with s3:
            with st.container(border=True):
                st.markdown('<div class="card-title">💡 Marketing Opportunities</div>', unsafe_allow_html=True)
                st.markdown(bullet_list(c["opportunities"]))

st.write("")

# ---------- AI COMPETITOR ANALYST ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🤖 AI Competitor Analyst</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Powered by Gemini. Based on the fictional sample data above.</div>',
        unsafe_allow_html=True,
    )

    all_names = [c["name"] for c in competitors]
    selected = st.multiselect(
        "Competitors to analyze", all_names, default=all_names, key="comp_selected"
    )
    focus = st.selectbox("Analysis focus", list(FOCUS_OPTIONS.keys()), key="comp_focus")

    if st.button("Run AI competitor analysis", key="comp_ai_btn"):
        if not selected:
            st.error("Please select at least one competitor.")
        else:
            with st.spinner("Analyzing competitors..."):
                text, error = analyze_competitors(data, selected, focus)
            if error:
                st.session_state["ai_comp"] = {
                    "focus": focus,
                    "text": fallback_competitors(focus),
                    "error": error,
                }
            else:
                st.session_state["ai_comp"] = {"focus": focus, "text": text, "error": None}

    if "ai_comp" in st.session_state:
        result = st.session_state["ai_comp"]
        st.markdown(f'**Result for: {result["focus"]}**')
        if result["error"]:
            st.warning(
                "Live AI is unavailable right now, so a demo response is shown instead."
            )
            st.caption(result["error"])
        st.markdown(result["text"])