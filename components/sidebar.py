import streamlit as st


def render_sidebar(pages):
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 8px 4px 18px 4px;">
                <div style="font-size: 1.25rem; font-weight: 800;
                            background: linear-gradient(90deg, #8B8DFF, #A855F7, #22D3EE);
                            -webkit-background-clip: text;
                            -webkit-text-fill-color: transparent;">
                    🚀 VEXAURA AI
                </div>
                <div style="color: #8B8FB0; font-size: 0.78rem; margin-top: 2px;">
                    Marketing Command Center
                </div>
                <div style="margin-top: 10px;">
                    <span class="demo-badge">● DEMO MODE</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()
        for page in pages:
            st.page_link(page)