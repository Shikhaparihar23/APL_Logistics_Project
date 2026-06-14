import streamlit as st


def inject_css():
    st.markdown(
        """
        <style>
            .main > div {padding-top: 1rem;}

            /* Metric cards */
            [data-testid="stMetric"] {
                background: linear-gradient(135deg, #ffffff 0%, #f4f6fa 100%);
                border: 1px solid #e9ebf2;
                border-radius: 14px;
                padding: 14px 18px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.04);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }
            [data-testid="stMetric"]:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 16px rgba(108, 92, 231, 0.15);
            }
            [data-testid="stMetricLabel"] {
                font-weight: 600;
                color: #6b7280;
                font-size: 0.85rem;
                text-transform: uppercase;
                letter-spacing: 0.03em;
            }
            [data-testid="stMetricValue"] {
                font-weight: 800;
                color: #1E1E2E;
            }

            /* Headings */
            h1 {
                font-weight: 800;
                background: linear-gradient(90deg, #6C5CE7, #00B894);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            h2, h3 { font-weight: 700; }

            /* Navigation cards */
            .nav-card {
                background: #ffffff;
                border: 1px solid #e9ebf2;
                border-radius: 14px;
                padding: 18px;
                height: 100%;
                transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
            }
            .nav-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 10px 24px rgba(108, 92, 231, 0.18);
                border-color: #6C5CE7;
            }
            .nav-emoji { font-size: 2rem; }
            .nav-title { font-weight: 700; font-size: 1.05rem; margin: 6px 0 4px 0; }
            .nav-desc { color: #6b7280; font-size: 0.88rem; }

            /* Tabs */
            .stTabs [data-baseweb="tab-list"] { gap: 6px; }
            .stTabs [data-baseweb="tab"] {
                border-radius: 10px 10px 0 0;
                padding: 8px 18px;
                font-weight: 600;
            }

            /* Dataframe */
            [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

            /* Sidebar */
            section[data-testid="stSidebar"] {
                background: #F4F6FA;
            }

            /* Buttons */
            .stButton > button {
                border-radius: 10px;
                font-weight: 600;
                transition: all 0.15s ease;
            }
            .stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 4px 10px rgba(108, 92, 231, 0.25);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def nav_card(emoji, title, desc):
    st.markdown(
        f"""
        <div class="nav-card">
            <div class="nav-emoji">{emoji}</div>
            <div class="nav-title">{title}</div>
            <div class="nav-desc">{desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )