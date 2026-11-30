import json
from pathlib import Path

import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def load_json(file_name):
    with open(DATA_DIR / file_name, "r", encoding="utf-8") as f:
        return json.load(f)