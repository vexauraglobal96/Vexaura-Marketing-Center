import json

from ai.gemini_engine import generate_text

SEO_SYSTEM_PROMPT = (
    "You are a senior SEO specialist working for a digital marketing platform. "
    "You write clear, practical advice in professional English for business "
    "owners. Use ONLY the audit data and the page text the user provides. The "
    "audit data is simulated demo data, so never claim it is real, and never "
    "mention tools, pages or metrics that were not provided. No website was "
    "crawled. Base page-level advice only on the sample the user typed."
)

TASKS = {
    "Explain SEO problems": (
        "Explain the most important SEO problems in the audit in plain language. "
        "For each, say why it matters and how to fix it. Order by severity."
    ),
    "Suggest meta descriptions": (
        "Write 3 meta description options (150 to 160 characters each) for the "
        "page described below. Make them benefit-led and include a call to action."
    ),
    "Suggest keywords": (
        "Suggest 10 relevant keywords for the page described below, grouped as "
        "primary, secondary and long-tail. Use the current keyword rankings as context."
    ),
    "Recommend content improvements": (
        "Recommend 5 concrete content improvements for the page described below "
        "to improve rankings and conversions."
    ),
    "Generate SEO titles": (
        "Write 5 SEO title options (under 60 characters each) for the page "
        "described below. Mention which one you would pick and why."
    ),
    "Recommend next actions": (
        "Create a prioritized action plan (maximum 6 steps) using the audit "
        "issues. Mark each step as High, Medium or Low priority."
    ),
}


def run_seo_task(task, audit, page_input):
    summary = {
        "seo_health_score": audit["kpis"]["health_score"][0],
        "issues": audit["issues"],
        "keyword_rankings": audit["keywords"],
    }
    prompt = (
        f"{TASKS[task]}\n\n"
        f"Audit data (simulated):\n{json.dumps(summary, indent=2)}\n\n"
        f"Sample page URL or content provided by the user:\n"
        f"{page_input.strip() or 'No page sample was provided.'}\n\n"
        "Keep the answer under 300 words and use short bold headings or bullet points."
    )
    return generate_text(prompt, SEO_SYSTEM_PROMPT)


def fallback_seo(task):
    return (
        f"**Demo response for: {task}** (shown because the live AI is unavailable)\n\n"
        "- Fix the 7 broken internal links first, since they hurt crawling and user trust.\n"
        "- Improve mobile loading speed by compressing images and enabling caching.\n"
        "- Add unique meta descriptions to the 12 pages that are missing them.\n"
        "- Add descriptive alt text to images to support accessibility and image search."
    )