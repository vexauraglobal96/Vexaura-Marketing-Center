import streamlit as st


def load_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Background with soft glow */
        .stApp {
            background:
                radial-gradient(1100px 600px at 12% -10%, #1B1646 0%, transparent 60%),
                radial-gradient(900px 500px at 100% 0%, #0F2A4D 0%, transparent 55%),
                #07071A;
        }
        header[data-testid="stHeader"] {
            background: transparent;
        }
        footer {visibility: hidden;}
        [data-testid="stToolbar"] {visibility: hidden;}

        .block-container {
            padding-top: 5.5rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: rgba(14, 14, 38, 0.85);
            border-right: 1px solid rgba(255, 255, 255, 0.06);
        }

        /* Glass cards (st.container with border) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 18px;
            backdrop-filter: blur(10px);
            padding: 6px 8px;
        }

        /* KPI cards */
        .kpi-card {
            background: linear-gradient(145deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 20px 22px;
            transition: all 0.25s ease;
        }
        .kpi-card:hover {
            border-color: rgba(124, 131, 255, 0.7);
            box-shadow: 0 0 28px rgba(108, 99, 255, 0.30);
            transform: translateY(-2px);
        }
        .kpi-label {
            color: #8B8FB0;
            font-size: 0.85rem;
            font-weight: 500;
        }
        .kpi-value {
            color: #F1F2FF;
            font-size: 1.9rem;
            font-weight: 700;
            margin: 6px 0 4px 0;
        }
        .kpi-delta {
            font-size: 0.8rem;
            font-weight: 600;
        }
        .kpi-delta span {
            color: #6B6F93;
            font-weight: 400;
            margin-left: 6px;
        }

        /* Card titles */
        .card-title {
            color: #F1F2FF;
            font-size: 1rem;
            font-weight: 600;
            margin-bottom: 2px;
        }
        .card-sub {
            color: #8B8FB0;
            font-size: 0.78rem;
        }

        /* Buttons */
        .stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(124, 131, 255, 0.6);
            background: linear-gradient(90deg, #6C63FF, #8B5CF6);
            color: #FFFFFF;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .stButton > button:hover {
            box-shadow: 0 0 22px rgba(108, 99, 255, 0.6);
            border-color: #A5A8FF;
        }

        /* Demo badge */
        .badge-wrap {
            display: block;
            padding: 6px 0 4px 0;
        }
        .demo-badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 999px;
            background: rgba(250, 204, 21, 0.10);
            border: 1px solid rgba(250, 204, 21, 0.45);
            color: #FACC15;
            font-size: 12px;
            line-height: 1.6;
            font-weight: 600;
            letter-spacing: 0.5px;
        }

        /* Hero title */
        .hero-title {
            font-size: 2.1rem;
            font-weight: 800;
            background: linear-gradient(90deg, #8B8DFF, #A855F7, #22D3EE);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 8px 0 0 0;
            padding: 0;
        }
        .hero-tagline {
            color: #8B8FB0;
            margin-top: 4px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )