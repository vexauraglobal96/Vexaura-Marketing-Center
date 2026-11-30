import utils.env_bridge
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# If the main model fails, the app tries these, in order
BACKUP_MODELS = ["gemini-3.5-flash", "gemini-3.1-flash-lite"]

# Maximum wait for ONE model, in milliseconds (30 seconds)
REQUEST_TIMEOUT_MS = 30000

# If the error contains one of these words, we switch to the next model
SWITCH_SIGNS = (
    "503",
    "504",
    "429",
    "404",
    "unavailable",
    "resource_exhausted",
    "deadline",
    "timeout",
    "timed out",
    "not_found",
    "not found",
    "no longer available",
)

# Extra instruction added when the user changes the AI response style in Settings
STYLE_NOTES = {
    "Brief": (
        "Style preference: keep the answer short and direct, at most 150 words. "
        "This overrides any longer word limit given earlier."
    ),
    "Detailed": (
        "Style preference: give a more detailed answer with a little more "
        "explanation and examples, up to 450 words. This overrides any shorter "
        "word limit given earlier."
    ),
}


def _with_style(system_instruction):
    style = st.session_state.get("response_style", "Standard")
    note = STYLE_NOTES.get(style)
    if not note:
        return system_instruction
    if system_instruction:
        return system_instruction + "\n\n" + note
    return note


def generate_text(prompt, system_instruction=None):
    """Returns (text, error). One of them is always None."""
    api_key = os.getenv("GEMINI_API_KEY")
    primary = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")

    if not api_key:
        return None, "Gemini API key not found. Please check your .env file."

    models = [primary] + [m for m in BACKUP_MODELS if m != primary]

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
    )

    system_instruction = _with_style(system_instruction)
    config = None
    if system_instruction:
        config = types.GenerateContentConfig(system_instruction=system_instruction)

    last_error = "Unknown error"

    for model in models:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=config,
            )
            if response.text:
                return response.text, None
            last_error = f"{model} returned an empty response."
        except Exception as exc:
            last_error = f"{model}: " + str(exc).replace(api_key, "***")
            busy = any(sign in last_error.lower() for sign in SWITCH_SIGNS)
            if not busy:
                break

    return None, f"AI request failed. {last_error[:300]}"