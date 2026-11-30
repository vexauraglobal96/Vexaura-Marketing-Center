import utils.env_bridge
import os
from datetime import date, timedelta

import streamlit as st

from ai.owner_advisor import generate_overview_insights
from components.charts import (
    audience_donut,
    dual_line_chart,
    followers_line_chart,
    platform_comparison_chart,
)
from components.metric_cards import kpi_card
from utils.overview_data import (
    CUSTOM,
    PERIODS,
    get_period,
    overdue_task_list,
    pending_task_list,
    recent_activities,
    rule_insights,
    todays_content,
)
from utils.owner_metrics import health_label, health_scores, pending_approvals

today = date.today()

st.markdown(
    '<div class="badge-wrap"><span class="demo-badge">● DEMO MODE · Simulated Data</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<h1 class="hero-title">VEXAURA AI MARKETING COMMAND CENTER</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="hero-tagline">One Intelligent Workspace. Complete Marketing Visibility.</p>',
    unsafe_allow_html=True,
)

# ---------- DATE FILTER ----------
f1, f2, _ = st.columns([1, 1.6, 1.4])
with f1:
    choice = st.selectbox(
        "Date range",
        list(PERIODS.keys()) + [CUSTOM],
        index=2,
        key="overview_period",
    )

start = end = None
if choice == CUSTOM:
    with f2:
        picked = st.date_input(
            "Select dates",
            value=(today - timedelta(days=29), today),
            max_value=today,
            key="overview_custom",
        )
    if isinstance(picked, (tuple, list)) and len(picked) == 2:
        start, end = picked
    else:
        st.info("Please pick both a start date and an end date. Showing the last 30 days for now.")

period = get_period(choice, start, end)

st.caption(
    f'Showing: {period["label"]} ({period["days"]} day(s)). '
    "Changes are compared with the previous period of the same length."
)

# ---------- KPI CARDS ----------
for row_start in (0, 4):
    cols = st.columns(4)
    for col, (label, value, delta, positive) in zip(cols, period["kpis"][row_start:row_start + 4]):
        with col:
            kpi_card(label, value, delta, positive)
    st.write("")

# ---------- HEALTH SCORE + AI INSIGHTS ----------
overall, _parts = health_scores()
health_text, health_color = health_label(overall)
base_insights = rule_insights(period)

left, right = st.columns([1, 2])
with left:
    st.markdown(
        '<div class="kpi-card" style="text-align:center;padding:26px 16px;">'
        '<div class="kpi-label">Marketing Health</div>'
        f'<div style="font-size:3.4rem;font-weight:800;line-height:1.1;color:{health_color};">{overall}</div>'
        f'<div style="font-weight:700;color:{health_color};">{health_text}</div>'
        '<div class="kpi-label" style="margin-top:6px;">out of 100 · see Owner View for details</div>'
        "</div>",
        unsafe_allow_html=True,
    )
with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">🤖 AI Marketing Insights</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-sub">Quick observations from your data. Use the button for a sharper AI summary.</div>',
            unsafe_allow_html=True,
        )

        ai_state = st.session_state.get("ai_overview")
        has_ai = bool(ai_state) and ai_state["period"] == period["label"]

        if has_ai:
            if ai_state["error"]:
                st.warning("Live AI is unavailable right now, so the basic insights are shown.")
                st.caption(ai_state["error"])
            st.markdown(ai_state["text"])
        else:
            st.markdown("\n".join(f"- {line}" for line in base_insights))

        button_label = "Regenerate AI insights" if has_ai else "Generate AI insights"
        if st.button(button_label, key="ai_overview_btn"):
            with st.spinner("Analyzing your marketing data..."):
                text, error = generate_overview_insights(
                    period["label"], period["kpis"], base_insights
                )
            if error:
                text = "\n".join(f"- {line}" for line in base_insights)
            st.session_state["ai_overview"] = {
                "period": period["label"],
                "text": text,
                "error": error,
            }
            st.rerun()

st.write("")

# ---------- ROW 1: TRAFFIC + SOURCES ----------
left, right = st.columns([1.6, 1])
with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Website Traffic</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Visitors and sessions (simulated)</div>', unsafe_allow_html=True)
        st.plotly_chart(
            dual_line_chart(
                period["labels"], period["visitors"], period["sessions"], "Visitors", "Sessions"
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="ov_traffic",
        )
with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">Traffic Sources</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Share of visits (simulated)</div>', unsafe_allow_html=True)
        st.plotly_chart(
            audience_donut(
                list(period["traffic_sources"].keys()),
                list(period["traffic_sources"].values()),
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="ov_sources",
        )

st.write("")

# ---------- ROW 2: SOCIAL GROWTH + MARKETING PERFORMANCE ----------
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Social Media Growth</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Total followers across all platforms (simulated)</div>', unsafe_allow_html=True)
        st.plotly_chart(
            followers_line_chart(period["labels"], period["followers"]),
            width="stretch",
            config={"displayModeBar": False},
            key="ov_followers",
        )
with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">Marketing Performance</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Leads and converted leads (simulated)</div>', unsafe_allow_html=True)
        st.plotly_chart(
            dual_line_chart(
                period["labels"], period["leads"], period["converted"], "Leads", "Converted leads"
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="ov_performance",
        )

st.write("")

# ---------- ROW 3: PLATFORM-WISE PERFORMANCE ----------
with st.container(border=True):
    st.markdown('<div class="card-title">Platform-wise Performance</div>', unsafe_allow_html=True)
    metric = st.selectbox(
        "Compare platforms by",
        ["Reach", "Followers", "Engagement rate (%)"],
        key="overview_platform_metric",
    )
    names = list(period["platforms"].keys())
    values = [period["platforms"][n][metric] for n in names]
    st.plotly_chart(
        platform_comparison_chart(names, values, metric),
        width="stretch",
        config={"displayModeBar": False},
        key="ov_platforms",
    )

st.write("")

# ---------- TODAY'S CONTENT + RECENT ACTIVITIES ----------
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">📌 Today\'s Scheduled Content</div>', unsafe_allow_html=True)
        todays = todays_content()
        if not todays:
            st.caption("No content is scheduled for today.")
        for c in todays:
            st.markdown(f'**{c["title"]}**')
            st.caption(
                f'{c["platform"]} · {c["format"]} · {c["time"]} · '
                f'{c["assignee"]} · {c["status"]}'
            )
with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">🕘 Recent Marketing Activities</div>', unsafe_allow_html=True)
        activities = recent_activities()
        if not activities:
            st.caption("No recent activity yet.")
        for icon, text, when in activities:
            st.markdown(f"{icon} {text}")
            st.caption(when)

st.write("")

# ---------- TASKS + APPROVALS ----------
c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        pending_count, pending_items = pending_task_list()
        st.markdown(
            f'<div class="card-title">⏳ Pending Tasks ({pending_count})</div>',
            unsafe_allow_html=True,
        )
        if not pending_items:
            st.caption("No pending tasks.")
        for t in pending_items:
            due = today + timedelta(days=t["day_offset"])
            st.markdown(f'**{t["title"]}**')
            st.caption(f'{t["assignee"]} · Due {due:%b %d}')

with c2:
    with st.container(border=True):
        overdue_items = overdue_task_list()
        st.markdown(
            f'<div class="card-title">🔴 Overdue Activities ({len(overdue_items)})</div>',
            unsafe_allow_html=True,
        )
        if not overdue_items:
            st.success("Nothing is overdue.")
        for t in overdue_items:
            late = abs(t["day_offset"]) if t["day_offset"] < 0 else 0
            st.markdown(f'**{t["title"]}**')
            st.caption(f'{t["assignee"]} · {late} day(s) late')

with c3:
    with st.container(border=True):
        approvals = pending_approvals()
        st.markdown(
            f'<div class="card-title">📝 Pending Client Approvals ({len(approvals)})</div>',
            unsafe_allow_html=True,
        )
        if not approvals:
            st.caption("No approvals are waiting.")
        for text in approvals:
            st.markdown(f"- {text}")

if os.getenv("GEMINI_API_KEY"):
    st.caption("✅ Gemini API connected")
else:
    st.error("❌ Gemini API key not found. Please check your .env file.")