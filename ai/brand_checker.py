import json

from ai.gemini_engine import generate_text
from utils.data_loader import load_json

BRAND_SYSTEM_PROMPT = (
    "You are a brand voice editor for a digital marketing company. You review "
    "marketing copy against the brand guidelines you are given and explain "
    "your feedback in clear, professional English. Use ONLY the guidelines "
    "provided. Be specific, quote the problem words from the copy, and keep "
    "the rewritten version close to the original meaning."
)


def check_copy(copy_text):
    brand = load_json("brand.json")
    guidelines = {
        "brand": brand["name"],
        "tagline": brand["tagline"],
        "voice": brand["voice"],
        "dos": brand["dos"],
        "donts": brand["donts"],
    }
    prompt = (
        f"Brand guidelines:\n{json.dumps(guidelines, indent=2)}\n\n"
        f"Marketing copy to review:\n\"\"\"\n{copy_text.strip()}\n\"\"\"\n\n"
        "Answer using exactly these four sections, each with a short bold "
        "heading:\n"
        "1. Brand fit score (give a score from 1 to 10 and one sentence why)\n"
        "2. What matches the brand voice (2 to 3 bullet points)\n"
        "3. What to fix (2 to 4 bullet points, each tied to a guideline)\n"
        "4. Rewritten version (the improved copy only)\n"
        "Keep the whole answer under 250 words."
    )
    return generate_text(prompt, BRAND_SYSTEM_PROMPT)


def fallback_check():
    return (
        "**Demo brand check** (shown because the live AI is unavailable)\n\n"
        "**Brand fit score**\n"
        "- 6 out of 10: the copy is understandable but not fully on brand.\n\n"
        "**What to fix**\n"
        "- Remove hype words and promises of guaranteed results.\n"
        "- Lead with the benefit to the reader and end with one clear call to action.\n"
        "- Avoid ALL CAPS and extra exclamation marks."
    )