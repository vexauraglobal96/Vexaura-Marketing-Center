from datetime import date, timedelta

import pandas as pd
import streamlit as st
from ai.performance_analyzer import analyze_website, fallback_website_analysis

from components.charts import (
    audience_donut,
    horizontal_bar_chart,
    traffic_trend_chart,
)
from components.metric_cards import kpi_card
from utils.data_loader import load_json

data = load_json("website_analytics.json")

KPI_LABELS = [
    ("visitors", "Website Visitors"),
    ("unique_visitors", "Unique Visitors"),
    ("page_views", "Page Views"),
    ("sessions", "Sessions"),
    ("avg_duration", "Avg. Session Duration"),
    ("bounce_rate", "Bounce Rate"),
    ("returning", "Returning Visitors"),
    ("new_visitors", "New Visitors"),
]

# For these metrics, a decrease is good news
GOOD_WHEN_DOWN = {"bounce_rate"}


def delta_text(value):
    return f"+{value}%" if value >= 0 else f"{value}%"


st.markdown('<h1 class="hero-title">Website Analytics</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Traffic, behavior and conversion insights for your website. '
    "All analytics shown here are simulated.</p>",
    unsafe_allow_html=True,
)

for row_start in (0, 4):
    cols = st.columns(4)
    for col, (key, label) in zip(cols, KPI_LABELS[row_start:row_start + 4]):
        value, delta = data["kpis"][key]
        is_good = delta < 0 if key in GOOD_WHEN_DOWN else delta >= 0
        with col:
            kpi_card(label, value, delta_text(delta), is_good)
    st.write("")

# ---------- TRAFFIC TREND ----------
today = date.today()
count = len(data["daily_visitors"])
labels = [
    (today - timedelta(days=count - 1 - i)).strftime("%b %d") for i in range(count)
]

with st.container(border=True):
    st.markdown('<div class="card-title">Traffic Trend</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-sub">Last 14 days (simulated)</div>', unsafe_allow_html=True)
    st.plotly_chart(
        traffic_trend_chart(labels, data["daily_visitors"], data["daily_sessions"]),
        width="stretch",
        config={"displayModeBar": False},
        key="web_trend",
    )

st.write("")

# ---------- SOURCES / DEVICES / COUNTRIES ----------
c1, c2, c3 = st.columns(3)
with c1:
    with st.container(border=True):
        st.markdown('<div class="card-title">Traffic Sources</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Share of visits</div>', unsafe_allow_html=True)
        st.plotly_chart(
            audience_donut(
                list(data["traffic_sources"].keys()),
                list(data["traffic_sources"].values()),
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="web_sources",
        )
with c2:
    with st.container(border=True):
        st.markdown('<div class="card-title">Device Breakdown</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Share of visits</div>', unsafe_allow_html=True)
        st.plotly_chart(
            audience_donut(
                list(data["devices"].keys()), list(data["devices"].values())
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="web_devices",
        )
with c3:
    with st.container(border=True):
        st.markdown('<div class="card-title">Visitors by Country</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Top 6 countries</div>', unsafe_allow_html=True)
        st.plotly_chart(
            horizontal_bar_chart(
                list(data["countries"].keys()), list(data["countries"].values())
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="web_countries",
        )

st.write("")

# ---------- PAGES TABLES ----------
t1, t2 = st.columns(2)
with t1:
    with st.container(border=True):
        st.markdown('<div class="card-title">Most Visited Pages</div>', unsafe_allow_html=True)
        pages_df = pd.DataFrame(data["top_pages"]).rename(
            columns={
                "page": "Page",
                "views": "Views",
                "avg_time": "Avg. Time",
                "bounce_rate": "Bounce Rate",
            }
        )
        st.dataframe(pages_df, hide_index=True, width="stretch")
with t2:
    with st.container(border=True):
        st.markdown('<div class="card-title">Landing Page Performance</div>', unsafe_allow_html=True)
        landing_df = pd.DataFrame(data["landing_pages"]).rename(
            columns={
                "page": "Landing Page",
                "sessions": "Sessions",
                "conversion_rate": "Conversion Rate",
                "bounce_rate": "Bounce Rate",
            }
        )
        st.dataframe(landing_df, hide_index=True, width="stretch")

        st.write("")

# ---------- AI WEBSITE PERFORMANCE ANALYST ----------
with st.container(border=True):
    st.markdown(
        '<div class="card-title">🤖 AI Website Performance Analyst</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="card-sub">Powered by Gemini. Based on the simulated website data above.</div>',
        unsafe_allow_html=True,
    )

    has_result = "ai_website" in st.session_state
    button_label = "Regenerate analysis" if has_result else "Generate AI analysis"

    if st.button(button_label, key="ai_website_btn"):
        with st.spinner("Analyzing website performance..."):
            text, error = analyze_website(data)
        if error:
            st.session_state["ai_website"] = {
                "text": fallback_website_analysis(),
                "error": error,
            }
        else:
            st.session_state["ai_website"] = {"text": text, "error": None}

    if "ai_website" in st.session_state:
        result = st.session_state["ai_website"]
        if result["error"]:
            st.warning(
                "Live AI is unavailable right now, so a demo analysis is shown instead."
            )
            st.caption(result["error"])
        st.markdown(result["text"])