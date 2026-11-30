import json

from ai.gemini_engine import generate_text

SYSTEM_PROMPT = (
    "You are a senior social media strategist working for a digital marketing "
    "platform. You analyze the performance data you are given and explain it "
    "clearly to a business owner. Use ONLY the data provided. The data is "
    "simulated demo data, so never claim it is real. Write in clear, "
    "professional English. Be specific and refer to the actual numbers."
)


def build_summary(name, info):
    metrics = {
        key: {"value": value, "change_percent": change}
        for key, (value, change) in info["metrics"].items()
    }
    return {
        "platform": name,
        "metrics": metrics,
        "followers_first_month": info["history"][0],
        "followers_last_month": info["history"][-1],
        "best_posting_time": info["best_time"],
        "best_posts": info["top_posts"],
        "underperforming_posts": info["weak_posts"],
        "audience_countries_percent": info["countries"],
        "audience_age_groups_percent": info["age_groups"],
    }


def analyze_social_platform(name, info):
    summary = build_summary(name, info)
    prompt = (
        f"Analyze the {name} performance data below.\n\n"
        f"{json.dumps(summary, indent=2)}\n\n"
        "Answer using exactly these five sections, each with a short bold "
        "heading and 2 to 4 bullet points:\n"
        "1. What is working\n"
        "2. What is not working\n"
        "3. Why engagement may be decreasing (or what is driving it)\n"
        "4. Which content formats perform best\n"
        "5. What the marketing team should improve next\n"
        "Keep the whole answer under 300 words."
    )
    return generate_text(prompt, SYSTEM_PROMPT)


def fallback_analysis(name):
    return (
        f"**Demo analysis for {name}** (shown because the live AI is unavailable)\n\n"
        "**What is working**\n"
        "- Short-form video and behind-the-scenes content earn the highest engagement.\n"
        "- Follower growth has stayed steady across the last 12 months.\n\n"
        "**What is not working**\n"
        "- Static graphics and generic announcements underperform.\n\n"
        "**What to improve next**\n"
        "- Post more video content at the best posting time.\n"
        "- Replace low-performing formats with customer stories and quick tips."
    )



WEBSITE_SYSTEM_PROMPT = (
    "You are a senior website performance and conversion analyst working for "
    "a digital marketing platform. You explain website analytics to a business "
    "owner in clear, professional English. Use ONLY the data provided. The data "
    "is simulated demo data, so never claim it is real. Always refer to the "
    "actual numbers, and never invent metrics that were not provided."
)


def analyze_website(data):
    prompt = (
        "Analyze the website analytics data below.\n\n"
        f"{json.dumps(data, indent=2)}\n\n"
        "Answer using exactly these five sections, each with a short bold "
        "heading and 2 to 4 bullet points:\n"
        "1. Traffic overview\n"
        "2. Best performing traffic sources and pages\n"
        "3. Weak pages and conversion problems\n"
        "4. Device and audience insights\n"
        "5. Recommended improvements (prioritized, most important first)\n"
        "Keep the whole answer under 320 words."
    )
    return generate_text(prompt, WEBSITE_SYSTEM_PROMPT)


def fallback_website_analysis():
    return (
        "**Demo website analysis** (shown because the live AI is unavailable)\n\n"
        "**Traffic overview**\n"
        "- Visitors and page views grew over the period, with organic search as the largest source.\n\n"
        "**Weak pages and conversion problems**\n"
        "- The homepage converts below the pricing and demo pages.\n"
        "- The blog guide has a high bounce rate.\n\n"
        "**Recommended improvements**\n"
        "- Strengthen the homepage call-to-action.\n"
        "- Add internal links and a lead form to the blog guide.\n"
        "- Optimize the mobile experience, since most visits come from mobile."
    )