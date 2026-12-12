
from pathlib import Path

import json
import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

REPORT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "business_impact_report.json"
)

st.set_page_config(
    page_title="RECLAIM AI | Business Impact",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# 2. TARGETED TEXT VISIBILITY FIX
# ==========================================

st.markdown(
    """
    <style>

    /* KPI delta text inside blue bars */
    [data-testid="stMetricDelta"],
    [data-testid="stMetricDelta"] *,
    [data-testid="stMetricDelta"] svg {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        opacity: 1 !important;
    }

    /* Download button text - visible without hovering */
    [data-testid="stDownloadButton"] button,
    [data-testid="stDownloadButton"] button *,
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 3. LOAD REPORT
# ==========================================

@st.cache_data
def load_report():
    if not REPORT_FILE.exists():
        return None

    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


report = load_report()


# ==========================================
# 4. DASHBOARD HEADER
# ==========================================

st.title("📊 RECLAIM AI — Business Impact Dashboard")

st.caption(
    "Compare e-commerce intervention scenarios "
    "and understand their estimated business impact."
)

st.divider()


if report is None:
    st.error("Business impact report not found.")

    st.info(
        "First run: python -m simulator.business_impact_simulator"
    )

    st.stop()


baseline = report["baseline"]
scenarios = report["scenarios"]

df = pd.DataFrame([baseline] + scenarios)


# ==========================================
# 5. DATA DISCLAIMER
# ==========================================

st.warning(
    "Important: These are illustrative scenario estimates "
    "based on editable assumptions. They are not measured "
    "or verified real-world business results."
)


# ==========================================
# 6. KEY PERFORMANCE INDICATORS
# ==========================================

st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Baseline Sessions",
    f"{baseline['sessions']:,}"
)

col2.metric(
    "Baseline Conversion",
    f"{baseline['conversion_rate']:.1%}"
)

col3.metric(
    "Baseline Orders",
    f"{baseline['orders']:,}"
)

col4.metric(
    "Average Order Value",
    f"R$ {baseline['average_order_value']:,.2f}"
)


# ==========================================
# 7. SCENARIO SELECTION
# ==========================================

st.divider()
st.subheader("Compare Intervention Scenarios")

scenario_names = [
    item["scenario"] for item in scenarios
]

selected_scenario = st.selectbox(
    "Select an intervention to inspect",
    scenario_names
)

selected = next(
    item for item in scenarios
    if item["scenario"] == selected_scenario
)

st.markdown(f"**Description:** {selected['description']}")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Estimated Conversion",
    f"{selected['conversion_rate']:.1%}",
    f"{(
        selected['conversion_rate']
        - baseline['conversion_rate']
    ) * 100:.1f} percentage points"
)

col2.metric(
    "Estimated Orders",
    f"{selected['orders']:,}",
    f"{selected['orders'] - baseline['orders']:+,}"
)

col3.metric(
    "Incremental Retained Revenue",
    f"R$ {selected['incremental_retained_revenue']:,.2f}"
)


# ==========================================
# 8. REVENUE COMPARISON
# ==========================================

st.divider()
st.subheader("Estimated Retained Revenue Comparison")

revenue_df = df[
    ["scenario", "estimated_retained_revenue"]
].copy()

revenue_df.columns = [
    "Scenario",
    "Estimated Retained Revenue"
]

fig_revenue = px.bar(
    revenue_df,
    x="Scenario",
    y="Estimated Retained Revenue",
    color="Scenario",
    text_auto=".2s",
    title="Baseline vs Intervention Scenarios"
)

fig_revenue.update_layout(
    showlegend=False,
    xaxis_title="Business Scenario",
    yaxis_title="Estimated Retained Revenue (R$)"
)

st.plotly_chart(
    fig_revenue,
    use_container_width=True
)


# ==========================================
# 9. CONVERSION RATE COMPARISON
# ==========================================

st.subheader("Estimated Conversion Rate")

conversion_df = df[
    ["scenario", "conversion_rate"]
].copy()

conversion_df.columns = [
    "Scenario",
    "Conversion Rate"
]

fig_conversion = px.bar(
    conversion_df,
    x="Scenario",
    y="Conversion Rate",
    color="Scenario",
    text=conversion_df["Conversion Rate"].map(
        lambda x: f"{x:.1%}"
    ),
    title="Conversion Rate by Scenario"
)

fig_conversion.update_layout(
    showlegend=False,
    yaxis_tickformat=".0%",
    xaxis_title="Business Scenario",
    yaxis_title="Conversion Rate"
)

st.plotly_chart(
    fig_conversion,
    use_container_width=True
)


# ==========================================
# 10. INTERVENTION COST COMPARISON
# ==========================================

st.subheader("Estimated Intervention Costs")

cost_df = df[
    ["scenario", "intervention_cost"]
].copy()

cost_df.columns = [
    "Scenario",
    "Intervention Cost"
]

fig_cost = px.bar(
    cost_df,
    x="Scenario",
    y="Intervention Cost",
    color="Scenario",
    text_auto=".2s",
    title="Estimated Cost of Each Scenario"
)

fig_cost.update_layout(
    showlegend=False,
    xaxis_title="Business Scenario",
    yaxis_title="Intervention Cost (R$)"
)

st.plotly_chart(
    fig_cost,
    use_container_width=True
)


# ==========================================
# 11. FULL COMPARISON TABLE
# ==========================================

st.divider()
st.subheader("Detailed Scenario Comparison")

display_df = df[
    [
        "scenario",
        "conversion_rate",
        "orders",
        "gross_revenue",
        "return_rate",
        "intervention_cost",
        "estimated_retained_revenue",
        "incremental_retained_revenue"
    ]
].copy()

display_df.columns = [
    "Scenario",
    "Conversion Rate",
    "Orders",
    "Gross Revenue (R$)",
    "Return Rate",
    "Intervention Cost (R$)",
    "Retained Revenue (R$)",
    "Incremental Revenue (R$)"
]

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 12. BEST PERFORMING SCENARIO
# ==========================================

st.divider()
st.subheader("Scenario Ranking")

ranked = sorted(
    scenarios,
    key=lambda x: x["incremental_retained_revenue"],
    reverse=True
)

for position, item in enumerate(ranked, start=1):
    st.write(
        f"**{position}. {item['scenario']}** — "
        f"Estimated incremental retained revenue: "
        f"R$ {item['incremental_retained_revenue']:,.2f}"
    )


# ==========================================
# 13. ASSUMPTIONS AND LIMITATIONS
# ==========================================

with st.expander("View Simulation Assumptions and Limitations"):
    st.json(report["assumptions"])

    st.markdown("**Limitations**")

    for limitation in report.get("limitations", []):
        st.write(f"- {limitation}")

    st.caption(
        "Currency: BRL (Brazilian Real). "
        "Scenario assumptions should be validated "
        "through controlled experiments before business use."
    )


# ==========================================
# 14. DOWNLOAD REPORT
# ==========================================

st.divider()

json_data = json.dumps(
    report,
    indent=4
)

st.download_button(
    label="Download Business Impact Report",
    data=json_data,
    file_name="reclaim_business_impact_report.json",
    mime="application/json"
)

st.success("Business Impact Dashboard loaded successfully.")
