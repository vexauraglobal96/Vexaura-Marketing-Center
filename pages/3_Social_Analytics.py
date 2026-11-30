import pandas as pd
import streamlit as st

from ai.performance_analyzer import analyze_social_platform, fallback_analysis
from components.charts import (
    audience_donut,
    followers_line_chart,
    platform_comparison_chart,
)
from components.metric_cards import kpi_card
from utils.data_loader import load_json

data = load_json("social_analytics.json")
months = data["months"]
platforms = data["platforms"]

LABELS = [
    ("followers", "Followers"),
    ("reach", "Reach"),
    ("impressions", "Impressions"),
    ("engagement_rate", "Engagement Rate"),
    ("likes", "Likes"),
    ("comments", "Comments"),
    ("shares", "Shares"),
    ("saves", "Saves"),
]


def format_value(key, value):
    if key == "engagement_rate":
        return f"{value}%"
    return f"{value:,}"


def delta_text(value):
    return f"+{value}%" if value >= 0 else f"{value}%"


st.markdown('<h1 class="hero-title">Social Media Analytics</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Performance across all connected platforms. '
    "All analytics shown here are simulated.</p>",
    unsafe_allow_html=True,
)

tabs = st.tabs(list(platforms.keys()))

for tab, (name, info) in zip(tabs, platforms.items()):
    with tab:
        metrics = info["metrics"]

        for row_start in (0, 4):
            cols = st.columns(4)
            for col, (key, label) in zip(cols, LABELS[row_start:row_start + 4]):
                value, delta = metrics[key]
                with col:
                    kpi_card(label, format_value(key, value), delta_text(delta), delta >= 0)
            st.write("")

        left, right = st.columns([1.6, 1])
        with left:
            with st.container(border=True):
                st.markdown('<div class="card-title">Follower Growth</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-sub">Last 12 months (simulated)</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    followers_line_chart(months, info["history"]),
                    width="stretch",
                    config={"displayModeBar": False},
                    key=f"growth_{name}",
                )
        with right:
            with st.container(border=True):
                st.markdown('<div class="card-title">Audience by Country</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-sub">Share of followers (simulated)</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    audience_donut(
                        list(info["countries"].keys()), list(info["countries"].values())
                    ),
                    width="stretch",
                    config={"displayModeBar": False},
                    key=f"audience_{name}",
                )

        st.write("")

        p1, p2, p3 = st.columns(3)
        with p1:
            with st.container(border=True):
                st.markdown('<div class="card-title">🕒 Best Posting Time</div>', unsafe_allow_html=True)
                st.write(info["best_time"])
                st.markdown('<div class="card-sub">Audience age groups</div>', unsafe_allow_html=True)
                for group, share in info["age_groups"].items():
                    st.caption(f"{group}: {share}%")
        with p2:
            with st.container(border=True):
                st.markdown('<div class="card-title">🏆 Best Performing Posts</div>', unsafe_allow_html=True)
                st.dataframe(
                    pd.DataFrame(info["top_posts"]).rename(
                        columns={"title": "Post", "engagement": "Engagement"}
                    ),
                    hide_index=True,
                    width="stretch",
                )
        with p3:
            with st.container(border=True):
                st.markdown('<div class="card-title">⚠️ Underperforming Posts</div>', unsafe_allow_html=True)
                st.dataframe(
                    pd.DataFrame(info["weak_posts"]).rename(
                        columns={"title": "Post", "engagement": "Engagement"}
                    ),
                    hide_index=True,
                    width="stretch",
                )

        # ---------- AI PERFORMANCE ANALYSIS ----------
        st.write("")
        ai_key = f"ai_social_{name}"
        with st.container(border=True):
            st.markdown(
                f'<div class="card-title">🤖 AI Performance Analysis · {name}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="card-sub">Powered by Gemini. Based on the simulated metrics above.</div>',
                unsafe_allow_html=True,
            )

            has_result = ai_key in st.session_state
            button_label = "Regenerate analysis" if has_result else "Generate AI analysis"

            if st.button(button_label, key=f"ai_btn_{name}"):
                with st.spinner("Analyzing performance data..."):
                    text, error = analyze_social_platform(name, info)
                if error:
                    st.session_state[ai_key] = {"text": fallback_analysis(name), "error": error}
                else:
                    st.session_state[ai_key] = {"text": text, "error": None}

            if ai_key in st.session_state:
                result = st.session_state[ai_key]
                if result["error"]:
                    st.warning(
                        "Live AI is unavailable right now, so a demo analysis is shown instead."
                    )
                    st.caption(result["error"])
                st.markdown(result["text"])

st.write("")
st.markdown("### 📊 Platform Comparison")

label_map = {label: key for key, label in LABELS}
chosen_label = st.selectbox("Compare platforms by", list(label_map.keys()), index=3)
chosen_key = label_map[chosen_label]

names = list(platforms.keys())
values = [platforms[n]["metrics"][chosen_key][0] for n in names]

with st.container(border=True):
    st.plotly_chart(
        platform_comparison_chart(names, values, chosen_label),
        width="stretch",
        config={"displayModeBar": False},
        key="platform_compare",
    )