import json

from ai.gemini_engine import generate_text

ADVISOR_SYSTEM_PROMPT = (
    "You are a trusted business marketing advisor speaking to a business owner "
    "who has no marketing background. Use simple, friendly, professional "
    "English and short sentences. Avoid jargon. If you must use a term such as "
    "ROAS or engagement rate, explain it in plain words. Use ONLY the data "
    "provided. The data is simulated demo data, so never claim it is real, and "
    "never invent numbers."
)


def generate_owner_summary(overall, parts, kpis, items):
    """Returns (text, error). One of them is always None."""
    payload = {
        "overall_marketing_health_score": overall,
        "score_breakdown": [
            {"area": p["name"], "score": p["score"], "reason": p["why"]} for p in parts
        ],
        "key_numbers": [
            {"name": label, "value": value, "note": note} for label, value, note in kpis
        ],
        "things_needing_attention": [
            {"level": i["level"], "title": i["title"], "detail": i["detail"]}
            for i in items[:12]
        ],
    }
    prompt = (
        f"Marketing data for the last 30 days (simulated):\n{json.dumps(payload, indent=2)}\n\n"
        "Write a monthly marketing summary for the business owner using exactly "
        "these four sections, each with a short bold heading:\n"
        "**This month in short** (3 to 4 sentences)\n"
        "**Good news** (2 to 3 bullet points)\n"
        "**What needs your attention** (2 to 4 bullet points)\n"
        "**Decisions I recommend** (up to 3 bullet points, each a clear decision "
        "the owner can make)\n"
        "Refer to the actual numbers. Keep the whole answer under 260 words."
    )
    return generate_text(prompt, ADVISOR_SYSTEM_PROMPT)


def fallback_owner_summary():
    return (
        "**This month in short**\n"
        "Your marketing is growing overall, with a few problems that need your attention. "
        "(Demo text shown because the live AI is unavailable.)\n\n"
        "**Good news**\n"
        "- Website visitors and leads grew compared with the previous period.\n\n"
        "**What needs your attention**\n"
        "- Some tasks are overdue and a few approvals are waiting for you.\n\n"
        "**Decisions I recommend**\n"
        "- Approve the pending content and ask the team to finish the overdue tasks."
    )




def generate_overview_insights(period_label, kpis, base_insights):
    """Returns (text, error). One of them is always None."""
    payload = {
        "period": period_label,
        "key_numbers": [
            {"name": label, "value": value, "change": change}
            for label, value, change, _positive in kpis
        ],
        "observations": base_insights,
    }
    prompt = (
        f"Marketing data (simulated):\n{json.dumps(payload, indent=2)}\n\n"
        "Write exactly 4 short insights for a business owner as bullet points. "
        "Each bullet starts with a bold headline of 3 to 5 words, followed by "
        "1 to 2 plain-English sentences that mention the actual numbers. "
        "Keep the whole answer under 140 words."
    )
    return generate_text(prompt, ADVISOR_SYSTEM_PROMPT)