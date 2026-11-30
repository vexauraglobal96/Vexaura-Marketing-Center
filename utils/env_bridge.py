"""Makes Streamlit Cloud secrets available as environment variables."""
import os

try:
    import streamlit as st

    for _name in ("GEMINI_API_KEY", "GEMINI_MODEL"):
        if not os.getenv(_name) and _name in st.secrets:
            os.environ[_name] = str(st.secrets[_name])
except Exception:
    # Running locally without Streamlit secrets: the .env file is used instead.
    pass