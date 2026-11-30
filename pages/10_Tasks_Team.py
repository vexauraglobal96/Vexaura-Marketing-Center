import copy
from datetime import date, timedelta

import pandas as pd

import streamlit as st

from ai.task_assistant import (
    analyze_tasks,
    fallback_action_plan,
    fallback_task_analysis,
    generate_action_plan,
)
from components.charts import platform_comparison_chart
from utils.data_loader import load_json

CATEGORIES = [
    "Graphic Design",
    "Social Media Management",
    "Video Editing",
    "Content Writing",
    "SEO",
    "Website Updates",
    "Advertising",
    "Marketing Reports",
    "Client Approvals",
]
STATUSES = ["To Do", "In Progress", "In Review", "Completed", "Overdue"]
BOARD_ORDER = ["To Do", "In Progress", "In Review", "Overdue", "Completed"]
STATUS_ICON = {
    "To Do": "⚪",
    "In Progress": "🔵",
    "In Review": "🟣",
    "Overdue": "🔴",
    "Completed": "🟢",
}
PRIORITIES = ["High", "Medium", "Low"]
PRIORITY_ICON = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
TEAM = ["Liam", "Emma", "Noah", "Olivia"]

if "tasks" not in st.session_state:
    st.session_state.tasks = copy.deepcopy(load_json("tasks.json"))

tasks = st.session_state.tasks
today = date.today()


def due_date(task):
    return today + timedelta(days=task["day_offset"])


def effective_status(task):
    if task["status"] == "Completed":
        return "Completed"
    if task["status"] == "Overdue" or task["day_offset"] < 0:
        return "Overdue"
    return task["status"]


def stat_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="hero-title">Tasks & Team</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Plan work, track progress and balance your team workload. '
    "All task data shown here is fictional.</p>",
    unsafe_allow_html=True,
)

# ---------- CREATE TASK ----------
with st.expander("➕ Create New Task", expanded=False):
    with st.form("create_task_form", clear_on_submit=True):
        new_title = st.text_input("Task title")
        c1, c2, c3 = st.columns(3)
        with c1:
            new_category = st.selectbox("Category", CATEGORIES)
        with c2:
            new_assignee = st.selectbox("Assign to", TEAM)
        with c3:
            new_priority = st.selectbox("Priority", PRIORITIES, index=1)
        d1, d2 = st.columns([1, 2])
        with d1:
            new_deadline = st.date_input("Deadline", value=today + timedelta(days=3))
        with d2:
            new_description = st.text_area("Description", height=80)
        created = st.form_submit_button("Create task")

    if created:
        if not new_title.strip():
            st.error("Please enter a task title.")
        else:
            next_id = max([t["id"] for t in tasks], default=0) + 1
            tasks.append(
                {
                    "id": next_id,
                    "title": new_title.strip(),
                    "category": new_category,
                    "status": "To Do",
                    "priority": new_priority,
                    "assignee": new_assignee,
                    "day_offset": (new_deadline - today).days,
                    "progress": 0,
                    "description": new_description.strip() or "No description yet.",
                }
            )
            st.success(f'Task "{new_title.strip()}" was created.')

st.write("")

# ---------- SUMMARY CARDS ----------
total = len(tasks)
by_status = {s: 0 for s in BOARD_ORDER}
for t in tasks:
    by_status[effective_status(t)] += 1
pending = by_status["To Do"] + by_status["In Progress"] + by_status["In Review"]
completion = by_status["Completed"] / total * 100 if total else 0

cards = st.columns(5)
with cards[0]:
    stat_card("Total Tasks", f"{total}")
with cards[1]:
    stat_card("Pending", f"{pending}")
with cards[2]:
    stat_card("Overdue", f'{by_status["Overdue"]}')
with cards[3]:
    stat_card("Completed", f'{by_status["Completed"]}')
with cards[4]:
    stat_card("Completion Rate", f"{completion:.0f}%")

st.write("")

# ---------- KANBAN BOARD ----------
st.markdown("### 🗂️ Task Board")

board = st.columns(5)
for col, status in zip(board, BOARD_ORDER):
    with col:
        members = [t for t in tasks if effective_status(t) == status]
        st.markdown(
            f'<div class="card-title">{STATUS_ICON[status]} {status} ({len(members)})</div>',
            unsafe_allow_html=True,
        )
        if not members:
            st.caption("No tasks")
        for t in sorted(members, key=lambda x: x["day_offset"]):
            with st.container(border=True):
                st.markdown(f'**{t["title"]}**')
                st.caption(f'{PRIORITY_ICON[t["priority"]]} {t["priority"]} · {t["category"]}')
                st.caption(f'👤 {t["assignee"]} · Due {due_date(t):%b %d}')
                st.progress(t["progress"] / 100)

st.write("")

# ---------- WORKLOAD + ATTENTION ----------
left, right = st.columns([1.3, 1])

with left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Team Workload</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Open tasks per team member</div>', unsafe_allow_html=True)
        open_counts = [
            sum(1 for t in tasks if t["assignee"] == m and effective_status(t) != "Completed")
            for m in TEAM
        ]
        st.plotly_chart(
            platform_comparison_chart(TEAM, open_counts, "Open tasks"),
            width="stretch",
            config={"displayModeBar": False},
            key="team_workload",
        )

with right:
    with st.container(border=True):
        st.markdown('<div class="card-title">🔴 Needs Attention</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Overdue tasks</div>', unsafe_allow_html=True)
        overdue = [t for t in tasks if effective_status(t) == "Overdue"]
        if not overdue:
            st.success("No overdue tasks. Great work!")
        for t in sorted(overdue, key=lambda x: x["day_offset"]):
            days_late = abs(t["day_offset"]) if t["day_offset"] < 0 else 0
            st.markdown(f'**{t["title"]}**')
            st.caption(f'{t["assignee"]} · {PRIORITY_ICON[t["priority"]]} {t["priority"]} · {days_late} day(s) late')

st.write("")

# ---------- TASK LIST ----------
st.markdown("### 📋 All Tasks")

f1, f2, f3, f4 = st.columns(4)
with f1:
    category_filter = st.selectbox("Category", ["All"] + CATEGORIES, key="task_category_filter")
with f2:
    assignee_filter = st.selectbox("Assigned to", ["All"] + TEAM, key="task_assignee_filter")
with f3:
    priority_filter = st.selectbox("Priority", ["All"] + PRIORITIES, key="task_priority_filter")
with f4:
    status_filter = st.selectbox("Status", ["All"] + BOARD_ORDER, key="task_status_filter")

search_text = st.text_input("Search tasks", key="task_search")

rows = []
for t in sorted(tasks, key=lambda x: x["day_offset"]):
    status = effective_status(t)
    if category_filter != "All" and t["category"] != category_filter:
        continue
    if assignee_filter != "All" and t["assignee"] != assignee_filter:
        continue
    if priority_filter != "All" and t["priority"] != priority_filter:
        continue
    if status_filter != "All" and status != status_filter:
        continue
    if search_text and search_text.lower() not in t["title"].lower():
        continue
    rows.append(
        {
            "Task": t["title"],
            "Category": t["category"],
            "Assigned To": t["assignee"],
            "Priority": f'{PRIORITY_ICON[t["priority"]]} {t["priority"]}',
            "Deadline": due_date(t).strftime("%b %d, %Y"),
            "Status": f"{STATUS_ICON[status]} {status}",
            "Progress": f'{t["progress"]}%',
        }
    )

if rows:
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
else:
    st.warning("No tasks match the selected filters.")

st.write("")

# ---------- EDIT / DELETE ----------
st.markdown("### ✏️ Edit or Delete a Task")

if not tasks:
    st.info("There are no tasks to manage yet.")
else:
    options = {f'#{t["id"]} · {t["title"]}': t["id"] for t in tasks}
    chosen_label = st.selectbox("Select task", list(options.keys()), key="task_select")
    tid = options[chosen_label]
    task = next(t for t in tasks if t["id"] == tid)

    with st.form(f"edit_task_form_{tid}"):
        e1, e2, e3 = st.columns(3)
        with e1:
            edit_status = st.selectbox(
                "Status",
                STATUSES,
                index=STATUSES.index(task["status"]),
                key=f"et_status_{tid}",
            )
        with e2:
            edit_priority = st.selectbox(
                "Priority",
                PRIORITIES,
                index=PRIORITIES.index(task["priority"]),
                key=f"et_priority_{tid}",
            )
        with e3:
            edit_assignee = st.selectbox(
                "Assigned to",
                TEAM,
                index=TEAM.index(task["assignee"]) if task["assignee"] in TEAM else 0,
                key=f"et_assignee_{tid}",
            )

        g1, g2 = st.columns(2)
        with g1:
            edit_deadline = st.date_input(
                "Deadline", value=due_date(task), key=f"et_deadline_{tid}"
            )
        with g2:
            edit_progress = st.slider(
                "Progress (%)", 0, 100, int(task["progress"]), key=f"et_progress_{tid}"
            )

        edit_description = st.text_area(
            "Description", value=task["description"], height=80, key=f"et_desc_{tid}"
        )
        saved = st.form_submit_button("Save changes")

    if saved:
        task["status"] = edit_status
        task["priority"] = edit_priority
        task["assignee"] = edit_assignee
        task["day_offset"] = (edit_deadline - today).days
        task["progress"] = 100 if edit_status == "Completed" else edit_progress
        task["description"] = edit_description.strip() or "No description yet."
        st.toast(f'Task "{task["title"]}" was updated.')
        st.rerun()

    if st.button("Delete this task", key=f"task_delete_{tid}"):
        st.session_state.tasks = [t for t in tasks if t["id"] != tid]
        st.toast("Task deleted.")
        st.rerun()

        st.write("")


def ai_task_rows():
    return [
        {
            "title": t["title"],
            "category": t["category"],
            "assignee": t["assignee"],
            "priority": t["priority"],
            "status": effective_status(t),
            "deadline": due_date(t).strftime("%b %d"),
            "days_until_deadline": t["day_offset"],
            "progress_percent": t["progress"],
        }
        for t in tasks
    ]


# ---------- AI TASK ASSISTANT ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🤖 AI Task Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Finds overdue work, workload problems and what to do first.</div>',
        unsafe_allow_html=True,
    )

    assistant_label = "Re-run analysis" if "ai_tasks" in st.session_state else "Analyze my tasks"
    if st.button(assistant_label, key="ai_tasks_btn"):
        with st.spinner("Analyzing your task board..."):
            text, error = analyze_tasks(ai_task_rows())
        if error:
            st.session_state["ai_tasks"] = {"text": fallback_task_analysis(), "error": error}
        else:
            st.session_state["ai_tasks"] = {"text": text, "error": None}

    if "ai_tasks" in st.session_state:
        result = st.session_state["ai_tasks"]
        if result["error"]:
            st.warning("Live AI is unavailable right now, so a demo response is shown instead.")
            st.caption(result["error"])
        st.markdown(result["text"])

st.write("")

# ---------- AI ACTION PLAN ----------
with st.container(border=True):
    st.markdown('<div class="card-title">🧠 AI Action Plan</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-sub">Gemini reads your SEO, advertising and social media signals '
        "together with your task board, then suggests new tasks. Tick the ones you want "
        "and add them to the board.</div>",
        unsafe_allow_html=True,
    )

    if st.button("Generate 7-day action plan", key="ai_plan_btn"):
        with st.spinner("Reading signals from across the dashboard..."):
            plan, error = generate_action_plan(ai_task_rows(), CATEGORIES, TEAM, PRIORITIES)
        for i in range(10):
            st.session_state.pop(f"plan_pick_{i}", None)
        if plan:
            st.session_state["ai_plan"] = {"items": plan, "error": None}
        else:
            st.session_state["ai_plan"] = {"items": fallback_action_plan(), "error": error}

    if "ai_plan" in st.session_state:
        plan_result = st.session_state["ai_plan"]
        if plan_result["error"]:
            st.warning("Live AI is unavailable right now, so a demo plan is shown instead.")
            st.caption(plan_result["error"])

        for i, item in enumerate(plan_result["items"]):
            c1, c2 = st.columns([0.06, 0.94])
            with c1:
                st.checkbox(
                    "Select",
                    value=True,
                    key=f"plan_pick_{i}",
                    label_visibility="collapsed",
                )
            with c2:
                st.markdown(f'**{item["title"]}**')
                st.caption(
                    f'{PRIORITY_ICON[item["priority"]]} {item["priority"]} · '
                    f'{item["category"]} · 👤 {item["assignee"]} · '
                    f'Due in {item["days_from_now"]} day(s)'
                )
                st.caption(item["description"])

        if st.button("Add selected tasks to the board", key="ai_plan_add"):
            added = 0
            for i, item in enumerate(plan_result["items"]):
                if st.session_state.get(f"plan_pick_{i}", True):
                    next_id = max([t["id"] for t in tasks], default=0) + 1
                    tasks.append(
                        {
                            "id": next_id,
                            "title": item["title"],
                            "category": item["category"],
                            "status": "To Do",
                            "priority": item["priority"],
                            "assignee": item["assignee"],
                            "day_offset": item["days_from_now"],
                            "progress": 0,
                            "description": item["description"],
                        }
                    )
                    added += 1
            if added == 0:
                st.warning("Please tick at least one task to add.")
            else:
                st.session_state.pop("ai_plan", None)
                for i in range(10):
                    st.session_state.pop(f"plan_pick_{i}", None)
                st.toast(f"{added} task(s) added to the board.")
                st.rerun()