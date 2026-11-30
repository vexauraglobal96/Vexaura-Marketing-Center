import json

from ai.gemini_engine import generate_text

COMPETITOR_SYSTEM_PROMPT = (
    "You are a senior competitive marketing strategist working for a digital "
    "marketing platform. You explain competitor insights to a business owner in "
    "clear, professional English. Use ONLY the sample data provided. All "
    "competitors and numbers are fictional sample data, so never claim they are "
    "real or that any real competitor data was collected. Always refer to the "
    "actual numbers, and never mention companies, platforms or metrics that "
    "were not provided."
)

FOCUS_OPTIONS = {
    "Content opportunities": (
        "Identify 5 specific content opportunities where Your Brand can win "
        "against these competitors. Explain the reason for each."
    ),
    "Differentiation strategy": (
        "Recommend a clear differentiation strategy for Your Brand. Include a "
        "positioning statement and 4 concrete ways to stand apart."
    ),
    "Social media improvements": (
        "Recommend 5 prioritized social media improvements for Your Brand "
        "based on how it compares with the competitors."
    ),
    "Marketing gaps": (
        "Identify the biggest marketing gaps in this competitor group that Your "
        "Brand can fill, and how to act on each gap."
    ),
}


def analyze_competitors(data, selected_names, focus):
    selected = [c for c in data["competitors"] if c["name"] in selected_names]
    payload = {"your_brand": data["your_brand"], "competitors": selected}
    prompt = (
        f"{FOCUS_OPTIONS[focus]}\n\n"
        f"Sample data (fictional):\n{json.dumps(payload, indent=2)}\n\n"
        "Use short bold headings and bullet points. Keep the whole answer "
        "under 300 words."
    )
    return generate_text(prompt, COMPETITOR_SYSTEM_PROMPT)


def fallback_competitors(focus):
    return (
        f"**Demo response for: {focus}** (shown because the live AI is unavailable)\n\n"
        "- Competitors with large audiences show low engagement, so community-focused content is an opening.\n"
        "- Educational content earns the highest engagement in this group.\n"
        "- Few competitors combine short video with useful business tips.\n"
        "- Replying quickly to comments can set Your Brand apart."
    )