
from pathlib import Path

import json
import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

REPORT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "business_impact_report.json"
)

st.set_page_config(
    page_title="RECLAIM AI | Scenario Planner",
    page_icon="🧪",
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

st.title("🧪 RECLAIM AI — Interactive Scenario Planner")

st.write(
    "Experiment with business assumptions and estimate "
    "how different interventions could affect performance."
)

if report is None:
    st.error("Business impact report not found.")
    st.info(
        "Run: python -m simulator.business_impact_simulator"
    )
    st.stop()


baseline = report["baseline"]

st.warning(
    "All results are illustrative estimates based on your "
    "selected assumptions, not verified business outcomes."
)


# ==========================================
# 4. BASELINE INFORMATION
# ==========================================

st.subheader("Baseline Business Assumptions")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Sessions",
    f"{baseline['sessions']:,}"
)

col2.metric(
    "Conversion Rate",
    f"{baseline['conversion_rate']:.1%}"
)

col3.metric(
    "Average Order Value",
    f"R$ {baseline['average_order_value']:,.2f}"
)


# ==========================================
# 5. USER-CONTROLLED ASSUMPTIONS
# ==========================================

st.divider()
st.subheader("Customize Your Scenario")

col1, col2 = st.columns(2)

with col1:
    scenario_name = st.selectbox(
        "Choose Intervention",
        [
            "Shipping Cost Transparency",
            "Improved Product Information",
            "Simplified Checkout",
            "Custom Intervention"
        ]
    )

    conversion_lift = st.slider(
        "Conversion Rate Improvement (percentage points)",
        min_value=0.0,
        max_value=20.0,
        value=8.0,
        step=0.5
    )

    return_reduction = st.slider(
        "Return Rate Reduction (percentage points)",
        min_value=0.0,
        max_value=10.0,
        value=2.0,
        step=0.5
    )

with col2:
    sessions = st.number_input(
        "Number of Shopping Sessions",
        min_value=100,
        max_value=1000000,
        value=int(baseline["sessions"]),
        step=1000
    )

    average_order_value = st.number_input(
        "Average Order Value (R$)",
        min_value=1.0,
        max_value=100000.0,
        value=float(baseline["average_order_value"]),
        step=10.0
    )

    cost_per_session = st.slider(
        "Intervention Cost per Session (R$)",
        min_value=0.0,
        max_value=20.0,
        value=0.40,
        step=0.05
    )


# ==========================================
# 6. CALCULATE SCENARIO
# ==========================================

base_conversion = baseline["conversion_rate"]
base_return_rate = baseline["return_rate"]

new_conversion = min(
    base_conversion + conversion_lift / 100,
    1.0
)

new_return_rate = max(
    base_return_rate - return_reduction / 100,
    0.0
)

baseline_orders = round(
    sessions * base_conversion
)

scenario_orders = round(
    sessions * new_conversion
)

baseline_gross_revenue = (
    baseline_orders * average_order_value
)

scenario_gross_revenue = (
    scenario_orders * average_order_value
)

baseline_returned_revenue = (
    baseline_gross_revenue * base_return_rate
)

scenario_returned_revenue = (
    scenario_gross_revenue * new_return_rate
)

baseline_retained_revenue = (
    baseline_gross_revenue
    - baseline_returned_revenue
)

intervention_cost = (
    sessions * cost_per_session
)

scenario_retained_revenue = (
    scenario_gross_revenue
    - scenario_returned_revenue
    - intervention_cost
)

incremental_revenue = (
    scenario_retained_revenue
    - baseline_retained_revenue
)


# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

st.divider()
st.subheader("Your Scenario Results")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Estimated Conversion",
    f"{new_conversion:.1%}",
    f"{conversion_lift:.1f} percentage points"
)

col2.metric(
    "Estimated Orders",
    f"{scenario_orders:,}",
    f"{scenario_orders - baseline_orders:+,}"
)

col3.metric(
    "Incremental Retained Revenue",
    f"R$ {incremental_revenue:,.2f}"
)


# ==========================================
# 8. BASELINE VS SCENARIO
# ==========================================

comparison = pd.DataFrame({
    "Business Metric": [
        "Orders",
        "Gross Revenue",
        "Retained Revenue"
    ],
    "Baseline": [
        baseline_orders,
        baseline_gross_revenue,
        baseline_retained_revenue
    ],
    "Your Scenario": [
        scenario_orders,
        scenario_gross_revenue,
        scenario_retained_revenue
    ]
})

st.subheader("Baseline vs Your Scenario")

st.dataframe(
    comparison,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 9. VISUAL COMPARISON
# ==========================================

chart_data = pd.DataFrame({
    "Scenario": ["Baseline", scenario_name],
    "Retained Revenue": [
        baseline_retained_revenue,
        scenario_retained_revenue
    ]
})

fig = px.bar(
    chart_data,
    x="Scenario",
    y="Retained Revenue",
    color="Scenario",
    text_auto=".2s",
    title="Estimated Retained Revenue Comparison"
)

fig.update_layout(
    showlegend=False,
    yaxis_title="Retained Revenue (R$)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==========================================
# 10. BUSINESS INTERPRETATION
# ==========================================

st.divider()
st.subheader("Business Interpretation")

if incremental_revenue > 0:
    st.success(
        f"Under these assumptions, the intervention could "
        f"produce R$ {incremental_revenue:,.2f} more "
        f"retained revenue than the baseline."
    )

elif incremental_revenue < 0:
    st.error(
        f"Under these assumptions, retained revenue is "
        f"estimated to decrease by "
        f"R$ {abs(incremental_revenue):,.2f}."
    )

else:
    st.info(
        "Under these assumptions, estimated retained revenue "
        "is equal to the baseline."
    )

st.write(
    f"- Estimated intervention cost: R$ {intervention_cost:,.2f}"
)

st.write(
    f"- Estimated return rate: {new_return_rate:.1%}"
)

st.write(
    f"- Estimated returned revenue: "
    f"R$ {scenario_returned_revenue:,.2f}"
)


# ==========================================
# 11. DOWNLOAD SCENARIO
# ==========================================

scenario_report = {
    "project": "RECLAIM AI",
    "scenario": scenario_name,
    "currency": "BRL",
    "data_type": "Illustrative scenario estimate",
    "assumptions": {
        "sessions": int(sessions),
        "conversion_lift_percentage_points": conversion_lift,
        "return_reduction_percentage_points": return_reduction,
        "average_order_value": average_order_value,
        "cost_per_session": cost_per_session
    },
    "results": {
        "baseline_orders": baseline_orders,
        "scenario_orders": scenario_orders,
        "baseline_retained_revenue": round(
            baseline_retained_revenue, 2
        ),
        "scenario_retained_revenue": round(
            scenario_retained_revenue, 2
        ),
        "intervention_cost": round(intervention_cost, 2),
        "incremental_retained_revenue": round(
            incremental_revenue, 2
        )
    },
    "limitation": (
        "Results are hypothetical estimates, not measured "
        "or causal business outcomes."
    )
}

st.download_button(
    "Download Custom Scenario Report",
    data=json.dumps(scenario_report, indent=4),
    file_name="reclaim_custom_scenario.json",
    mime="application/json"
)

st.caption(
    "RECLAIM AI | Scenario planning and business impact intelligence"
)
