
from pathlib import Path

import streamlit as st

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
APP_DIR = BASE_DIR / "app"

st.set_page_config(
    page_title="RECLAIM AI | Command Center",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. SEVEN DISTINCT APPLICATION PAGES
# ==========================================

pages = [
    st.Page(
        APP_DIR / "command_center_home.py",
        title="Command Center",
        icon="🤖",
        default=True
    ),
    st.Page(
        APP_DIR / "dashboard.py",
        title="E-Commerce Analytics",
        icon="📊"
    ),
    st.Page(
        APP_DIR / "review_dashboard.py",
        title="Review Intelligence",
        icon="⭐"
    ),
    st.Page(
        APP_DIR / "business_impact_dashboard.py",
        title="Business Impact",
        icon="💰"
    ),
    st.Page(
        APP_DIR / "scenario_planner.py",
        title="Scenario Planner",
        icon="🧪"
    ),
    st.Page(
        APP_DIR / "agent_observability_dashboard.py",
        title="Agent Observability",
        icon="🧠"
    ),
    st.Page(
        APP_DIR / "agent_trace_dashboard.py",
        title="Agent Trace Explorer",
        icon="🔍"
    )
]

# ==========================================
# 3. RUN NAVIGATION
# ==========================================

navigation = st.navigation(pages)
navigation.run()