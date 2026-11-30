import math
from datetime import date, timedelta

import streamlit as st

from utils.data_loader import load_json

from utils.owner_metrics import pending_approvals

PERIODS = {
    "Today": ("today", 1),
    "Last 7 Days": ("last_7_days", 7),
    "Last 30 Days": ("last_30_days", 30),
    "Last 90 Days": ("last_90_days", 90),
}
CUSTOM = "Custom Date Range"

# Ratios taken from the Website Analytics demo data (30 days)
PAGE_VIEWS_PER_VISITOR = 152800 / 48230
SESSIONS_PER_VISITOR = 61900 / 48230

AD_SPEND_DELTA = {
    "today": 2,
    "last_7_days": 4,
    "last_30_days": 6,
    "last_90_days": 8,
}


def _spread(total, count, phase=0.0):
    """Splits a total into 'count' smooth, repeatable values (no randomness)."""
    weights = [1 + 0.18 * math.sin(i * 0.9 + phase) + 0.004 * i for i in range(count)]
    scale = total / sum(weights)
    return [round(w * scale) for w in weights]


def _hour_label(hour):
    suffix = "AM" if hour < 12 else "PM"
    return f"{hour % 12 or 12} {suffix}"


def _delta_text(value, decimals=0):
    return f"{value:+.{decimals}f}%"


def get_period(choice, start=None, end=None):
    metrics = load_json("overview_metrics.json")
    today = date.today()

    if choice == CUSTOM:
        end = end or today
        start = start or (end - timedelta(days=29))
        if start > end:
            start, end = end, start
        days = max(1, min((end - start).days + 1, 365))
        base = metrics["last_30_days"]
        scale = days / 30
        data = dict(base)
        data["visitors"] = round(base["visitors"] * scale)
        data["reach"] = round(base["reach"] * scale)
        data["leads"] = round(base["leads"] * scale)
        key = "last_30_days"
        label = f"{start:%b %d, %Y} to {end:%b %d, %Y}"
    else:
        key, days = PERIODS[choice]
        data = dict(metrics[key])
        end = today
        start = today - timedelta(days=days - 1)
        label = choice

    # Followers come from the Social Analytics demo data
    social = load_json("social_analytics.json")["platforms"]
    total_followers = sum(i["metrics"]["followers"][0] for i in social.values())
    weighted = sum(
        i["metrics"]["followers"][0] * i["metrics"]["followers"][1] for i in social.values()
    )
    follower_growth = weighted / total_followers * days / 30

    visitors = data["visitors"]
    page_views = round(visitors * PAGE_VIEWS_PER_VISITOR)
    leads = data["leads"]
    conversion = leads / visitors * 100 if visitors else 0
    conversion_delta = (
        (1 + data["leads_delta"] / 100) / (1 + data["visitors_delta"] / 100) - 1
    ) * 100

    # Ad spend comes from the Advertising demo data (30 day total)
    ads = load_json("ads_data.json")["platforms"]
    ad_spend = sum(p["spend"] for p in ads.values()) * days / 30

    kpis = [
        ("Website Visitors", f"{visitors:,}", _delta_text(data["visitors_delta"]), data["visitors_delta"] >= 0),
        ("Total Page Views", f"{page_views:,}", _delta_text(data["visitors_delta"] + 3), True),
        ("Social Media Reach", f'{data["reach"]:,}', _delta_text(data["reach_delta"]), data["reach_delta"] >= 0),
        ("Total Followers", f"{total_followers:,}", _delta_text(follower_growth, 1), follower_growth >= 0),
        ("Engagement Rate", f'{data["engagement"]}%', _delta_text(data["engagement_delta"]), data["engagement_delta"] >= 0),
        ("Leads Generated", f"{leads:,}", _delta_text(data["leads_delta"]), data["leads_delta"] >= 0),
        ("Marketing Conversion Rate", f"{conversion:.2f}%", _delta_text(conversion_delta, 1), conversion_delta >= 0),
        ("Advertising Spend", f"${ad_spend:,.0f}", _delta_text(AD_SPEND_DELTA[key]), False),
    ]

    # Chart data
    hourly = days == 1
    count = 24 if hourly else days
    if hourly:
        labels = [_hour_label(h) for h in range(24)]
    else:
        labels = [
            (end - timedelta(days=count - 1 - i)).strftime("%b %d") for i in range(count)
        ]

    visitors_series = _spread(visitors, count)
    sessions_series = [round(v * SESSIONS_PER_VISITOR) for v in visitors_series]
    leads_series = _spread(leads, count, phase=1.3)

    pipeline = st.session_state.get("leads") or load_json("leads.json")
    converted_count = sum(1 for lead in pipeline if lead["status"] == "Converted")
    ratio = converted_count / len(pipeline) if pipeline else 0
    converted_series = [round(v * ratio) for v in leads_series]

    start_followers = total_followers / (1 + follower_growth / 100)
    followers_series = [
        round(start_followers + (total_followers - start_followers) * (i + 1) / count)
        for i in range(count)
    ]

    platforms = {
        name: {
            "Reach": round(info["metrics"]["reach"][0] * days / 30),
            "Followers": info["metrics"]["followers"][0],
            "Engagement rate (%)": info["metrics"]["engagement_rate"][0],
        }
        for name, info in social.items()
    }

    return {
        "label": label,
        "days": days,
        "kpis": kpis,
        "labels": labels,
        "visitors": visitors_series,
        "sessions": sessions_series,
        "followers": followers_series,
        "leads": leads_series,
        "converted": converted_series,
        "traffic_sources": load_json("website_analytics.json")["traffic_sources"],
        "platforms": platforms,
    }



def _tasks():
    return st.session_state.get("tasks") or load_json("tasks.json")


def _content():
    return st.session_state.get("content_items") or load_json("content_calendar.json")


def _is_overdue(task):
    return task["status"] != "Completed" and (
        task["day_offset"] < 0 or task["status"] == "Overdue"
    )


def _when(offset):
    if offset == 0:
        return "Today"
    if offset == -1:
        return "Yesterday"
    return f"{abs(offset)} days ago"


def todays_content():
    return [c for c in _content() if c["day_offset"] == 0]


def recent_activities(limit=6):
    today = date.today()
    events = []

    for c in _content():
        if c["status"] == "Published" and c["day_offset"] <= 0:
            events.append((c["day_offset"], "📣", f'Published on {c["platform"]}: {c["title"]}'))

    for t in _tasks():
        if t["status"] == "Completed" and t["day_offset"] <= 0:
            events.append((t["day_offset"], "✅", f'Task completed: {t["title"]} ({t["assignee"]})'))

    campaigns = st.session_state.get("campaigns") or load_json("campaigns.json")
    for c in campaigns:
        offset = (date.fromisoformat(c["start"]) - today).days
        if offset <= 0 and c["status"] in ("Active", "Completed"):
            events.append((offset, "🎯", f'Campaign launched: {c["name"]}'))

    leads = st.session_state.get("leads") or load_json("leads.json")
    for lead in leads:
        if lead["status"] == "Converted" and lead["day_offset"] <= 0:
            events.append(
                (lead["day_offset"], "🟢", f'Lead converted: {lead["name"]} ({lead["business"]})')
            )

    events.sort(key=lambda e: e[0], reverse=True)
    return [(icon, text, _when(offset)) for offset, icon, text in events[:limit]]


def pending_task_list(limit=5):
    items = [t for t in _tasks() if t["status"] != "Completed" and not _is_overdue(t)]
    items.sort(key=lambda t: t["day_offset"])
    return len(items), items[:limit]


def overdue_task_list():
    items = [t for t in _tasks() if _is_overdue(t)]
    items.sort(key=lambda t: t["day_offset"])
    return items


def rule_insights(period):
    """Simple insights built from the data, with no AI needed."""
    insights = []
    kpis = {k[0]: k for k in period["kpis"]}

    visitors = kpis["Website Visitors"]
    insights.append(f"Your website had {visitors[1]} visitors ({visitors[2]} vs the previous period).")

    leads = kpis["Leads Generated"]
    insights.append(f"Your marketing generated {leads[1]} leads ({leads[2]} vs the previous period).")

    social = load_json("social_analytics.json")["platforms"]
    weakest = min(social.items(), key=lambda kv: kv[1]["metrics"]["engagement_rate"][1])
    name, info = weakest
    value, change = info["metrics"]["engagement_rate"]
    if change < 0:
        insights.append(f"{name} engagement decreased by {abs(change)}% and is now {value}%.")

    fastest = max(social.items(), key=lambda kv: kv[1]["metrics"]["followers"][1])
    insights.append(
        f"{fastest[0]} is your fastest-growing channel "
        f"({fastest[1]['metrics']['followers'][1]:+.1f}% followers)."
    )

    seo = load_json("seo_data.json")
    critical = sum(1 for i in seo["issues"] if i["severity"] == "Critical")
    if critical:
        insights.append(f"{critical} important SEO issues require attention.")

    approvals = len(pending_approvals())
    if approvals:
        insights.append(f"{approvals} item(s) are waiting for approval.")

    overdue = len(overdue_task_list())
    if overdue:
        insights.append(f"{overdue} task(s) are overdue.")

    return insights