
import streamlit as st

CHART_COLORS = [
    "#142D4E",  # Navy
    "#167D8D",  # Teal
    "#D6A84B",  # Gold
    "#7C91A8",  # Muted blue
    "#AAB7C4"   # Grey
]
MEDAL_COLORS = {
    "Gold": "#D6A84B",
    "Silver": "#AAB7C4",
    "Bronze": "#A66A42"
}
def apply_theme():

    st.markdown("""
        <style>
        @import url(
            'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap'
        );

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background-color: #F3F6FA;
        }

        h1, h2, h3 {
            color: #142D4E;
            font-weight: 600;
        }

        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #E2E8F0;
        }

        .stTabs [data-baseweb="tab"] {
            font-weight: 600;
        }

        .stButton > button {
            border-radius: 8px;
            font-weight: 600;
        }
        </style>
    """, unsafe_allow_html=True)

