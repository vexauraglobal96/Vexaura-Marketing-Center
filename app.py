import streamlit as st
from dotenv import load_dotenv
from components.styles import load_css
from components.sidebar import render_sidebar

load_dotenv()

st.set_page_config(
    page_title="Vexaura AI Marketing Command Center",
    page_icon="🚀",
    layout="wide",
)

load_css()

pages = [
    st.Page("pages/1_Overview.py", title="Overview", icon="📊", default=True),
    st.Page("pages/14_Owner_View.py", title="Owner View", icon="👔"),
    st.Page("pages/2_Content_Planner.py", title="Content Planner", icon="🗓️"),
    st.Page("pages/3_Social_Analytics.py", title="Social Analytics", icon="📱"),
    st.Page("pages/4_Website_Analytics.py", title="Website Analytics", icon="🌐"),
    st.Page("pages/5_SEO_Management.py", title="SEO Management", icon="🔍"),
    st.Page("pages/6_Campaign_Manager.py", title="Campaign Manager", icon="🎯"),
    st.Page("pages/7_Advertising_Manager.py", title="Advertising Manager", icon="📣"),
    st.Page("pages/8_Lead_Management.py", title="Lead Management", icon="👥"),
    st.Page("pages/9_Competitor_Analysis.py", title="Competitor Analysis", icon="🏁"),
    st.Page("pages/10_Tasks_Team.py", title="Tasks & Team", icon="✅"),
    st.Page("pages/11_Marketing_Reports.py", title="Marketing Reports", icon="📑"),
    st.Page("pages/12_Brand_Assets.py", title="Brand Assets", icon="🎨"),
    st.Page("pages/13_AI_Strategist.py", title="AI Strategist", icon="🤖"),
    st.Page("pages/15_Settings.py", title="Settings", icon="⚙️"),
]

navigation = st.navigation(pages, position="hidden")
render_sidebar(pages)
navigation.run()