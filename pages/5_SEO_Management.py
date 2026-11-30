import pandas as pd
import streamlit as st

from ai.seo_analyzer import TASKS, fallback_seo, run_seo_task
from components.charts import simple_line_chart
from components.metric_cards import kpi_card
from utils.data_loader import load_json

data = load_json("seo_data.json")

KPI_LABELS = [
    ("health_score", "SEO Health Score"),
    ("page_speed", "Page Speed (Mobile)"),
    ("organic_traffic", "Organic Traffic"),
    ("backlinks", "Total Backlinks"),
    ("referring_domains", "Referring Domains"),
    ("top10_keywords", "Keywords in Top 10"),
]

SEVERITY_ICON = {"Critical": "🔴", "Warning": "🟡", "Good": "🟢"}


def delta_text(value):
    return f"+{value}%" if value >= 0 else f"{value}%"


def change_text(change):
    if change > 0:
        return f"▲ {change}"
    if change < 0:
        return f"▼ {abs(change)}"
    return "–"


st.markdown('<h1 class="hero-title">SEO Management</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Audit, rankings and AI recommendations. '
    "All SEO data shown here is simulated and no real website is crawled.</p>",
    unsafe_allow_html=True,
)

for row_start in (0, 3):
    cols = st.columns(3)
    for col, (key, label) in zip(cols, KPI_LABELS[row_start:row_start + 3]):
        value, delta = data["kpis"][key]
        with col:
            kpi_card(label, value, delta_text(delta), delta >= 0)
    st.write("")

# ---------- ORGANIC TRAFFIC + BACKLINKS ----------
left, right = st.columns([1.6, 1])
with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Organic Traffic</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Last 12 months (simulated)</div>', unsafe_allow_html=True)
        st.plotly_chart(
            simple_line_chart(data["months"], data["organic_traffic"], "Organic visits"),
            width="stretch",
            config={"displayModeBar": False},
            key="seo_organic",
        )
with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">Backlink Overview</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Link profile summary</div>', unsafe_allow_html=True)
        backlink_df = pd.DataFrame(data["backlink_overview"]).rename(
            columns={"metric": "Metric", "value": "Value"}
        )
        st.dataframe(backlink_df, hide_index=True, width="stretch")

st.write("")

# ---------- TECHNICAL AUDIT ----------
st.markdown("### 🛠️ Technical SEO Audit")

issues = data["issues"]
counts = {s: sum(1 for i in issues if i["severity"] == s) for s in SEVERITY_ICON}

sc1, sc2, sc3 = st.columns(3)
for col, (sev, icon) in zip((sc1, sc2, sc3), SEVERITY_ICON.items()):
    with col:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">{icon} {sev}</div>'
            f'<div class="kpi-value">{counts[sev]}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
severity_filter = st.selectbox(
    "Filter by severity", ["All"] + list(SEVERITY_ICON.keys()), key="seo_severity"
)

issue_rows = []
for item in issues:
    if severity_filter != "All" and item["severity"] != severity_filter:
        continue
    pages = item["pages_affected"]
    issue_rows.append(
        {
            "Severity": f'{SEVERITY_ICON[item["severity"]]} {item["severity"]}',
            "Issue": item["issue"],
            "Category": item["category"],
            "Pages Affected": str(pages) if pages else "—",
            "Recommended Fix": item["fix"],
        }
    )

st.dataframe(pd.DataFrame(issue_rows), hide_index=True, width="stretch")

st.write("")

# ---------- KEYWORD RANKINGS ----------
st.markdown("### 🔑 Keyword Rankings")

keyword_rows = [
    {
        "Keyword": k["keyword"],
        "Position": k["position"],
        "Change": change_text(k["change"]),
        "Monthly Searches": f'{k["volume"]:,}',
    }
    for k in sorted(data["keywords"], key=lambda x: x["position"])
]
st.dataframe(pd.DataFrame(keyword_rows), hide_index=True, width="stretch")

st.write("")

# ---------- AI SEO ANALYST ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🤖 AI SEO Analyst</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Powered by Gemini. No website is crawled. '
        "Paste a sample URL or page text below.</div>",
        unsafe_allow_html=True,
    )

    task = st.selectbox("What do you need?", list(TASKS.keys()), key="seo_task")
    page_input = st.text_area(
        "Sample page URL or page content",
        height=120,
        placeholder="Example: https://example.com/pricing, or paste the page text here.",
        key="seo_page_input",
    )

    if st.button("Run AI SEO analysis", key="seo_ai_btn"):
        with st.spinner("Analyzing..."):
            text, error = run_seo_task(task, data, page_input)
        if error:
            st.session_state["ai_seo"] = {
                "task": task,
                "text": fallback_seo(task),
                "error": error,
            }
        else:
            st.session_state["ai_seo"] = {"task": task, "text": text, "error": None}

    if "ai_seo" in st.session_state:
        result = st.session_state["ai_seo"]
        st.markdown(f'**Result for: {result["task"]}**')
        if result["error"]:
            st.warning(
                "Live AI is unavailable right now, so a demo response is shown instead."
            )
            st.caption(result["error"])
        st.markdown(result["text"])