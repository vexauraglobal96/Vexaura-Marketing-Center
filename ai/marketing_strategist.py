import json

import streamlit as st

from ai.gemini_engine import generate_text
from utils.data_loader import load_json

STRATEGIST_SYSTEM_PROMPT = (
    "You are a senior marketing strategist working for a digital marketing "
    "platform. You advise a business owner in clear, simple, professional "
    "English. Use ONLY the dashboard data provided. The data is simulated demo "
    "data, so never claim it is real. Always refer to the actual numbers, and "
    "never invent metrics, tools or people that are not in the data. If the "
    "data cannot answer the question, say so honestly."
)


def build_context():
    """Collects demo data from every page into one dictionary."""
    context = {
        "note": "All data is simulated demo data.",
        "last_30_days_overview": load_json("overview_metrics.json")["last_30_days"],
    }

    social = load_json("social_analytics.json")["platforms"]
    context["social_media"] = {
        name: {
            "followers": info["metrics"]["followers"][0],
            "followers_change_percent": info["metrics"]["followers"][1],
            "reach": info["metrics"]["reach"][0],
            "engagement_rate_percent": info["metrics"]["engagement_rate"][0],
            "engagement_change_percent": info["metrics"]["engagement_rate"][1],
            "best_posting_time": info["best_time"],
            "best_post": info["top_posts"][0]["title"],
            "weakest_post": info["weak_posts"][0]["title"],
        }
        for name, info in social.items()
    }

    web = load_json("website_analytics.json")
    context["website"] = {
        "kpis": {k: {"value": v[0], "change_percent": v[1]} for k, v in web["kpis"].items()},
        "traffic_sources_percent": web["traffic_sources"],
        "device_percent": web["devices"],
        "landing_pages": web["landing_pages"],
    }

    seo = load_json("seo_data.json")
    context["seo"] = {
        "health_score": seo["kpis"]["health_score"][0],
        "mobile_page_speed": seo["kpis"]["page_speed"][0],
        "open_issues": [
            {
                "issue": i["issue"],
                "severity": i["severity"],
                "pages_affected": i["pages_affected"],
            }
            for i in seo["issues"]
            if i["severity"] != "Good"
        ],
        "keywords": seo["keywords"],
    }

    ads = load_json("ads_data.json")
    ad_summary = {}
    for name, p in ads["platforms"].items():
        spend = p["spend"]
        ad_summary[name] = {
            "spend_usd": spend,
            "conversions": p["conversions"],
            "roas": round(p["revenue"] / spend, 2) if spend else 0,
            "cost_per_conversion_usd": (
                round(spend / p["conversions"], 2) if p["conversions"] else 0
            ),
        }
    context["advertising"] = {
        "platforms": ad_summary,
        "alerts": [a["message"] for a in ads["alerts"]],
    }

    campaigns = st.session_state.get("campaigns") or load_json("campaigns.json")
    context["campaigns"] = [
        {
            "name": c["name"],
            "status": c["status"],
            "objective": c["objective"],
            "platform": c["platform"],
            "spend_usd": c["spend"],
            "leads": c["leads"],
            "conversions": c["conversions"],
        }
        for c in campaigns
    ]

    leads = st.session_state.get("leads") or load_json("leads.json")
    by_status = {}
    by_source = {}
    for lead in leads:
        by_status[lead["status"]] = by_status.get(lead["status"], 0) + 1
        by_source[lead["source"]] = by_source.get(lead["source"], 0) + 1
    context["leads"] = {
        "total": len(leads),
        "by_status": by_status,
        "by_source": by_source,
    }

    tasks = st.session_state.get("tasks") or load_json("tasks.json")
    context["tasks"] = {
        "total": len(tasks),
        "completed": sum(1 for t in tasks if t["status"] == "Completed"),
        "overdue": [
            t["title"]
            for t in tasks
            if t["status"] != "Completed" and (t["day_offset"] < 0 or t["status"] == "Overdue")
        ],
    }

    competitors = load_json("competitors.json")
    context["competitors_fictional"] = [
        {
            "name": c["name"],
            "followers": c["followers"],
            "posts_per_week": c["posts_per_week"],
            "engagement_rate_percent": c["engagement_rate"],
        }
        for c in competitors["competitors"]
    ]
    context["your_brand"] = competitors["your_brand"]

    return context


def ask_strategist(question, history):
    """Returns (answer, error). One of them is always None."""
    context = build_context()

    previous = ""
    for item in history[-6:]:
        role = "Business owner" if item["role"] == "user" else "Strategist"
        previous += f'{role}: {item["content"][:600]}\n'

    prompt = (
        f"Dashboard data (simulated demo data):\n{json.dumps(context, indent=2)}\n\n"
        f"Recent conversation:\n{previous or 'None'}\n\n"
        f"New question from the business owner: {question}\n\n"
        "Answer using exactly these six sections, each starting with a short "
        "bold heading, in this order:\n"
        "**Current Situation**\n"
        "**Identified Problem**\n"
        "**Recommended Solution**\n"
        "**Priority Level** (write High, Medium or Low, then one short reason)\n"
        "**Expected Business Benefit**\n"
        "**Suggested Next Action**\n\n"
        "Use short sentences and bullet points. Refer to the actual numbers. "
        "Keep the whole answer under 260 words."
    )
    return generate_text(prompt, STRATEGIST_SYSTEM_PROMPT)


def fallback_answer():
    return (
        "**Current Situation**\n"
        "Your marketing data shows growth in several channels, with a few weak spots.\n\n"
        "**Identified Problem**\n"
        "Some engagement and advertising metrics are below the best-performing channels.\n\n"
        "**Recommended Solution**\n"
        "- Repeat the content formats that perform best.\n"
        "- Move budget toward the channels with the strongest return.\n\n"
        "**Priority Level**\n"
        "Medium\n\n"
        "**Expected Business Benefit**\n"
        "More leads from the same marketing budget.\n\n"
        "**Suggested Next Action**\n"
        "Review the weakest channel this week and test one new approach.\n\n"
        "*(Demo answer shown because the live AI is unavailable.)*"
    )