
from pathlib import Path
from typing import TypedDict, Any
from datetime import datetime
import json

from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"

ROOT_FILE = DATA_DIR / "root_cause_investigation.json"
INTERVENTION_FILE = DATA_DIR / "intervention_strategy.json"
EXPERIMENT_FILE = DATA_DIR / "experiment_impact_report.json"
ACTION_FILE = BASE_DIR / "simulator" / "simulated_actions.json"

OUTPUT_FILE = DATA_DIR / "reliability_report.json"


# ==========================================
# 2. SHARED STATE
# ==========================================

class ReliableState(TypedDict, total=False):

    current_node: str
    current_attempt: int
    max_attempts: int

    reports: dict[str, Any]
    errors: list[str]
    retry_log: list[dict]

    workflow_status: str


# ==========================================
# 3. REPORT CONFIGURATION
# ==========================================

REPORTS = {
    "root_cause": ROOT_FILE,
    "intervention": INTERVENTION_FILE,
    "experiment": EXPERIMENT_FILE,
    "actions": ACTION_FILE
}


# ==========================================
# 4. RELIABLE REPORT LOADER
# ==========================================

def load_report_node(state: ReliableState):

    node_name = state["current_node"]

    attempt = state.get("current_attempt", 1)

    file_path = REPORTS[node_name]

    print(
        f"\n[{node_name.upper()}] "
        f"Attempt {attempt}"
    )

    try:

        if not file_path.exists():

            raise FileNotFoundError(
                f"Missing file: {file_path}"
            )

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            report = json.load(file)

        if not isinstance(report, dict):
            raise ValueError(
                "Report must contain a JSON object."
            )

        reports = dict(state.get("reports", {}))
        reports[node_name] = report

        retry_log = list(state.get("retry_log", []))

        retry_log.append({
            "node": node_name,
            "attempt": attempt,
            "status": "SUCCESS",
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        })

        return {
            "reports": reports,
            "retry_log": retry_log,
            "errors": state.get("errors", []),
            "workflow_status": "RUNNING"
        }

    except (OSError, json.JSONDecodeError, ValueError) as error:

        print("Error:", error)

        errors = list(state.get("errors", []))

        errors.append(
            f"{node_name}, attempt {attempt}: {error}"
        )

        retry_log = list(state.get("retry_log", []))

        retry_log.append({
            "node": node_name,
            "attempt": attempt,
            "status": "FAILED",
            "error": str(error),
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        })

        return {
            "errors": errors,
            "retry_log": retry_log,
            "workflow_status": "RETRYING"
        }


# ==========================================
# 5. CONDITIONAL ROUTING
# ==========================================

def route_after_loading(state: ReliableState):

    node_name = state["current_node"]

    reports = state.get("reports", {})

    if node_name in reports:
        return "next"

    attempt = state.get("current_attempt", 1)

    max_attempts = state.get("max_attempts", 3)

    if attempt < max_attempts:
        return "retry"

    return "failed"


# ==========================================
# 6. RETRY NODE
# ==========================================

def retry_node(state: ReliableState):

    attempt = state.get("current_attempt", 1)

    print("\n[RECOVERY] Preparing retry...")

    return {
        "current_attempt": attempt + 1,
        "workflow_status": "RETRYING"
    }


# ==========================================
# 7. NEXT REPORT NODE
# ==========================================

def next_node(state: ReliableState):

    sequence = list(REPORTS.keys())

    current = state["current_node"]

    current_index = sequence.index(current)

    if current_index + 1 < len(sequence):

        next_name = sequence[current_index + 1]

        print(
            f"\n[WORKFLOW] Moving to {next_name}"
        )

        return {
            "current_node": next_name,
            "current_attempt": 1,
            "workflow_status": "RUNNING"
        }

    return {
        "workflow_status": "COMPLETED"
    }


# ==========================================
# 8. FAILURE NODE
# ==========================================

def failed_node(state: ReliableState):

    print(
        "\n[RECOVERY] Maximum attempts reached."
    )

    return {
        "workflow_status": "COMPLETED WITH ERRORS"
    }


# ==========================================
# 9. FINAL REPORT NODE
# ==========================================

def final_report_node(state: ReliableState):

    print("\n[FINAL] Creating reliability report...")

    reports = state.get("reports", {})

    summary = {
        "reports_loaded": len(reports),
        "total_reports": len(REPORTS),
        "successful_reports": list(reports.keys()),
        "total_attempts_recorded": len(
            state.get("retry_log", [])
        ),
        "total_errors": len(
            state.get("errors", [])
        )
    }

    report = {
        "system": "RECLAIM AI",
        "agent": "Reliability and Recovery Controller",

        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),

        "workflow_status": state.get(
            "workflow_status",
            "UNKNOWN"
        ),

        "summary": summary,

        "retry_log": state.get("retry_log", []),

        "errors": state.get("errors", []),

        "safety": {
            "real_world_actions_executed": False,
            "sandbox_only": True
        }
    }

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Reliability report saved.")

    return {}


# ==========================================
# 10. BUILD LANGGRAPH
# ==========================================

def build_workflow():

    workflow = StateGraph(ReliableState)

    workflow.add_node("load_report", load_report_node)
    workflow.add_node("retry", retry_node)
    workflow.add_node("next", next_node)
    workflow.add_node("failed", failed_node)
    workflow.add_node("final", final_report_node)

    workflow.add_edge(START, "load_report")

    workflow.add_conditional_edges(
        "load_report",
        route_after_loading,
        {
            "next": "next",
            "retry": "retry",
            "failed": "failed"
        }
    )

    workflow.add_edge("retry", "load_report")

    workflow.add_conditional_edges(
        "next",
        lambda state: (
            "load_report"
            if state.get("workflow_status") != "COMPLETED"
            else "final"
        ),
        {
            "load_report": "load_report",
            "final": "final"
        }
    )

    workflow.add_edge("failed", "final")
    workflow.add_edge("final", END)

    return workflow.compile()


# ==========================================
# 11. RUN WORKFLOW
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("RECLAIM AI - RELIABLE WORKFLOW")
    print("=" * 55)

    app = build_workflow()

    initial_state = {
        "current_node": "root_cause",
        "current_attempt": 1,
        "max_attempts": 3,
        "reports": {},
        "errors": [],
        "retry_log": [],
        "workflow_status": "RUNNING"
    }

    print("\nStarting reliability workflow...")

    result = app.invoke(initial_state)

    print("\n" + "=" * 55)
    print("RELIABILITY SUMMARY")
    print("=" * 55)

    print("Status:", result.get("workflow_status"))

    print(
        "Reports loaded:",
        len(result.get("reports", {}))
    )

    print(
        "Errors:",
        len(result.get("errors", []))
    )

    print("\nOutput:", OUTPUT_FILE)

    print("\nDAY 30 COMPLETED")


if __name__ == "__main__":
    main()
