import copy
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from components.charts import audience_donut, funnel_chart
from utils.data_loader import load_json

SOURCES = [
    "Website Form",
    "Google Ads",
    "Facebook Ads",
    "Instagram",
    "LinkedIn",
    "Email Campaign",
    "Webinar",
    "Referral",
]
TEAM = ["Liam", "Emma", "Noah", "Olivia"]
STATUSES = ["New", "Contacted", "Qualified", "Converted", "Lost"]
STATUS_ICON = {
    "New": "🔵",
    "Contacted": "🟡",
    "Qualified": "🟣",
    "Converted": "🟢",
    "Lost": "🔴",
}
FUNNEL_STEPS = ["New", "Contacted", "Qualified", "Converted"]

if "leads" not in st.session_state:
    st.session_state.leads = copy.deepcopy(load_json("leads.json"))

leads = st.session_state.leads
today = date.today()


def lead_date(lead):
    return today + timedelta(days=lead["day_offset"])


def stat_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="hero-title">Lead Management</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Track every lead from first contact to conversion. '
    "All lead data shown here is fictional.</p>",
    unsafe_allow_html=True,
)

# ---------- ADD LEAD ----------
with st.expander("➕ Add New Lead", expanded=False):
    with st.form("add_lead_form", clear_on_submit=True):
        a1, a2 = st.columns(2)
        with a1:
            new_name = st.text_input("Lead name")
        with a2:
            new_business = st.text_input("Business name")

        new_email = st.text_input("Email")

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            new_source = st.selectbox("Lead source", SOURCES)
        with b2:
            new_assignee = st.selectbox("Assigned to", TEAM)
        with b3:
            new_status = st.selectbox("Status", STATUSES)
        with b4:
            new_date = st.date_input("Date generated", value=today)

        added = st.form_submit_button("Add lead")

    if added:
        if not new_name.strip():
            st.error("Please enter the lead name.")
        elif "@" not in new_email:
            st.error("Please enter a valid email address.")
        else:
            next_id = max([l["id"] for l in leads], default=0) + 1
            leads.append(
                {
                    "id": next_id,
                    "name": new_name.strip(),
                    "business": new_business.strip() or "Not specified",
                    "email": new_email.strip(),
                    "source": new_source,
                    "day_offset": (new_date - today).days,
                    "assignee": new_assignee,
                    "status": new_status,
                }
            )
            st.success(f'Lead "{new_name.strip()}" was added.')

st.write("")

# ---------- SUMMARY CARDS ----------
total = len(leads)
count_by_status = {s: sum(1 for l in leads if l["status"] == s) for s in STATUSES}
conversion_rate = count_by_status["Converted"] / total * 100 if total else 0

cards = st.columns(5)
with cards[0]:
    stat_card("Total Leads", f"{total}")
with cards[1]:
    stat_card("New Leads", f'{count_by_status["New"]}')
with cards[2]:
    stat_card("Qualified", f'{count_by_status["Qualified"]}')
with cards[3]:
    stat_card("Converted", f'{count_by_status["Converted"]}')
with cards[4]:
    stat_card("Conversion Rate", f"{conversion_rate:.1f}%")

st.write("")

# ---------- PIPELINE ----------
st.markdown("### 🧭 Lead Pipeline")

pipeline_cols = st.columns(5)
for col, status in zip(pipeline_cols, STATUSES):
    with col:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-title">{STATUS_ICON[status]} {status} '
                f'({count_by_status[status]})</div>',
                unsafe_allow_html=True,
            )
            members = [l for l in leads if l["status"] == status]
            if not members:
                st.caption("No leads")
            for l in members:
                st.markdown(f'**{l["name"]}**')
                st.caption(f'{l["business"]} · {l["assignee"]}')

st.write("")

# ---------- FUNNEL + SOURCES ----------
if leads:
    non_lost = [l for l in leads if l["status"] != "Lost"]

    def reached(step):
        index = FUNNEL_STEPS.index(step)
        return sum(1 for l in non_lost if FUNNEL_STEPS.index(l["status"]) >= index)

    funnel_labels = ["All Leads", "Contacted", "Qualified", "Converted"]
    funnel_values = [total] + [reached(s) for s in FUNNEL_STEPS[1:]]

    source_counts = {}
    for l in leads:
        source_counts[l["source"]] = source_counts.get(l["source"], 0) + 1
    source_names = list(source_counts.keys())
    source_shares = [round(source_counts[n] / total * 100, 1) for n in source_names]

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.markdown('<div class="card-title">Conversion Funnel</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-sub">Lost leads are counted only in "All Leads"</div>', unsafe_allow_html=True)
            st.plotly_chart(
                funnel_chart(funnel_labels, funnel_values),
                width="stretch",
                config={"displayModeBar": False},
                key="lead_funnel",
            )
    with right:
        with st.container(border=True):
            st.markdown('<div class="card-title">Lead Sources</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-sub">Share of all leads</div>', unsafe_allow_html=True)
            st.plotly_chart(
                audience_donut(source_names, source_shares),
                width="stretch",
                config={"displayModeBar": False},
                key="lead_sources",
            )

st.write("")

# ---------- LEADS TABLE ----------
st.markdown("### 📇 All Leads")

f1, f2, f3, f4 = st.columns(4)
with f1:
    status_filter = st.selectbox("Status", ["All"] + STATUSES, key="lead_status_filter")
with f2:
    source_filter = st.selectbox("Source", ["All"] + SOURCES, key="lead_source_filter")
with f3:
    assignee_filter = st.selectbox("Assigned to", ["All"] + TEAM, key="lead_assignee_filter")
with f4:
    sort_by = st.selectbox(
        "Sort by", ["Newest first", "Oldest first", "Name A-Z"], key="lead_sort"
    )

search_text = st.text_input("Search by name, business or email", key="lead_search")

filtered = []
for l in leads:
    if status_filter != "All" and l["status"] != status_filter:
        continue
    if source_filter != "All" and l["source"] != source_filter:
        continue
    if assignee_filter != "All" and l["assignee"] != assignee_filter:
        continue
    if search_text:
        haystack = f'{l["name"]} {l["business"]} {l["email"]}'.lower()
        if search_text.lower() not in haystack:
            continue
    filtered.append(l)

if sort_by == "Newest first":
    filtered.sort(key=lambda l: l["day_offset"], reverse=True)
elif sort_by == "Oldest first":
    filtered.sort(key=lambda l: l["day_offset"])
else:
    filtered.sort(key=lambda l: l["name"].lower())

if filtered:
    table = pd.DataFrame(
        [
            {
                "Lead": l["name"],
                "Business": l["business"],
                "Email": l["email"],
                "Source": l["source"],
                "Date Generated": lead_date(l).strftime("%b %d, %Y"),
                "Assigned To": l["assignee"],
                "Status": f'{STATUS_ICON[l["status"]]} {l["status"]}',
            }
            for l in filtered
        ]
    )
    st.dataframe(table, hide_index=True, width="stretch")
else:
    st.warning("No leads match the selected filters.")

st.write("")

# ---------- EDIT / DELETE ----------
st.markdown("### ✏️ Edit or Delete a Lead")

if not leads:
    st.info("There are no leads to manage yet.")
else:
    options = {f'#{l["id"]} · {l["name"]} ({l["business"]})': l["id"] for l in leads}
    chosen_label = st.selectbox("Select lead", list(options.keys()), key="lead_select")
    lid = options[chosen_label]
    lead = next(l for l in leads if l["id"] == lid)

    with st.form(f"edit_lead_form_{lid}"):
        e1, e2 = st.columns(2)
        with e1:
            edit_name = st.text_input("Lead name", value=lead["name"], key=f"el_name_{lid}")
        with e2:
            edit_business = st.text_input(
                "Business name", value=lead["business"], key=f"el_business_{lid}"
            )
        edit_email = st.text_input("Email", value=lead["email"], key=f"el_email_{lid}")

        g1, g2, g3 = st.columns(3)
        with g1:
            edit_source = st.selectbox(
                "Lead source",
                SOURCES,
                index=SOURCES.index(lead["source"]) if lead["source"] in SOURCES else 0,
                key=f"el_source_{lid}",
            )
        with g2:
            edit_assignee = st.selectbox(
                "Assigned to",
                TEAM,
                index=TEAM.index(lead["assignee"]) if lead["assignee"] in TEAM else 0,
                key=f"el_assignee_{lid}",
            )
        with g3:
            edit_status = st.selectbox(
                "Status",
                STATUSES,
                index=STATUSES.index(lead["status"]),
                key=f"el_status_{lid}",
            )
        saved = st.form_submit_button("Save changes")

    if saved:
        if not edit_name.strip():
            st.error("The lead name cannot be empty.")
        elif "@" not in edit_email:
            st.error("Please enter a valid email address.")
        else:
            lead["name"] = edit_name.strip()
            lead["business"] = edit_business.strip() or "Not specified"
            lead["email"] = edit_email.strip()
            lead["source"] = edit_source
            lead["assignee"] = edit_assignee
            lead["status"] = edit_status
            st.toast(f'Lead "{lead["name"]}" was updated.')
            st.rerun()

    if st.button("Delete this lead", key=f"lead_delete_{lid}"):
        st.session_state.leads = [l for l in leads if l["id"] != lid]
        st.toast("Lead deleted.")
        st.rerun()