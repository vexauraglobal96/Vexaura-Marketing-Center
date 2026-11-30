import json

from ai.gemini_engine import generate_text
from utils.data_loader import load_json

TASK_SYSTEM_PROMPT = (
    "You are a senior marketing operations manager working for a digital "
    "marketing platform. You give clear, practical advice in professional "
    "English. Use ONLY the data provided. The team and all data are fictional "
    "demo data, so never claim they are real, and never mention people, tools "
    "or metrics that were not provided."
)


def collect_signals():
    """Reads the other dashboard pages' demo data and returns plain-text signals."""
    signals = []

    seo = load_json("seo_data.json")
    for issue in seo["issues"]:
        if issue["severity"] in ("Critical", "Warning"):
            signals.append(
                f'SEO {issue["severity"]}: {issue["issue"]} '
                f'({issue["pages_affected"]} pages)'
            )

    ads = load_json("ads_data.json")
    for alert in ads["alerts"]:
        if alert["level"] in ("critical", "warning"):
            signals.append("Advertising: " + alert["message"])

    social = load_json("social_analytics.json")
    for name, info in social["platforms"].items():
        value, change = info["metrics"]["engagement_rate"]
        if change < 0:
            signals.append(
                f"Social: {name} engagement rate is {value}% "
                f"({change}% vs previous period)"
            )

    return signals


def analyze_tasks(task_rows):
    prompt = (
        "Analyze this task board.\n\n"
        f"{json.dumps(task_rows, indent=2)}\n\n"
        "Answer using exactly these four sections, each with a short bold "
        "heading and 2 to 4 bullet points:\n"
        "1. Overdue tasks and risks\n"
        "2. Workload balance across the team\n"
        "3. Top 5 priorities for the next 48 hours (ranked)\n"
        "4. Recommended actions\n"
        "Keep the whole answer under 280 words."
    )
    return generate_text(prompt, TASK_SYSTEM_PROMPT)


def fallback_task_analysis():
    return (
        "**Demo task analysis** (shown because the live AI is unavailable)\n\n"
        "**Overdue tasks and risks**\n"
        "- Two high-priority tasks are overdue and should be finished first.\n\n"
        "**Workload balance**\n"
        "- Check which team member has the most open tasks and move lower-priority work to others.\n\n"
        "**Recommended actions**\n"
        "- Finish overdue SEO and reporting tasks, then clear items waiting for review."
    )


def _parse_plan(text, categories, team, priorities):
    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        raw = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None

    plan = []
    for index, item in enumerate(raw[:6]):
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        if not title:
            continue
        category = item.get("category")
        if category not in categories:
            category = "Social Media Management"
        priority = item.get("priority")
        if priority not in priorities:
            priority = "Medium"
        assignee = item.get("assignee")
        if assignee not in team:
            assignee = team[index % len(team)]
        try:
            days = int(item.get("days_from_now", 3))
        except (TypeError, ValueError):
            days = 3
        plan.append(
            {
                "title": title,
                "category": category,
                "priority": priority,
                "assignee": assignee,
                "days_from_now": max(0, min(days, 14)),
                "description": str(item.get("description", "")).strip()
                or "Suggested by the AI action plan.",
            }
        )
    return plan or None


def generate_action_plan(task_rows, categories, team, priorities):
    """Returns (plan_list, error). One of them is always None."""
    signals = collect_signals()
    prompt = (
        "Create a practical 7-day marketing action plan.\n\n"
        "Signals from the dashboard (SEO, advertising and social media):\n"
        f"{json.dumps(signals, indent=2)}\n\n"
        "Tasks that already exist on the board (do NOT duplicate them):\n"
        f"{json.dumps(task_rows, indent=2)}\n\n"
        "Return ONLY a JSON array of exactly 5 new tasks. No explanation, no "
        "markdown. Each item must have these keys:\n"
        '"title" (short, action-oriented), '
        f'"category" (one of: {", ".join(categories)}), '
        f'"priority" (one of: {", ".join(priorities)}), '
        f'"assignee" (one of: {", ".join(team)}), '
        '"days_from_now" (integer from 0 to 14), '
        '"description" (one sentence that mentions the signal it addresses).'
    )
    text, error = generate_text(prompt, TASK_SYSTEM_PROMPT)
    if error:
        return None, error
    plan = _parse_plan(text, categories, team, priorities)
    if plan is None:
        return None, "The AI response could not be read as a task list. Please try again."
    return plan, None


def fallback_action_plan():
    return [
        {
            "title": "Re-test mobile page speed after compressing images",
            "category": "SEO",
            "priority": "High",
            "assignee": "Noah",
            "days_from_now": 2,
            "description": "Addresses the critical slow mobile loading issue in the SEO audit.",
        },
        {
            "title": "Replace Meta Brand Video Views creatives",
            "category": "Advertising",
            "priority": "High",
            "assignee": "Liam",
            "days_from_now": 2,
            "description": "Addresses the falling click-through rate and ad fatigue alerts.",
        },
        {
            "title": "Plan a community engagement series for Instagram",
            "category": "Social Media Management",
            "priority": "Medium",
            "assignee": "Olivia",
            "days_from_now": 5,
            "description": "Addresses the drop in Instagram engagement rate.",
        },
        {
            "title": "Write meta descriptions for pages missing them",
            "category": "SEO",
            "priority": "Medium",
            "assignee": "Emma",
            "days_from_now": 4,
            "description": "Addresses the missing meta descriptions warning in the SEO audit.",
        },
    ]