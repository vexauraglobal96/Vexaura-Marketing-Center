import copy
from datetime import date, time as dtime, timedelta

import pandas as pd
import streamlit as st

from utils.data_loader import load_json

PLATFORMS = ["Instagram", "Facebook", "LinkedIn", "TikTok", "YouTube"]
FORMATS = ["Reel", "Post", "Carousel", "Story", "Short", "Video"]
TEAM = ["Liam", "Emma", "Noah", "Olivia"]

STATUS_COLORS = {
    "Idea": "#8B8FB0",
    "Draft": "#F59E0B",
    "In Review": "#22D3EE",
    "Approved": "#34D399",
    "Scheduled": "#8B8DFF",
    "Published": "#A855F7",
}
STATUSES = list(STATUS_COLORS.keys())

if "content_items" not in st.session_state:
    st.session_state.content_items = copy.deepcopy(load_json("content_calendar.json"))

items = st.session_state.content_items
today = date.today()


def item_date(item):
    return today + timedelta(days=item["day_offset"])


def status_pill(status):
    color = STATUS_COLORS.get(status, "#8B8FB0")
    return (
        f'<span style="display:inline-block;padding:4px 12px;border-radius:999px;'
        f'border:1px solid {color};color:{color};font-size:12px;font-weight:600;">'
        f"{status}</span>"
    )


st.markdown('<h1 class="hero-title">Content Planner</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Plan, schedule and approve your content.</p>',
    unsafe_allow_html=True,
)

# ---------- ADD NEW CONTENT FORM ----------
with st.expander("➕ Add New Content", expanded=False):
    with st.form("add_content_form", clear_on_submit=True):
        title = st.text_input("Content title")

        a1, a2, a3 = st.columns(3)
        with a1:
            new_platform = st.selectbox("Platform", PLATFORMS)
        with a2:
            new_format = st.selectbox("Content format", FORMATS)
        with a3:
            new_assignee = st.selectbox("Assign to", TEAM)

        caption = st.text_area("Caption", height=100)
        hashtags = st.text_input("Hashtags", placeholder="#marketing #growth")

        b1, b2, b3 = st.columns(3)
        with b1:
            publish_date = st.date_input("Publishing date", value=today)
        with b2:
            publish_time = st.time_input("Publishing time", value=dtime(10, 0))
        with b3:
            new_status = st.selectbox("Status", STATUSES, index=1)

        submitted = st.form_submit_button("Add to planner")

    if submitted:
        if not title.strip():
            st.error("Please enter a content title.")
        else:
            next_id = max([i["id"] for i in items], default=0) + 1
            items.append(
                {
                    "id": next_id,
                    "title": title.strip(),
                    "platform": new_platform,
                    "format": new_format,
                    "caption": caption.strip() or "No caption yet.",
                    "hashtags": hashtags.strip(),
                    "assignee": new_assignee,
                    "day_offset": (publish_date - today).days,
                    "time": publish_time.strftime("%I:%M %p"),
                    "status": new_status,
                }
            )
            st.success(f'"{title.strip()}" was added to your content planner.')

st.write("")

# ---------- WHAT SHOULD WE POST TODAY ----------
st.markdown("### 📌 WHAT SHOULD WE POST TODAY?")

todays = [i for i in items if i["day_offset"] == 0]

if not todays:
    st.info("No content is scheduled for today.")

for item in todays:
    with st.container(border=True):
        left, right = st.columns([4, 1])
        with left:
            st.markdown(
                f'<div class="card-title">{item["title"]}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="card-sub">{item["platform"]} · {item["format"]} · '
                f'{item["time"]}</div>',
                unsafe_allow_html=True,
            )
            st.write(item["caption"])
            st.caption(
                f'Assigned to: {item["assignee"]}  |  Deadline: today, {item["time"]}'
            )
        with right:
            st.markdown(status_pill(item["status"]), unsafe_allow_html=True)

st.write("")

# ---------- ALL CONTENT TABLE ----------
st.markdown("### 🗓️ All Content")

f1, f2, f3 = st.columns([2, 1.5, 2])
with f1:
    chosen_platforms = st.multiselect(
        "Platform", PLATFORMS, default=PLATFORMS, key="cp_platforms"
    )
with f2:
    chosen_status = st.selectbox("Status", ["All"] + STATUSES, key="cp_status")
with f3:
    search_text = st.text_input("Search title", key="cp_search")

rows = []
for item in sorted(items, key=lambda x: x["day_offset"]):
    if item["platform"] not in chosen_platforms:
        continue
    if chosen_status != "All" and item["status"] != chosen_status:
        continue
    if search_text and search_text.lower() not in item["title"].lower():
        continue
    rows.append(
        {
            "Date": item_date(item).strftime("%b %d, %Y"),
            "Time": item["time"],
            "Title": item["title"],
            "Platform": item["platform"],
            "Format": item["format"],
            "Assigned To": item["assignee"],
            "Status": item["status"],
        }
    )

if rows:
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
else:
    st.warning("No content matches the selected filters.")

    st.write("")

# ---------- MANAGE CONTENT ----------
st.markdown("### ✏️ Manage Content")

if not items:
    st.info("There is no content to manage yet.")
else:
    options = {f'#{i["id"]} · {i["title"]}': i["id"] for i in items}

    with st.container(border=True):
        m1, m2 = st.columns([3, 1.5])
        with m1:
            selected_label = st.selectbox(
                "Select content", list(options.keys()), key="manage_select"
            )
        selected_id = options[selected_label]
        selected_item = next(i for i in items if i["id"] == selected_id)

        with m2:
            new_state = st.selectbox(
                "New status",
                STATUSES,
                index=STATUSES.index(selected_item["status"]),
                key=f"manage_status_{selected_id}",
            )

        st.caption(
            f'Current status: {selected_item["status"]}  |  '
            f'{selected_item["platform"]} · {selected_item["format"]}  |  '
            f'Assigned to: {selected_item["assignee"]}'
        )

        b1, b2, _ = st.columns([1, 1, 4])
        with b1:
            if st.button("Update status", key="btn_update"):
                selected_item["status"] = new_state
                st.toast(f'Status updated to "{new_state}".')
                st.rerun()
        with b2:
            if st.button("Delete", key="btn_delete"):
                st.session_state.content_items = [
                    i for i in items if i["id"] != selected_id
                ]
                st.toast("Content deleted.")
                st.rerun()