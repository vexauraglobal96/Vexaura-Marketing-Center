from datetime import date

import pandas as pd
import streamlit as st

from utils.data_loader import load_json

REPORT_TYPES = [
    "Daily Marketing Report",
    "Weekly Marketing Report",
    "Monthly Marketing Report",
    "Social Media Report",
    "Website Analytics Report",
    "SEO Report",
    "Advertising Report",
    "Campaign Performance Report",
]

# Which task categories are relevant for each report (None = all tasks)
TASK_CATEGORIES = {
    "Social Media Report": [
        "Social Media Management",
        "Content Writing",
        "Graphic Design",
        "Video Editing",
    ],
    "Website Analytics Report": ["Website Updates", "SEO"],
    "SEO Report": ["SEO"],
    "Advertising Report": ["Advertising"],
    "Campaign Performance Report": [
        "Advertising",
        "Social Media Management",
        "Client Approvals",
    ],
}

SECTION_ORDER = [
    "Executive Summary",
    "Key Performance Indicators",
    "Work Completed",
    "Pending Activities",
    "Weak Areas",
    "Performance Improvements",
    "Recommendations",
    "Next Steps",
]


def _delta(value):
    return f"+{value}%" if value >= 0 else f"{value}%"


def _overview_kpis(period_key):
    m = load_json("overview_metrics.json")[period_key]
    return [
        ("Website Visitors", f'{m["visitors"]:,}', _delta(m["visitors_delta"])),
        ("Social Reach", f'{m["reach"]:,}', _delta(m["reach_delta"])),
        ("Leads Generated", f'{m["leads"]:,}', _delta(m["leads_delta"])),
        ("Engagement Rate", f'{m["engagement"]}%', _delta(m["engagement_delta"])),
    ]


def _social_kpis():
    platforms = load_json("social_analytics.json")["platforms"]
    kpis = []
    for name, info in platforms.items():
        followers, followers_change = info["metrics"]["followers"]
        engagement, engagement_change = info["metrics"]["engagement_rate"]
        kpis.append((f"{name} Followers", f"{followers:,}", _delta(followers_change)))
        kpis.append((f"{name} Engagement Rate", f"{engagement}%", _delta(engagement_change)))
    return kpis


def _website_kpis():
    kpis_data = load_json("website_analytics.json")["kpis"]
    labels = [
        ("visitors", "Website Visitors"),
        ("unique_visitors", "Unique Visitors"),
        ("page_views", "Page Views"),
        ("sessions", "Sessions"),
        ("avg_duration", "Avg. Session Duration"),
        ("bounce_rate", "Bounce Rate"),
        ("returning", "Returning Visitors"),
        ("new_visitors", "New Visitors"),
    ]
    return [(label, kpis_data[key][0], _delta(kpis_data[key][1])) for key, label in labels]


def _seo_kpis():
    seo = load_json("seo_data.json")
    labels = [
        ("health_score", "SEO Health Score"),
        ("page_speed", "Page Speed (Mobile)"),
        ("organic_traffic", "Organic Traffic"),
        ("backlinks", "Total Backlinks"),
        ("referring_domains", "Referring Domains"),
        ("top10_keywords", "Keywords in Top 10"),
    ]
    kpis = [(label, seo["kpis"][key][0], _delta(seo["kpis"][key][1])) for key, label in labels]
    critical = sum(1 for i in seo["issues"] if i["severity"] == "Critical")
    warning = sum(1 for i in seo["issues"] if i["severity"] == "Warning")
    kpis.append(("Critical SEO Issues", str(critical), "—"))
    kpis.append(("SEO Warnings", str(warning), "—"))
    return kpis


def _ads_kpis():
    platforms = load_json("ads_data.json")["platforms"]
    spend = sum(p["spend"] for p in platforms.values())
    conversions = sum(p["conversions"] for p in platforms.values())
    revenue = sum(p["revenue"] for p in platforms.values())
    kpis = [
        ("Total Ad Spend", f"${spend:,.0f}", "—"),
        ("Conversions", f"{conversions:,}", "—"),
        ("Overall ROAS", f"{revenue / spend:.2f}x" if spend else "—", "—"),
    ]
    for name, p in platforms.items():
        kpis.append((f"{name} Spend", f'${p["spend"]:,.0f}', "—"))
        roas = p["revenue"] / p["spend"] if p["spend"] else 0
        kpis.append((f"{name} ROAS", f"{roas:.2f}x", "—"))
    return kpis


def _campaign_kpis():
    campaigns = st.session_state.get("campaigns") or load_json("campaigns.json")
    spend = sum(c["spend"] for c in campaigns)
    impressions = sum(c["impressions"] for c in campaigns)
    clicks = sum(c["clicks"] for c in campaigns)
    leads = sum(c["leads"] for c in campaigns)
    conversions = sum(c["conversions"] for c in campaigns)
    revenue = sum(c["revenue"] for c in campaigns)
    active = sum(1 for c in campaigns if c["status"] == "Active")
    ctr = clicks / impressions * 100 if impressions else 0
    roi = (revenue - spend) / spend * 100 if spend else 0
    return [
        ("Total Campaigns", str(len(campaigns)), "—"),
        ("Active Campaigns", str(active), "—"),
        ("Total Spend", f"${spend:,.0f}", "—"),
        ("Impressions", f"{impressions:,}", "—"),
        ("Clicks", f"{clicks:,}", "—"),
        ("Click-Through Rate", f"{ctr:.2f}%", "—"),
        ("Leads", f"{leads:,}", "—"),
        ("Conversions", f"{conversions:,}", "—"),
        ("ROI", f"{roi:,.0f}%", "—"),
    ]


def build_report(report_type):
    builders = {
        "Daily Marketing Report": lambda: _overview_kpis("today"),
        "Weekly Marketing Report": lambda: _overview_kpis("last_7_days"),
        "Monthly Marketing Report": lambda: _overview_kpis("last_30_days"),
        "Social Media Report": _social_kpis,
        "Website Analytics Report": _website_kpis,
        "SEO Report": _seo_kpis,
        "Advertising Report": _ads_kpis,
        "Campaign Performance Report": _campaign_kpis,
    }
    kpis = builders[report_type]()

    tasks = st.session_state.get("tasks") or load_json("tasks.json")
    categories = TASK_CATEGORIES.get(report_type)
    completed = []
    pending = []
    for t in tasks:
        if categories and t["category"] not in categories:
            continue
        if t["status"] == "Completed":
            completed.append(f'{t["title"]} ({t["assignee"]})')
        else:
            overdue = t["day_offset"] < 0 or t["status"] == "Overdue"
            tag = "Overdue" if overdue else t["status"]
            pending.append(
                f'{t["title"]} ({t["assignee"]}, {t["priority"]} priority, {tag})'
            )

    return {
        "type": report_type,
        "date": date.today().strftime("%b %d, %Y"),
        "kpis": kpis,
        "completed": completed,
        "pending": pending,
    }


def to_csv(report, sections):
    rows = []

    def add(section, item, value="", change=""):
        rows.append({"Section": section, "Item": item, "Value": value, "Change": change})

    add("Executive Summary", sections.get("Executive Summary", "").replace("\n", " "))
    for label, value, change in report["kpis"]:
        add("Key Performance Indicators", label, value, change)
    for item in report["completed"]:
        add("Work Completed", item)
    for item in report["pending"]:
        add("Pending Activities", item)
    for name in ("Weak Areas", "Performance Improvements", "Recommendations", "Next Steps"):
        add(name, sections.get(name, "").replace("\n", " "))

    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")