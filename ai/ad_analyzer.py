import json

from ai.gemini_engine import generate_text

ADS_SYSTEM_PROMPT = (
    "You are a senior paid advertising strategist working for a digital "
    "marketing platform. You explain advertising performance to a business "
    "owner in clear, professional English. Use ONLY the data provided. The "
    "data is simulated demo data, so never claim it is real. Always refer to "
    "the actual numbers, and never mention metrics, tools or platforms that "
    "were not provided."
)


def build_summary(data):
    summary = {"period": data["period"], "platforms": {}}
    for name, p in data["platforms"].items():
        spend = p["spend"]
        impressions = p["impressions"]
        clicks = p["clicks"]
        conversions = p["conversions"]
        summary["platforms"][name] = {
            "spend_usd": spend,
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "revenue_usd": p["revenue"],
            "ctr_percent": round(clicks / impressions * 100, 2) if impressions else 0,
            "cpc_usd": round(spend / clicks, 2) if clicks else 0,
            "cpm_usd": round(spend / impressions * 1000, 2) if impressions else 0,
            "cost_per_conversion_usd": round(spend / conversions, 2) if conversions else 0,
            "roas": round(p["revenue"] / spend, 2) if spend else 0,
            "campaigns": p["campaigns"],
        }
    summary["alerts"] = data["alerts"]
    return summary


def analyze_ads(data):
    prompt = (
        "Analyze the advertising performance data below.\n\n"
        f"{json.dumps(build_summary(data), indent=2)}\n\n"
        "Answer using exactly these five sections, each with a short bold "
        "heading and 2 to 4 bullet points:\n"
        "1. Budget allocation assessment\n"
        "2. Best and weakest platform\n"
        "3. Campaigns to scale or fix\n"
        "4. Risks from the current alerts\n"
        "5. Recommended actions (prioritized, most important first)\n"
        "Keep the whole answer under 300 words."
    )
    return generate_text(prompt, ADS_SYSTEM_PROMPT)


def fallback_ads():
    return (
        "**Demo advertising recommendations** (shown because the live AI is unavailable)\n\n"
        "**Best and weakest platform**\n"
        "- Google Ads delivers the strongest return, while LinkedIn Ads has the highest cost per conversion.\n\n"
        "**Campaigns to scale or fix**\n"
        "- Scale the high-converting Google Ads search campaigns.\n"
        "- Refresh the creative for the Meta Ads Brand Video Views campaign.\n\n"
        "**Recommended actions**\n"
        "- Shift part of the LinkedIn budget toward Google Ads.\n"
        "- Rotate Meta ad creatives to reduce audience fatigue."
    )