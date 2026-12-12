
from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SIMULATOR_DIR = BASE_DIR / "simulator"

st.set_page_config(
    page_title="RECLAIM AI | Agent Observability",
    page_icon="🧠",
    layout="wide"
)


# ==========================================
# 2. TARGETED DOWNLOAD BUTTON TEXT FIX
# ==========================================

st.markdown(
    """
    <style>
    [data-testid="stDownloadButton"] button,
    [data-testid="stDownloadButton"] button *,
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stDownloadButton"] button svg {
        fill: #FFFFFF !important;
        stroke: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 3. REPORT FILES
# ==========================================

REPORT_FILES = {
    "Customer Journey Detective":
        PROCESSED_DIR / "customer_journey_report.json",

    "Cart Abandonment Investigator":
        PROCESSED_DIR / "cart_abandonment_investigation.json",

    "Return Prediction Agent":
        PROCESSED_DIR / "return_prediction_investigation.json",

    "Review Intelligence Agent":
        PROCESSED_DIR / "review_intelligence_investigation.json",

    "Root Cause Investigator":
        PROCESSED_DIR / "root_cause_investigation.json",

    "Intervention Strategy Agent":
        PROCESSED_DIR / "intervention_strategy.json",

    "Experiment & Impact Agent":
        PROCESSED_DIR / "experiment_impact_report.json",

    "Human Approval":
        PROCESSED_DIR / "human_approval_report.json",

    "Reliability Workflow":
        PROCESSED_DIR / "reliability_report.json",

    "Integrated Workflow":
        PROCESSED_DIR / "integrated_workflow_report.json",

    "Business Impact Simulator":
        PROCESSED_DIR / "business_impact_report.json",
}


# ==========================================
# 4. DATA LOADING
# ==========================================

@st.cache_data
def load_json(path_string):
    path = Path(path_string)

    if not path.exists():
        return None

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return None


@st.cache_data
def load_csv(path_string):
    path = Path(path_string)

    if not path.exists():
        return None

    try:
        return pd.read_csv(path)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError):
        return None


reports = {
    name: load_json(str(path))
    for name, path in REPORT_FILES.items()
}

audit_log = load_csv(
    str(PROCESSED_DIR / "action_audit_log.csv")
)

simulated_actions = load_json(
    str(SIMULATOR_DIR / "simulated_actions.json")
)


# ==========================================
# 5. HEADER
# ==========================================

st.title("🧠 RECLAIM AI — Agent Observability")

st.write(
    "Monitor agent report availability, workflow outputs, "
    "approval records and sandbox action audit information."
)

st.warning(
    "This dashboard monitors saved project outputs. "
    "It does not represent live agent execution or real-time tracing."
)

st.divider()


# ==========================================
# 6. REPORT STATUS
# ==========================================

st.subheader("Agent and Workflow Status")

available_count = sum(
    1 for value in reports.values()
    if value is not None
)

total_count = len(REPORT_FILES)
missing_count = total_count - available_count

col1, col2, col3 = st.columns(3)

col1.metric("Tracked Reports", total_count)
col2.metric("Available Reports", available_count)
col3.metric("Missing Reports", missing_count)

status_rows = []

for name, path in REPORT_FILES.items():
    data = reports[name]

    status_rows.append({
        "Agent / Module": name,
        "Status": "Available" if data is not None else "Missing",
        "File": path.name
    })

status_df = pd.DataFrame(status_rows)

st.dataframe(
    status_df,
    use_container_width=True,
    hide_index=True
)

fig_status = px.pie(
    status_df,
    names="Status",
    title="Report Availability"
)

st.plotly_chart(
    fig_status,
    use_container_width=True
)


# ==========================================
# 7. WORKFLOW REPORT INSPECTOR
# ==========================================

st.divider()
st.subheader("Workflow Report Inspector")

available_reports = [
    name for name, data in reports.items()
    if data is not None
]

if available_reports:

    selected_report = st.selectbox(
        "Select a report",
        available_reports
    )

    selected_data = reports[selected_report]

    st.success(f"{selected_report} report loaded.")

    with st.expander("View complete report data"):
        st.json(selected_data)

else:
    st.info("No workflow reports are currently available.")


# ==========================================
# 8. ACTION AUDIT LOG
# ==========================================

st.divider()
st.subheader("Autonomous Action Audit Log")

if audit_log is not None and not audit_log.empty:

    col1, col2 = st.columns(2)

    col1.metric("Audit Records", len(audit_log))

    status_columns = [
        column for column in audit_log.columns
        if "status" in column.lower()
    ]

    if status_columns:
        status_column = status_columns[0]

        col2.metric(
            "Recorded Status Categories",
            audit_log[status_column].nunique()
        )

        status_counts = (
            audit_log[status_column]
            .fillna("Unknown")
            .astype(str)
            .value_counts()
            .reset_index()
        )

        status_counts.columns = ["Status", "Records"]

        fig_audit = px.bar(
            status_counts,
            x="Status",
            y="Records",
            title="Action Audit Status Distribution",
            text="Records"
        )

        st.plotly_chart(
            fig_audit,
            use_container_width=True
        )

    st.dataframe(
        audit_log,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Action audit log is not available or contains no records.")


# ==========================================
# 9. SIMULATED ACTION INSPECTOR
# ==========================================

st.divider()
st.subheader("Sandbox Action Inspector")

if simulated_actions is not None:

    st.success("Simulated action report loaded.")

    with st.expander("View simulated action records"):
        st.json(simulated_actions)

    st.caption(
        "These are sandbox records. Their presence does not "
        "mean a real customer-facing action was executed."
    )

else:
    st.info("No simulated action report found.")


# ==========================================
# 10. ERROR AND RELIABILITY INSPECTOR
# ==========================================

st.divider()
st.subheader("Reliability and Error Information")

reliability_data = reports.get("Reliability Workflow")

if reliability_data is not None:

    st.success("Reliability workflow report found.")

    with st.expander("Inspect reliability report"):
        st.json(reliability_data)

else:
    st.info(
        "Reliability report is not available. "
        "Run the reliability workflow if you want to generate it."
    )


# ==========================================
# 11. DOWNLOAD STATUS REPORT
# ==========================================

st.divider()
st.subheader("Download Observability Summary")

summary = {
    "project": "RECLAIM AI",
    "dashboard": "Agent Observability",
    "tracked_reports": total_count,
    "available_reports": available_count,
    "missing_reports": missing_count,
    "report_status": status_rows,
    "audit_records": (
        len(audit_log)
        if audit_log is not None
        else 0
    ),
    "monitoring_type": "Saved report and audit-log monitoring",
    "limitations": [
        "This is not live agent tracing.",
        "Report availability does not prove successful execution.",
        "Sandbox records do not represent real business actions."
    ]
}

st.download_button(
    label="Download Observability Summary",
    data=json.dumps(summary, indent=4),
    file_name="reclaim_observability_summary.json",
    mime="application/json"
)

st.caption(
    "RECLAIM AI | Agent Monitoring and Workflow Observability"
)
