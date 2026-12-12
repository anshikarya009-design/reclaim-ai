
from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

TRACE_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "agent_execution_trace.json"
)

st.set_page_config(
    page_title="RECLAIM AI | Agent Trace Explorer",
    page_icon="🔍",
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
# 3. LOAD TRACE DATA
# ==========================================

@st.cache_data
def load_trace_data():

    if not TRACE_FILE.exists():
        return None

    try:
        with open(TRACE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


report = load_trace_data()


# ==========================================
# 4. HEADER
# ==========================================

st.title("🔍 RECLAIM AI — Agent Trace Explorer")

st.write(
    "Explore saved agent outputs, observable decisions, "
    "workflow statuses and sandbox audit events."
)

if report is None:
    st.error("Agent trace report was not found or could not be read.")
    st.info(
        "First run: python -m orchestration.agent_trace_logger"
    )
    st.stop()


# ==========================================
# 5. METRICS
# ==========================================

traces = report.get("traces", [])

agent_traces = [
    trace for trace in traces
    if trace.get("record_type") == "artifact_snapshot"
]

action_traces = [
    trace for trace in traces
    if trace.get("record_type") == "action_audit_event"
]

available = sum(
    trace.get("status") == "AVAILABLE"
    for trace in agent_traces
)

missing = len(agent_traces) - available

st.divider()
st.subheader("Trace Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Agent Stages", len(agent_traces))
col2.metric("Available Reports", available)
col3.metric("Missing Reports", missing)
col4.metric("Action Audit Events", len(action_traces))


# ==========================================
# 6. AGENT STATUS TABLE
# ==========================================

st.divider()
st.subheader("Agent Pipeline Status")

if agent_traces:

    status_df = pd.DataFrame([
        {
            "Sequence": trace.get("sequence"),
            "Agent": trace.get("agent"),
            "Role": trace.get("role"),
            "Status": trace.get("status"),
            "Output File": trace.get("output_file")
        }
        for trace in agent_traces
    ])

    st.dataframe(
        status_df,
        use_container_width=True,
        hide_index=True
    )

    status_counts = (
        status_df["Status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = ["Status", "Count"]

    fig_status = px.bar(
        status_counts,
        x="Status",
        y="Count",
        color="Status",
        text="Count",
        title="Agent Report Availability"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

else:
    st.info("No agent trace records found.")


# ==========================================
# 7. INDIVIDUAL AGENT TRACE
# ==========================================

st.divider()
st.subheader("Individual Agent Trace Explorer")

if agent_traces:

    agent_names = [
        trace.get("agent")
        for trace in agent_traces
    ]

    selected_agent = st.selectbox(
        "Select an agent",
        agent_names
    )

    selected_trace = next(
        trace for trace in agent_traces
        if trace.get("agent") == selected_agent
    )

    st.markdown(f"### {selected_agent}")

    col1, col2 = st.columns(2)

    col1.write(
        f"**Status:** {selected_trace.get('status')}"
    )

    col2.write(
        f"**Output:** {selected_trace.get('output_file')}"
    )

    st.write(
        f"**Role:** {selected_trace.get('role')}"
    )

    st.write(
        f"**Summary:** {selected_trace.get('output_summary')}"
    )

    decisions = selected_trace.get(
        "observable_decisions", []
    )

    st.markdown("#### Observable Output Fields")

    if decisions:

        decision_df = pd.DataFrame(decisions)

        st.dataframe(
            decision_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No matching decision-like fields were extracted "
            "from this report."
        )


# ==========================================
# 8. ACTION AUDIT EXPLORER
# ==========================================

st.divider()
st.subheader("Sandbox Action Trace Explorer")

if action_traces:

    action_df = pd.DataFrame([
        {
            "Trace ID": trace.get("trace_id"),
            "Sequence": trace.get("sequence"),
            "Agent": trace.get("agent"),
            "Status": trace.get("status"),
            "Action Details": trace.get("output_summary")
        }
        for trace in action_traces
    ])

    st.dataframe(
        action_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info(
        "No action audit events were found in the trace report."
    )


# ==========================================
# 9. EXECUTION SEQUENCE
# ==========================================

st.divider()
st.subheader("Configured Agent Pipeline Sequence")

if agent_traces:

    sequence_df = status_df.sort_values("Sequence")

    fig_sequence = px.scatter(
        sequence_df,
        x="Sequence",
        y="Agent",
        color="Status",
        hover_data=["Role", "Output File"],
        title="Configured Pipeline Stages"
    )

    st.plotly_chart(
        fig_sequence,
        use_container_width=True
    )

    st.caption(
        "This shows the configured stage order, not measured "
        "execution timestamps or actual runtime duration."
    )


# ==========================================
# 10. TRACE DETAILS
# ==========================================

st.divider()

with st.expander("View Complete Trace JSON"):

    st.json(report)


# ==========================================
# 11. DOWNLOAD
# ==========================================

st.download_button(
    label="Download Agent Trace Report",
    data=json.dumps(report, indent=4),
    file_name="reclaim_agent_trace_report.json",
    mime="application/json"
)


# ==========================================
# 12. FOOTER
# ==========================================

st.caption(
    "RECLAIM AI | Agent Trace and Observability"
)

st.info(
    "This dashboard reads saved trace snapshots. "
    "It does not provide live execution tracing or "
    "private model reasoning."
)
