import streamlit as st

from utils.data_loader import load_json


def _clamp(value, low=0, high=100):
    return max(low, min(high, value))


def _tasks():
    return st.session_state.get("tasks") or load_json("tasks.json")


def _leads():
    return st.session_state.get("leads") or load_json("leads.json")


def _campaigns():
    return st.session_state.get("campaigns") or load_json("campaigns.json")


def _content():
    return st.session_state.get("content_items") or load_json("content_calendar.json")


def _is_overdue(task):
    return task["status"] != "Completed" and (
        task["day_offset"] < 0 or task["status"] == "Overdue"
    )


def health_scores():
    """Returns (overall_score, list_of_parts). Every rule is simple and visible."""
    overview = load_json("overview_metrics.json")["last_30_days"]
    visitors_delta = overview["visitors_delta"]
    website = _clamp(50 + visitors_delta * 2.5)

    social = load_json("social_analytics.json")["platforms"]
    changes = [info["metrics"]["engagement_rate"][1] for info in social.values()]
    avg_change = sum(changes) / len(changes)
    social_score = _clamp(70 + avg_change * 4)

    seo = int(load_json("seo_data.json")["kpis"]["health_score"][0].split("/")[0])

    ads = load_json("ads_data.json")["platforms"]
    spend = sum(p["spend"] for p in ads.values())
    revenue = sum(p["revenue"] for p in ads.values())
    roas = revenue / spend if spend else 0
    ads_score = _clamp(roas / 4 * 100)

    leads = _leads()
    converted = sum(1 for lead in leads if lead["status"] == "Converted")
    conversion_rate = converted / len(leads) * 100 if leads else 0
    leads_score = _clamp(conversion_rate * 3)

    tasks = _tasks()
    overdue = sum(1 for t in tasks if _is_overdue(t))
    team_score = _clamp(100 - (overdue / len(tasks)) * 200) if tasks else 100

    direction = "up" if visitors_delta >= 0 else "down"
    parts = [
        {
            "name": "Website growth",
            "score": round(website),
            "why": f"Visitors are {direction} {abs(visitors_delta)}% over the last 30 days.",
        },
        {
            "name": "Social media",
            "score": round(social_score),
            "why": f"Engagement changed by {avg_change:+.1f}% on average across platforms.",
        },
        {
            "name": "Search visibility (SEO)",
            "score": seo,
            "why": f"The SEO health score is {seo} out of 100.",
        },
        {
            "name": "Advertising",
            "score": round(ads_score),
            "why": f"Ads return ${roas:.2f} for every $1 spent.",
        },
        {
            "name": "Lead conversion",
            "score": round(leads_score),
            "why": f"{conversion_rate:.0f}% of the leads in your pipeline became customers.",
        },
        {
            "name": "Team productivity",
            "score": round(team_score),
            "why": f"{overdue} of {len(tasks)} tasks are overdue.",
        },
    ]
    overall = round(sum(p["score"] for p in parts) / len(parts))
    return overall, parts


def health_label(score):
    if score >= 80:
        return "Excellent", "#34D399"
    if score >= 65:
        return "Good", "#22D3EE"
    if score >= 50:
        return "Needs attention", "#F59E0B"
    return "At risk", "#F43F5E"


def pending_approvals():
    items = []
    for c in _content():
        if c["status"] == "In Review":
            items.append(f'Content waiting for approval: "{c["title"]}" on {c["platform"]}')
    for t in _tasks():
        if t["category"] == "Client Approvals" and t["status"] != "Completed":
            items.append(f'Client approval needed: {t["title"]}')
    return items


def attention_items():
    items = []

    seo = load_json("seo_data.json")
    for issue in seo["issues"]:
        if issue["severity"] == "Critical":
            items.append(
                {
                    "level": "critical",
                    "title": issue["issue"],
                    "detail": (
                        f'This SEO problem affects {issue["pages_affected"]} pages and can '
                        "hurt your visibility in search. Decision: approve time to fix it this week."
                    ),
                }
            )

    ads = load_json("ads_data.json")
    for alert in ads["alerts"]:
        if alert["level"] in ("critical", "warning"):
            items.append(
                {
                    "level": alert["level"],
                    "title": "Advertising alert",
                    "detail": alert["message"],
                }
            )

    for task in _tasks():
        if _is_overdue(task):
            late = abs(task["day_offset"]) if task["day_offset"] < 0 else 0
            items.append(
                {
                    "level": "warning",
                    "title": f'Overdue task: {task["title"]}',
                    "detail": f'Assigned to {task["assignee"]}. It is {late} day(s) late.',
                }
            )

    social = load_json("social_analytics.json")["platforms"]
    for name, info in social.items():
        value, change = info["metrics"]["engagement_rate"]
        if change <= -3:
            items.append(
                {
                    "level": "warning",
                    "title": f"{name} engagement is falling",
                    "detail": f"Engagement on {name} is {value}%, down {abs(change)}% from the previous period.",
                }
            )

    for text in pending_approvals():
        items.append({"level": "info", "title": "Waiting for your approval", "detail": text})

    order = {"critical": 0, "warning": 1, "info": 2}
    return sorted(items, key=lambda item: order[item["level"]])


def owner_kpis(attention):
    overview = load_json("overview_metrics.json")["last_30_days"]

    ads = load_json("ads_data.json")["platforms"]
    ad_spend = sum(p["spend"] for p in ads.values())

    campaigns = _campaigns()
    camp_spend = sum(c["spend"] for c in campaigns)
    camp_revenue = sum(c["revenue"] for c in campaigns)
    roi = (camp_revenue - camp_spend) / camp_spend * 100 if camp_spend else 0
    active = sum(1 for c in campaigns if c["status"] == "Active")

    tasks = _tasks()
    completed = sum(1 for t in tasks if t["status"] == "Completed")
    completion = completed / len(tasks) * 100 if tasks else 0

    approvals = len(pending_approvals())
    problems = sum(1 for item in attention if item["level"] == "critical")

    return [
        ("Website Growth", f'{overview["visitors_delta"]:+d}%', f'{overview["visitors"]:,} visitors in 30 days'),
        ("Social Media Growth", f'{overview["reach_delta"]:+d}%', f'{overview["reach"]:,} people reached'),
        ("Total Leads", f'{overview["leads"]:,}', f'{overview["leads_delta"]:+d}% vs previous period'),
        ("Marketing Expenses", f"${ad_spend:,.0f}", "Ad spend, last 30 days"),
        ("Campaign Results", f"{roi:,.0f}% ROI", f"{active} active campaign(s)"),
        ("Team Productivity", f"{completion:.0f}%", f"{completed} of {len(tasks)} tasks completed"),
        ("Pending Approvals", f"{approvals}", "Waiting for your decision"),
        ("Major Problems", f"{problems}", "Critical items to fix"),
    ]