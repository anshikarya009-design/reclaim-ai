
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]

st.title("🤖 RECLAIM AI")
st.subheader("Autonomous E-Commerce Intelligence Platform")

st.write(
    "An integrated AI platform designed to investigate "
    "cart abandonment, predict product returns, identify "
    "root causes and recommend business interventions."
)

st.divider()

st.subheader("Platform Modules")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📊 E-Commerce Analytics")
    st.write(
        "Analyze orders, sales, products, customers "
        "and delivery performance."
    )

with col2:
    st.markdown("### ⭐ Review Intelligence")
    st.write(
        "Identify customer sentiment and recurring "
        "product or delivery complaints."
    )

with col3:
    st.markdown("### 💰 Business Impact")
    st.write(
        "Compare intervention scenarios and estimate "
        "potential business impact."
    )

col4, col5 = st.columns(2)

with col4:
    st.markdown("### 🧪 Scenario Planner")
    st.write(
        "Change business assumptions and explore "
        "different what-if scenarios."
    )

with col5:
    st.markdown("### 🧠 Agentic Workflow")
    st.write(
        "Coordinate investigations, recommendations, "
        "experimentation and approved sandbox actions."
    )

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
        "data/processed/integrated_reclaim_report.json",
    "Business Impact":
        "data/processed/business_impact_report.json",
}

for label, relative_path in important_files.items():
    file_path = BASE_DIR / relative_path

    if file_path.exists():
        st.write(f"🟢 **{label}** — Available")
    else:
        st.write(f"⚪ **{label}** — Not found")

st.divider()
st.subheader("Platform Architecture")

st.markdown(
    """
    **Analytical Intelligence**
    - Python, Pandas, SQL and Machine Learning

    **Agentic Intelligence**
    - Specialized agents and LangGraph orchestration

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