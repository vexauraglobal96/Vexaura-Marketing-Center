import copy
from datetime import date, timedelta

import streamlit as st

from ai.brand_checker import check_copy, fallback_check
from utils.data_loader import load_json

brand = load_json("brand.json")

CATEGORIES = ["Social Media Creatives", "Marketing Templates", "Campaign Assets"]
TEAM = ["Liam", "Emma", "Noah", "Olivia"]
CATEGORY_GRADIENT = {
    "Social Media Creatives": ("#6C63FF", "#A855F7"),
    "Marketing Templates": ("#22D3EE", "#6C63FF"),
    "Campaign Assets": ("#F59E0B", "#F43F5E"),
}
IMAGE_TYPES = ("PNG", "JPG", "JPEG", "GIF", "WEBP")

if "assets" not in st.session_state:
    st.session_state.assets = copy.deepcopy(brand["assets"])
if "upload_round" not in st.session_state:
    st.session_state.upload_round = 0

assets = st.session_state.assets
today = date.today()


def placeholder(label, category):
    c1, c2 = CATEGORY_GRADIENT.get(category, ("#6C63FF", "#A855F7"))
    return (
        f'<div style="height:120px;border-radius:12px;'
        f"background:linear-gradient(135deg,{c1},{c2});display:flex;"
        f"align-items:center;justify-content:center;color:#FFFFFF;"
        f'font-weight:700;font-size:0.95rem;text-align:center;padding:8px;">'
        f"{label}</div>"
    )


def bullet_list(items):
    return "\n".join(f"- {item}" for item in items)


st.markdown('<h1 class="hero-title">Brand Assets</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Your logo, colors, fonts, guidelines and creative library '
    "in one place. All assets shown here are placeholders.</p>",
    unsafe_allow_html=True,
)

tabs = st.tabs(
    [
        "Logo",
        "Colors & Typography",
        "Guidelines",
        "Asset Library",
        "Upload Assets",
        "AI Brand Check",
    ]
)

# ---------- LOGO ----------
with tabs[0]:
    left, right = st.columns([1.2, 1])
    with left:
        with st.container(border=True):
            st.markdown(
                '<div style="padding:34px 10px;text-align:center;">'
                '<div style="font-size:2.4rem;font-weight:800;'
                "background:linear-gradient(90deg,#8B8DFF,#A855F7,#22D3EE);"
                "-webkit-background-clip:text;-webkit-text-fill-color:transparent;\">"
                f'🚀 {brand["name"].split()[0].upper()}</div>'
                f'<div style="color:#8B8FB0;margin-top:6px;">{brand["tagline"]}</div>'
                "</div>",
                unsafe_allow_html=True,
            )
        st.caption("Placeholder logo. Upload your real logo on the right to preview it.")
    with right:
        with st.container(border=True):
            st.markdown('<div class="card-title">Logo Preview</div>', unsafe_allow_html=True)
            logo_file = st.file_uploader(
                "Upload a logo (PNG or JPG)", type=["png", "jpg", "jpeg"], key="logo_upload"
            )
            if logo_file:
                st.image(logo_file, caption="Preview only. Nothing is saved.", width=240)
            st.markdown('<div class="card-title">Logo Rules</div>', unsafe_allow_html=True)
            st.markdown(bullet_list(brand["logo_rules"]))

# ---------- COLORS & TYPOGRAPHY ----------
with tabs[1]:
    st.markdown("### 🎨 Brand Colors")
    colors = brand["colors"]
    for row_start in range(0, len(colors), 4):
        cols = st.columns(4)
        for col, color in zip(cols, colors[row_start:row_start + 4]):
            with col:
                st.markdown(
                    f'<div style="height:70px;border-radius:12px;background:{color["hex"]};'
                    f'border:1px solid rgba(255,255,255,0.12);"></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(f'**{color["name"]}**')
                st.code(color["hex"], language=None)
                st.caption(color["usage"])

    st.markdown("### 🔤 Typography")
    for style in brand["typography"]:
        with st.container(border=True):
            st.caption(f'{style["role"]} · {style["font"]} · weight {style["weight"]}')
            st.markdown(
                f'<div style="font-family:Inter,sans-serif;font-weight:{style["weight"]};'
                f'font-size:{style["size"]};color:#F1F2FF;">{style["sample"]}</div>',
                unsafe_allow_html=True,
            )

# ---------- GUIDELINES ----------
with tabs[2]:
    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown('<div class="card-title">🗣️ Brand Voice</div>', unsafe_allow_html=True)
            st.markdown(bullet_list(brand["voice"]))
        with st.container(border=True):
            st.markdown('<div class="card-title">✅ Do</div>', unsafe_allow_html=True)
            st.markdown(bullet_list(brand["dos"]))
    with g2:
        with st.container(border=True):
            st.markdown('<div class="card-title">🚫 Don\'t</div>', unsafe_allow_html=True)
            st.markdown(bullet_list(brand["donts"]))
        with st.container(border=True):
            st.markdown('<div class="card-title">🖼️ Logo Usage</div>', unsafe_allow_html=True)
            st.markdown(bullet_list(brand["logo_rules"]))

# ---------- ASSET LIBRARY ----------
with tabs[3]:
    f1, f2 = st.columns([1, 2])
    with f1:
        category_filter = st.selectbox(
            "Category", ["All"] + CATEGORIES, key="asset_category_filter"
        )
    with f2:
        asset_search = st.text_input("Search assets", key="asset_search")

    visible = []
    for a in assets:
        if category_filter != "All" and a["category"] != category_filter:
            continue
        if asset_search and asset_search.lower() not in a["name"].lower():
            continue
        visible.append(a)

    st.caption(f"{len(visible)} asset(s)")

    if not visible:
        st.warning("No assets match the selected filters.")

    for row_start in range(0, len(visible), 3):
        cols = st.columns(3)
        for col, a in zip(cols, visible[row_start:row_start + 3]):
            with col:
                with st.container(border=True):
                    if a.get("bytes") and a["format"] in IMAGE_TYPES:
                        st.image(a["bytes"], width="stretch")
                    else:
                        st.markdown(
                            placeholder(f'{a["format"]} · {a["note"]}', a["category"]),
                            unsafe_allow_html=True,
                        )
                    st.markdown(f'**{a["name"]}**')
                    st.caption(f'{a["category"]} · {a["format"]} · {a["size"]}')
                    updated = today + timedelta(days=a["day_offset"])
                    st.caption(f'Updated {updated:%b %d, %Y} · {a["owner"]}')

# ---------- UPLOAD ----------
with tabs[4]:
    with st.container(border=True):
        st.markdown('<div class="card-title">Upload Assets (demo)</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-sub">Files are kept only for this browser session and are not saved permanently. '
            "Use small files.</div>",
            unsafe_allow_html=True,
        )
        files = st.file_uploader(
            "Choose files",
            accept_multiple_files=True,
            key=f"asset_files_{st.session_state.upload_round}",
        )
        u1, u2 = st.columns(2)
        with u1:
            upload_category = st.selectbox("Category", CATEGORIES, key="upload_category")
        with u2:
            upload_owner = st.selectbox("Uploaded by", TEAM, key="upload_owner")

        if st.button("Add to library", key="asset_add"):
            if not files:
                st.error("Please choose at least one file.")
            else:
                for f in files:
                    data = f.getvalue()
                    ext = f.name.rsplit(".", 1)[-1].upper() if "." in f.name else "FILE"
                    size_kb = len(data) / 1024
                    size = f"{size_kb / 1024:.1f} MB" if size_kb >= 1024 else f"{size_kb:.0f} KB"
                    next_id = max([a["id"] for a in assets], default=0) + 1
                    assets.append(
                        {
                            "id": next_id,
                            "name": f.name,
                            "category": upload_category,
                            "format": ext,
                            "size": size,
                            "note": "Uploaded file",
                            "day_offset": 0,
                            "owner": upload_owner,
                            "bytes": data,
                        }
                    )
                count = len(files)
                st.session_state.upload_round += 1
                st.toast(f"{count} file(s) added to the Asset Library.")
                st.rerun()

# ---------- AI BRAND CHECK ----------
with tabs[5]:
    with st.container(border=True):
        st.markdown('<div class="card-title">🤖 AI Brand Voice Check</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-sub">Paste a caption or any marketing copy. Gemini checks it '
            "against your brand voice and rewrites it.</div>",
            unsafe_allow_html=True,
        )
        copy_text = st.text_area(
            "Marketing copy",
            height=130,
            placeholder="Example: Our REVOLUTIONARY tool will GUARANTEE you double the leads!!! Buy now!!!",
            key="brand_copy",
        )
        if st.button("Check brand fit", key="brand_check_btn"):
            if not copy_text.strip():
                st.error("Please paste some copy to check.")
            else:
                with st.spinner("Reviewing against the brand guidelines..."):
                    text, error = check_copy(copy_text)
                if error:
                    st.session_state["ai_brand"] = {"text": fallback_check(), "error": error}
                else:
                    st.session_state["ai_brand"] = {"text": text, "error": None}

        if "ai_brand" in st.session_state:
            result = st.session_state["ai_brand"]
            if result["error"]:
                st.warning("Live AI is unavailable right now, so a demo response is shown instead.")
                st.caption(result["error"])
            st.markdown(result["text"])