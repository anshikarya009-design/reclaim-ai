
from pathlib import Path
from datetime import datetime
import json
import csv


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

PROCESSED_DIR = BASE_DIR / "data" / "processed"
SIMULATOR_DIR = BASE_DIR / "simulator"

JSON_OUTPUT = PROCESSED_DIR / "agent_execution_trace.json"
CSV_OUTPUT = PROCESSED_DIR / "agent_execution_trace.csv"


# ==========================================
# 2. AGENT PIPELINE CONFIGURATION
# ==========================================

AGENT_PIPELINE = [
    {
        "name": "Customer Journey Detective",
        "file": "customer_journey_report.json",
        "role": "Reconstruct customer journeys"
    },
    {
        "name": "Cart Abandonment Investigator",
        "file": "cart_abandonment_investigation.json",
        "role": "Investigate cart abandonment"
    },
    {
        "name": "Return Prediction Agent",
        "file": "return_prediction_investigation.json",
        "role": "Identify potential return risks"
    },
    {
        "name": "Review Intelligence Agent",
        "file": "review_intelligence_investigation.json",
        "role": "Analyze customer reviews"
    },
    {
        "name": "Root Cause Investigator",
        "file": "root_cause_investigation.json",
        "role": "Connect evidence and identify root causes"
    },
    {
        "name": "Intervention Strategy Agent",
        "file": "intervention_strategy.json",
        "role": "Recommend business interventions"
    },
    {
        "name": "Experiment and Impact Agent",
        "file": "experiment_impact_report.json",
        "role": "Evaluate simulated experiment results"
    },
    {
        "name": "Human Approval",
        "file": "human_approval_report.json",
        "role": "Record human approval decisions"
    },
    {
        "name": "Integrated Workflow",
        "file": "integrated_workflow_report.json",
        "role": "Coordinate workflow outputs"
    },
    {
        "name": "Reliability Workflow",
        "file": "reliability_report.json",
        "role": "Track workflow reliability"
    },
    {
        "name": "Business Impact Simulator",
        "file": "business_impact_report.json",
        "role": "Estimate business scenario impact"
    }
]


# ==========================================
# 3. LOAD JSON REPORTS
# ==========================================

def load_json(path):

    if not path.exists():
        return None, "MISSING"

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file), "AVAILABLE"

    except (json.JSONDecodeError, OSError) as error:
        return None, f"INVALID: {error}"


# ==========================================
# 4. EXTRACT OBSERVABLE DECISIONS
# ==========================================

IMPORTANT_KEYWORDS = [
    "decision",
    "recommendation",
    "action",
    "status",
    "risk",
    "confidence",
    "reason",
    "root_cause",
    "intervention",
    "approval",
    "finding",
    "outcome",
    "strategy"
]


def extract_decisions(data, results=None, depth=0):

    if results is None:
        results = []

    if depth > 5 or len(results) >= 30:
        return results

    if isinstance(data, dict):

        for key, value in data.items():

            key_lower = str(key).lower()

            if any(
                keyword in key_lower
                for keyword in IMPORTANT_KEYWORDS
            ):

                if isinstance(value, (str, int, float, bool)):
                    results.append({
                        "field": str(key),
                        "value": str(value)[:300]
                    })

                elif isinstance(value, list):
                    results.append({
                        "field": str(key),
                        "value": f"List containing {len(value)} entries"
                    })

            if isinstance(value, (dict, list)):
                extract_decisions(
                    value,
                    results,
                    depth + 1
                )

    elif isinstance(data, list):

        for item in data[:20]:
            if isinstance(item, (dict, list)):
                extract_decisions(
                    item,
                    results,
                    depth + 1
                )

    return results


# ==========================================
# 5. GENERATE AGENT TRACE RECORDS
# ==========================================

def generate_agent_traces():

    traces = []

    for step, agent in enumerate(AGENT_PIPELINE, start=1):

        file_path = PROCESSED_DIR / agent["file"]

        data, status = load_json(file_path)

        decisions = []

        if status == "AVAILABLE":
            decisions = extract_decisions(data)

        if status == "AVAILABLE":

            if isinstance(data, dict):
                output_summary = (
                    f"JSON report with {len(data)} top-level fields"
                )

            elif isinstance(data, list):
                output_summary = (
                    f"JSON report containing {len(data)} records"
                )

            else:
                output_summary = "JSON report generated"

        else:
            output_summary = "No readable report available"

        traces.append({
            "trace_id": f"TRACE-{step:03d}",
            "sequence": step,
            "agent": agent["name"],
            "role": agent["role"],
            "record_type": "artifact_snapshot",
            "status": status,
            "output_file": agent["file"],
            "output_summary": output_summary,
            "observable_decisions": decisions
        })

    return traces


# ==========================================
# 6. ADD SANDBOX ACTION AUDIT EVENTS
# ==========================================

def load_action_audit_events():

    audit_path = PROCESSED_DIR / "action_audit_log.csv"

    if not audit_path.exists():
        return []

    events = []

    try:
        with open(
            audit_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for index, row in enumerate(reader, start=1):

                events.append({
                    "trace_id": f"ACTION-{index:03d}",
                    "sequence": len(AGENT_PIPELINE) + index,
                    "agent": "Autonomous Action Agent",
                    "role": "Sandbox action audit",
                    "record_type": "action_audit_event",
                    "status": "AUDIT_RECORD_AVAILABLE",
                    "output_file": "action_audit_log.csv",
                    "output_summary": json.dumps(
                        row,
                        ensure_ascii=False
                    ),
                    "observable_decisions": []
                })

    except (OSError, csv.Error) as error:
        print(f"Could not read action audit log: {error}")

    return events


# ==========================================
# 7. SAVE TRACE REPORTS
# ==========================================

def save_trace_reports(traces):

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report = {
        "project": "RECLAIM AI",
        "report_type": "Agent Decision and Execution Trace",
        "generated_at": datetime.now().isoformat(),
        "monitoring_type": "Saved artifact and audit-log snapshot",
        "total_trace_records": len(traces),
        "available_agent_reports": sum(
            1 for trace in traces
            if trace["status"] == "AVAILABLE"
        ),
        "missing_or_invalid_reports": sum(
            1 for trace in traces
            if trace["status"] != "AVAILABLE"
        ),
        "traces": traces,
        "limitations": [
            "This is a snapshot of saved reports, not live tracing.",
            "Pipeline sequence represents configured stage order.",
            "Extracted fields are observable output fields, not private reasoning.",
            "Audit records do not prove real customer-facing execution.",
            "Missing reports are recorded rather than fabricated."
        ]
    }

    with open(
        JSON_OUTPUT,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # CSV contains one row per trace event.
    csv_rows = []

    for trace in traces:

        csv_rows.append({
            "trace_id": trace["trace_id"],
            "sequence": trace["sequence"],
            "agent": trace["agent"],
            "role": trace["role"],
            "record_type": trace["record_type"],
            "status": trace["status"],
            "output_file": trace["output_file"],
            "output_summary": trace["output_summary"],
            "observable_decisions": json.dumps(
                trace["observable_decisions"],
                ensure_ascii=False
            )
        })

    fieldnames = [
        "trace_id",
        "sequence",
        "agent",
        "role",
        "record_type",
        "status",
        "output_file",
        "output_summary",
        "observable_decisions"
    ]

    with open(
        CSV_OUTPUT,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(csv_rows)

    return report


# ==========================================
# 8. MAIN EXECUTION
# ==========================================

def main():

    print("\n" + "=" * 60)
    print("RECLAIM AI - AGENT TRACE LOGGER")
    print("=" * 60)

    agent_traces = generate_agent_traces()

    action_events = load_action_audit_events()

    all_traces = agent_traces + action_events

    report = save_trace_reports(all_traces)

    print("\nAGENT TRACE STATUS")
    print("-" * 60)

    for trace in agent_traces:

        print(
            f"{trace['trace_id']} | "
            f"{trace['agent']} | "
            f"{trace['status']}"
        )

    print("\nSUMMARY")
    print("-" * 60)

    print(
        "Available agent reports:",
        report["available_agent_reports"]
    )

    print(
        "Missing or invalid reports:",
        report["missing_or_invalid_reports"]
    )

    print(
        "Total trace records:",
        report["total_trace_records"]
    )

    print(
        "Action audit events:",
        len(action_events)
    )

    print("\nOUTPUT FILES")
    print(JSON_OUTPUT)
    print(CSV_OUTPUT)

    print("\nAgent trace generation completed.")


if __name__ == "__main__":
    main()
