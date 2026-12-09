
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
# 2. APPLICATION PAGES
# ==========================================

pages = [
    st.Page(
        APP_DIR / "reclaim_command_center.py",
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
    APP_DIR / "agent_trace_dashboard.py",
    title="Agent Trace Explorer",
    icon="🔍"
    ),
    st.Page(
        APP_DIR / "scenario_planner.py",
        title="Scenario Planner",
        icon="🧪"
    )
]

navigation = st.navigation(pages)


# ==========================================
# 3. COMMAND CENTER HOME PAGE
# ==========================================

if navigation is not None:
    # The home page is rendered only when this
    # file is selected in the navigation.
    if st.session_state.get("current_page") is None:
        pass


# ==========================================
# 4. PROJECT OVERVIEW
# ==========================================

st.title("🤖 RECLAIM AI")
st.subheader("Autonomous E-Commerce Intelligence Platform")

st.write(
    "An integrated AI platform designed to investigate "
    "cart abandonment, predict product returns, identify "
    "root causes and recommend business interventions."
)

st.divider()


# ==========================================
# 5. PROJECT MODULES
# ==========================================

st.subheader("Platform Modules")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📊")
    st.markdown("**E-Commerce Analytics**")
    st.write(
        "Analyze orders, sales, products, customers "
        "and delivery performance."
    )

with col2:
    st.markdown("### ⭐")
    st.markdown("**Review Intelligence**")
    st.write(
        "Identify customer sentiment and recurring "
        "product or delivery complaints."
    )

with col3:
    st.markdown("### 💰")
    st.markdown("**Business Impact**")
    st.write(
        "Compare intervention scenarios and estimate "
        "their potential business impact."
    )


col4, col5 = st.columns(2)

with col4:
    st.markdown("### 🧪")
    st.markdown("**Scenario Planner**")
    st.write(
        "Change business assumptions and explore "
        "different what-if scenarios."
    )

with col5:
    st.markdown("### 🧠")
    st.markdown("**Agentic Workflow**")
    st.write(
        "Coordinate investigation, recommendations, "
        "experimentation and approved sandbox actions."
    )


# ==========================================
# 6. PROJECT FILE STATUS
# ==========================================

st.divider()
st.subheader("Project Output Status")

important_files = {
    "Customer Journey Report":
        "data/processed/customer_journey_report.json",

    "Cart Investigation":
        "data/processed/cart_abandonment_investigation.json",

    "Return Investigation":
        "data/processed/return_prediction_investigation.json",

    "Review Intelligence":
        "data/processed/review_intelligence_investigation.json",

    "Root Cause Investigation":
        "data/processed/root_cause_investigation.json",

    "Intervention Strategy":
        "data/processed/intervention_strategy.json",

    "Experiment Impact":
        "data/processed/experiment_impact_report.json",

    "Integrated Workflow":
        "data/processed/integrated_workflow_report.json",

    "Business Impact":
        "data/processed/business_impact_report.json"
}

for label, relative_path in important_files.items():

    file_path = BASE_DIR / relative_path

    if file_path.exists():
        st.write(f"🟢 **{label}** — Available")
    else:
        st.write(f"⚪ **{label}** — Not found")


# ==========================================
# 7. PLATFORM INFORMATION
# ==========================================

st.divider()

st.subheader("Platform Architecture")

st.markdown(
    """
    **Analytical Intelligence**
    - Python, Pandas, SQL and Machine Learning

    **Agentic Intelligence**
    - Specialized AI agents and LangGraph orchestration

    **Execution Intelligence**
    - Human approval, intervention simulation and audit logs

    **Business Intelligence**
    - Streamlit dashboards, Plotly visualizations and scenario planning
    """
)

st.info(
    "RECLAIM AI uses simulated cart and return data in "
    "several development modules. Scenario estimates must "
    "not be interpreted as verified business outcomes."
)

st.caption(
    "RECLAIM AI | Unified E-Commerce Intelligence Command Center"
)

navigation.run()
