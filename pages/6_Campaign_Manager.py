import copy
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from components.charts import platform_comparison_chart
from utils.data_loader import load_json

OBJECTIVES = [
    "Brand Awareness",
    "Website Traffic",
    "Lead Generation",
    "Engagement",
    "Sales",
    "Conversions",
]
PLATFORMS = [
    "Meta Ads",
    "Google Ads",
    "LinkedIn Ads",
    "Instagram",
    "Facebook",
    "LinkedIn",
    "TikTok",
    "YouTube",
]
STATUSES = ["Draft", "Scheduled", "Active", "Paused", "Completed"]
STATUS_ICON = {
    "Draft": "⚪",
    "Scheduled": "🔵",
    "Active": "🟢",
    "Paused": "🟡",
    "Completed": "🟣",
}

if "campaigns" not in st.session_state:
    st.session_state.campaigns = copy.deepcopy(load_json("campaigns.json"))

campaigns = st.session_state.campaigns
today = date.today()


def calc(c):
    ctr = c["clicks"] / c["impressions"] * 100 if c["impressions"] else 0
    cpl = c["spend"] / c["leads"] if c["leads"] else 0
    roi = (c["revenue"] - c["spend"]) / c["spend"] * 100 if c["spend"] else 0
    return ctr, cpl, roi


def stat_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="hero-title">Campaign Manager</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Create, track and compare your marketing campaigns. '
    "All campaign data shown here is simulated.</p>",
    unsafe_allow_html=True,
)

# ---------- CREATE CAMPAIGN ----------
with st.expander("➕ Create New Campaign", expanded=False):
    with st.form("create_campaign_form", clear_on_submit=True):
        name = st.text_input("Campaign name")
        description = st.text_area("Campaign description", height=80)

        a1, a2, a3 = st.columns(3)
        with a1:
            objective = st.selectbox("Objective", OBJECTIVES)
        with a2:
            platform = st.selectbox("Platform", PLATFORMS)
        with a3:
            status = st.selectbox("Status", STATUSES)

        audience = st.text_input("Target audience")

        b1, b2, b3 = st.columns(3)
        with b1:
            start_date = st.date_input("Start date", value=today)
        with b2:
            end_date = st.date_input("End date", value=today + timedelta(days=30))
        with b3:
            budget = st.number_input("Budget (USD)", min_value=0, value=1000, step=100)

        created = st.form_submit_button("Create campaign")

    if created:
        if not name.strip():
            st.error("Please enter a campaign name.")
        elif end_date < start_date:
            st.error("The end date must be after the start date.")
        else:
            next_id = max([c["id"] for c in campaigns], default=0) + 1
            campaigns.append(
                {
                    "id": next_id,
                    "name": name.strip(),
                    "description": description.strip() or "No description yet.",
                    "audience": audience.strip() or "Not specified",
                    "platform": platform,
                    "objective": objective,
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                    "budget": int(budget),
                    "spend": 0,
                    "status": status,
                    "impressions": 0,
                    "clicks": 0,
                    "leads": 0,
                    "conversions": 0,
                    "revenue": 0,
                }
            )
            st.success(f'Campaign "{name.strip()}" was created.')

st.write("")

# ---------- SUMMARY CARDS ----------
total_spend = sum(c["spend"] for c in campaigns)
total_impr = sum(c["impressions"] for c in campaigns)
total_clicks = sum(c["clicks"] for c in campaigns)
total_leads = sum(c["leads"] for c in campaigns)
total_conv = sum(c["conversions"] for c in campaigns)
total_revenue = sum(c["revenue"] for c in campaigns)

overall_ctr = total_clicks / total_impr * 100 if total_impr else 0
overall_cpl = total_spend / total_leads if total_leads else 0
overall_roi = (total_revenue - total_spend) / total_spend * 100 if total_spend else 0

row1 = st.columns(4)
with row1[0]:
    stat_card("Total Spend", f"${total_spend:,.0f}")
with row1[1]:
    stat_card("Impressions", f"{total_impr:,}")
with row1[2]:
    stat_card("Clicks", f"{total_clicks:,}")
with row1[3]:
    stat_card("Click-Through Rate", f"{overall_ctr:.2f}%")

st.write("")

row2 = st.columns(4)
with row2[0]:
    stat_card("Leads", f"{total_leads:,}")
with row2[1]:
    stat_card("Conversions", f"{total_conv:,}")
with row2[2]:
    stat_card("Cost per Lead", f"${overall_cpl:,.2f}")
with row2[3]:
    stat_card("ROI", f"{overall_roi:,.0f}%")

st.write("")

# ---------- CAMPAIGN TABLE ----------
st.markdown("### 📋 All Campaigns")

f1, f2 = st.columns(2)
with f1:
    status_filter = st.selectbox("Status", ["All"] + STATUSES, key="camp_status_filter")
with f2:
    objective_filter = st.selectbox(
        "Objective", ["All"] + OBJECTIVES, key="camp_objective_filter"
    )

rows = []
for c in campaigns:
    if status_filter != "All" and c["status"] != status_filter:
        continue
    if objective_filter != "All" and c["objective"] != objective_filter:
        continue
    ctr, cpl, roi = calc(c)
    start = date.fromisoformat(c["start"])
    end = date.fromisoformat(c["end"])
    rows.append(
        {
            "Campaign": c["name"],
            "Status": f'{STATUS_ICON[c["status"]]} {c["status"]}',
            "Objective": c["objective"],
            "Platform": c["platform"],
            "Dates": f"{start:%b %d} – {end:%b %d, %Y}",
            "Budget": f'${c["budget"]:,.0f}',
            "Spent": f'${c["spend"]:,.0f}',
            "Impressions": f'{c["impressions"]:,}',
            "Clicks": f'{c["clicks"]:,}',
            "CTR": f"{ctr:.2f}%",
            "Leads": f'{c["leads"]:,}',
            "Conversions": f'{c["conversions"]:,}',
            "Cost per Lead": f"${cpl:,.2f}" if c["leads"] else "—",
            "ROI": f"{roi:,.0f}%" if c["spend"] else "—",
        }
    )

if rows:
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
else:
    st.warning("No campaigns match the selected filters.")

st.write("")

# ---------- COMPARISON CHART ----------
st.markdown("### 📊 Campaign Comparison")

METRICS = {
    "Impressions": lambda c: c["impressions"],
    "Clicks": lambda c: c["clicks"],
    "CTR (%)": lambda c: round(calc(c)[0], 2),
    "Leads": lambda c: c["leads"],
    "Conversions": lambda c: c["conversions"],
    "Cost per Lead ($)": lambda c: round(calc(c)[1], 2),
    "ROI (%)": lambda c: round(calc(c)[2], 1),
    "Spend ($)": lambda c: c["spend"],
}

chosen_metric = st.selectbox(
    "Compare campaigns by", list(METRICS.keys()), index=3, key="camp_metric"
)

if campaigns:
    with st.container(border=True):
        st.plotly_chart(
            platform_comparison_chart(
                [c["name"] for c in campaigns],
                [METRICS[chosen_metric](c) for c in campaigns],
                chosen_metric,
            ),
            width="stretch",
            config={"displayModeBar": False},
            key="camp_compare",
        )
else:
    st.info("There are no campaigns to compare yet.")

st.write("")

# ---------- EDIT / DELETE ----------
st.markdown("### ✏️ Edit or Delete a Campaign")

if not campaigns:
    st.info("There are no campaigns to manage yet.")
else:
    options = {f'#{c["id"]} · {c["name"]}': c["id"] for c in campaigns}
    chosen_label = st.selectbox(
        "Select campaign", list(options.keys()), key="camp_select"
    )
    cid = options[chosen_label]
    camp = next(c for c in campaigns if c["id"] == cid)

    with st.form(f"edit_form_{cid}"):
        e1, e2, e3 = st.columns(3)
        with e1:
            edit_status = st.selectbox(
                "Status",
                STATUSES,
                index=STATUSES.index(camp["status"]),
                key=f"edit_status_{cid}",
            )
        with e2:
            edit_budget = st.number_input(
                "Budget (USD)",
                min_value=0,
                value=int(camp["budget"]),
                step=100,
                key=f"edit_budget_{cid}",
            )
        with e3:
            edit_end = st.date_input(
                "End date",
                value=date.fromisoformat(camp["end"]),
                key=f"edit_end_{cid}",
            )
        edit_audience = st.text_input(
            "Target audience", value=camp["audience"], key=f"edit_audience_{cid}"
        )
        edit_description = st.text_area(
            "Description",
            value=camp["description"],
            height=80,
            key=f"edit_description_{cid}",
        )
        saved = st.form_submit_button("Save changes")

    if saved:
        camp["status"] = edit_status
        camp["budget"] = int(edit_budget)
        camp["end"] = edit_end.isoformat()
        camp["audience"] = edit_audience.strip() or "Not specified"
        camp["description"] = edit_description.strip() or "No description yet."
        st.toast(f'Campaign "{camp["name"]}" was updated.')
        st.rerun()

    if st.button("Delete this campaign", key=f"camp_delete_{cid}"):
        st.session_state.campaigns = [c for c in campaigns if c["id"] != cid]
        st.toast("Campaign deleted.")
        st.rerun()