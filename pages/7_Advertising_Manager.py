import pandas as pd
import streamlit as st

from ai.ad_analyzer import analyze_ads, fallback_ads
from components.charts import audience_donut, platform_comparison_chart
from utils.data_loader import load_json

data = load_json("ads_data.json")
platforms = data["platforms"]

CARD_KEYS = [
    ("Spend", "Total Ad Spend"),
    ("Impressions", "Impressions"),
    ("Clicks", "Clicks"),
    ("CTR (%)", "CTR"),
    ("CPC ($)", "CPC"),
    ("CPM ($)", "CPM"),
    ("Conversions", "Conversions"),
    ("Cost per Conversion ($)", "Cost per Conversion"),
    ("ROAS (x)", "ROAS"),
]


def compute(p):
    spend = p["spend"]
    impressions = p["impressions"]
    clicks = p["clicks"]
    conversions = p["conversions"]
    revenue = p["revenue"]
    return {
        "Spend": spend,
        "Impressions": impressions,
        "Clicks": clicks,
        "CTR (%)": clicks / impressions * 100 if impressions else 0,
        "CPC ($)": spend / clicks if clicks else 0,
        "CPM ($)": spend / impressions * 1000 if impressions else 0,
        "Conversions": conversions,
        "Cost per Conversion ($)": spend / conversions if conversions else 0,
        "ROAS (x)": revenue / spend if spend else 0,
    }


def fmt(key, value):
    if key == "Spend":
        return f"${value:,.0f}"
    if key in ("CPC ($)", "CPM ($)", "Cost per Conversion ($)"):
        return f"${value:,.2f}"
    if key == "CTR (%)":
        return f"{value:.2f}%"
    if key == "ROAS (x)":
        return f"{value:.2f}x"
    return f"{value:,.0f}"


def stat_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


per_platform = {name: compute(p) for name, p in platforms.items()}

totals_raw = {
    field: sum(p[field] for p in platforms.values())
    for field in ("spend", "impressions", "clicks", "conversions", "revenue")
}
totals = compute(totals_raw)

st.markdown('<h1 class="hero-title">Advertising Manager</h1>', unsafe_allow_html=True)
st.markdown(
    f'<p class="hero-tagline">{data["period"]} across Meta Ads, Google Ads and '
    "LinkedIn Ads. All advertising data shown here is simulated and no real "
    "ad accounts are connected.</p>",
    unsafe_allow_html=True,
)

# ---------- TOTAL KPI CARDS ----------
for row_start in (0, 3, 6):
    cols = st.columns(3)
    for col, (key, label) in zip(cols, CARD_KEYS[row_start:row_start + 3]):
        with col:
            stat_card(label, fmt(key, totals[key]))
    st.write("")

# ---------- BUDGET + COMPARISON ----------
left, right = st.columns([1, 1.4])

with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Budget Allocation</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Share of total ad spend</div>', unsafe_allow_html=True)
        names = list(platforms.keys())
        shares = [
            round(per_platform[n]["Spend"] / totals["Spend"] * 100, 1) for n in names
        ]
        st.plotly_chart(
            audience_donut(names, shares),
            width="stretch",
            config={"displayModeBar": False},
            key="ads_budget",
        )

with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">Platform Comparison</div>', unsafe_allow_html=True)
        metric_keys = [k for k, _ in CARD_KEYS]
        chosen = st.selectbox(
            "Compare platforms by", metric_keys, index=8, key="ads_metric"
        )
        values = [round(per_platform[n][chosen], 2) for n in names]
        st.plotly_chart(
            platform_comparison_chart(names, values, chosen),
            width="stretch",
            config={"displayModeBar": False},
            key="ads_compare",
        )

st.write("")

# ---------- PLATFORM TABS ----------
st.markdown("### 📣 Platform Performance")

tabs = st.tabs(list(platforms.keys()))
for tab, (name, p) in zip(tabs, platforms.items()):
    with tab:
        s = per_platform[name]
        cols = st.columns(4)
        for col, key, label in zip(
            cols,
            ["Spend", "CTR (%)", "CPC ($)", "ROAS (x)"],
            ["Spend", "CTR", "CPC", "ROAS"],
        ):
            with col:
                stat_card(label, fmt(key, s[key]))
        st.write("")

        rows = []
        for c in p["campaigns"]:
            cost_conv = c["spend"] / c["conversions"] if c["conversions"] else 0
            rows.append(
                {
                    "Campaign": c["name"],
                    "Status": ("🟢 " if c["status"] == "Active" else "🟡 ") + c["status"],
                    "Spend": f'${c["spend"]:,.0f}',
                    "Clicks": f'{c["clicks"]:,}',
                    "Conversions": f'{c["conversions"]:,}',
                    "Cost per Conversion": f"${cost_conv:,.2f}" if c["conversions"] else "—",
                }
            )
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.write("")

# ---------- ALERTS ----------
st.markdown("### 🚨 Advertising Alerts")

LEVELS = {
    "critical": st.error,
    "warning": st.warning,
    "info": st.info,
    "good": st.success,
}
for alert in data["alerts"]:
    LEVELS[alert["level"]](alert["message"])

st.write("")

# ---------- AI RECOMMENDATIONS ----------
with st.container(border=True):
    st.markdown(
        '<div class="card-title">🤖 AI Advertising Recommendations</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="card-sub">Powered by Gemini. Based on the simulated advertising data above.</div>',
        unsafe_allow_html=True,
    )

    label = "Regenerate recommendations" if "ai_ads" in st.session_state else "Generate AI recommendations"

    if st.button(label, key="ai_ads_btn"):
        with st.spinner("Analyzing advertising performance..."):
            text, error = analyze_ads(data)
        if error:
            st.session_state["ai_ads"] = {"text": fallback_ads(), "error": error}
        else:
            st.session_state["ai_ads"] = {"text": text, "error": None}

    if "ai_ads" in st.session_state:
        result = st.session_state["ai_ads"]
        if result["error"]:
            st.warning(
                "Live AI is unavailable right now, so a demo response is shown instead."
            )
            st.caption(result["error"])
        st.markdown(result["text"])