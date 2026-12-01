import streamlit as st

from utils.theme import apply_theme

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Olympics History Dashboard",
    page_icon="🏅",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()
# Page paths (adjust if your pages live in a different directory)
PAGE_PARTICIPATION = "pages/1_Participation_Gender.py"
PAGE_MEDALS = "pages/2_Medal_Analysis.py"
PAGE_ATHLETES_EGYPT = "pages/3_Athletes_Egypt.py"

# --------------------------------------------------
# Header
# --------------------------------------------------
st.title("🏅 Olympic History Dashboard")

st.markdown("""
### Exploring 120+ Years of Olympic History

Welcome to our Olympic History Exploratory Data Analysis Dashboard!

This project explores historical Olympic data to discover
patterns, trends, and insights related to athlete participation,
gender representation, medal achievements, and country performance.
""")

st.divider()

# --------------------------------------------------
# Dashboard Overview
# --------------------------------------------------
st.subheader("📊 Dashboard Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 👥")
    st.page_link(
        PAGE_PARTICIPATION,
        label="**Participation & Gender**",
    )
    st.write("""
    Explore athlete participation, gender representation,
    and changes in Olympic participation across different editions.
    """)

with col2:
    st.markdown("### 🏅")
    st.page_link(
        PAGE_MEDALS,
        label="**Medal Analysis**",
    )
    st.write("""
    Analyze country medal performance, hosting advantage,
    gender medal records, and medal counting methodology.
    """)

with col3:
    st.markdown("### 📈")
    st.page_link(
        PAGE_ATHLETES_EGYPT,
        label="**Athletes & Egypt / Additional Analysis**",
    )
    st.write("""
    Explore athlete demographics, non-combat sports,
    medallist comparisons, and Egypt & Arab nations performance.
    """)

st.info(
    "Select a dashboard page from the navigation menu "
    "in the sidebar to explore the analysis."
)

st.divider()

# --------------------------------------------------
# Dataset Information
# --------------------------------------------------
st.subheader("📁 About the Dataset")

st.markdown("""
The project uses historical Olympic athlete-event records
and National Olympic Committee (NOC) region mappings.

The dataset includes information about:

- Athletes and their demographic characteristics.
- Olympic Games editions, years, cities, and seasons.
- Sports and competition events.
- Participating countries and teams.
- Medal achievements (Gold, Silver, and Bronze).
""")

st.markdown(
    "🔗 **Dataset Source:** "
    "[Olympic History Dataset – Kaggle]"
    "(https://www.kaggle.com/datasets/mysarahmadbhat/"
    "olympic-history-120-years-1896-2020)"
)

st.divider()

# --------------------------------------------------
# Project Team
# --------------------------------------------------
st.subheader("👨‍💻 Project Team & Contributions")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Mohamed Hamzawi")
    st.caption("Member 1")
    st.write("""
    **Participation & Gender Analysis**

    - Data Understanding
    - Athlete Participation Analysis
    - Gender Participation Analysis
    """)

with col2:
    st.markdown("### Hala Mohamed")
    st.caption("Member 2")
    st.write("""
    **Data Cleaning & Medal Analysis**

    - Data Cleaning and Preparation
    - Country Medal Performance
    - Hosting Advantage Analysis
    - Gender Medal Analysis
    - Medal Counting Methodology
    """)

with col3:
    st.markdown("### Omar Abu Shanab")
    st.caption("Member 3")
    st.write("""
    **Additional Exploratory Data Analysis**

    - Additional Data Analysis
    - Further Olympic Trends and Insights
    """)

st.divider()

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown(
    """
    <div style="text-align: center; color: #7C91A8;">
        <p><b>Olympic History EDA Project</b></p>
        <p>Exploring Olympic Data Through Data Analysis & Visualization</p>
    </div>
    """,
    unsafe_allow_html=True
)
