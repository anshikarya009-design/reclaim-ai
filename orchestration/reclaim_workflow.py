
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

ROOT_CAUSE_FILE = (
    DATA_DIR / "root_cause_investigation.json"
)

INTERVENTION_FILE = (
    DATA_DIR / "intervention_strategy.json"
)

EXPERIMENT_FILE = (
    DATA_DIR / "experiment_impact_report.json"
)

ACTION_FILE = (
    BASE_DIR / "simulator" / "simulated_actions.json"
)

OUTPUT_FILE = (
    DATA_DIR / "reclaim_orchestration_report.json"
)


# ==========================================
# 2. SHARED WORKFLOW STATE
# ==========================================

class ReclaimState(TypedDict, total=False):

    root_cause: dict[str, Any]
    interventions: dict[str, Any]
    experiment: dict[str, Any]
    actions: dict[str, Any]

    completed_nodes: list[str]
    errors: list[str]

    workflow_status: str
    final_summary: dict[str, Any]


# ==========================================
# 3. COMMON JSON LOADER
# ==========================================

def load_report(file_path, report_name, state):

    if not file_path.exists():

        state["errors"].append(
            f"{report_name} report is missing: {file_path}"
        )

        return {}

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:

        state["errors"].append(
            f"Could not read {report_name}: {error}"
        )

        return {}


# ==========================================
# 4. ROOT CAUSE NODE
# ==========================================

def root_cause_node(state: ReclaimState):

    print("\n[LANGGRAPH] Running Root Cause node...")

    errors = list(state.get("errors", []))

    report = load_report(
        ROOT_CAUSE_FILE,
        "Root cause",
        {"errors": errors}
    )

    completed = list(state.get("completed_nodes", []))
    completed.append("root_cause")

    return {
        "root_cause": report,
        "errors": errors,
        "completed_nodes": completed
    }


# ==========================================
# 5. INTERVENTION NODE
# ==========================================

def intervention_node(state: ReclaimState):

    print("[LANGGRAPH] Running Intervention node...")

    errors = list(state.get("errors", []))

    report = load_report(
        INTERVENTION_FILE,
        "Intervention",
        {"errors": errors}
    )

    completed = list(state.get("completed_nodes", []))
    completed.append("intervention")

    return {
        "interventions": report,
        "errors": errors,
        "completed_nodes": completed
    }


# ==========================================
# 6. EXPERIMENT NODE
# ==========================================

def experiment_node(state: ReclaimState):

    print("[LANGGRAPH] Running Experiment node...")

    errors = list(state.get("errors", []))

    report = load_report(
        EXPERIMENT_FILE,
        "Experiment",
        {"errors": errors}
    )

    completed = list(state.get("completed_nodes", []))
    completed.append("experiment")

    return {
        "experiment": report,
        "errors": errors,
        "completed_nodes": completed
    }


# ==========================================
# 7. AUTONOMOUS ACTION NODE
# ==========================================

def action_node(state: ReclaimState):

    print("[LANGGRAPH] Running Autonomous Action node...")

    errors = list(state.get("errors", []))

    report = load_report(
        ACTION_FILE,
        "Sandbox action",
        {"errors": errors}
    )

    completed = list(state.get("completed_nodes", []))
    completed.append("autonomous_action")

    return {
        "actions": report,
        "errors": errors,
        "completed_nodes": completed
    }


# ==========================================
# 8. FINAL REPORT NODE
# ==========================================

def final_report_node(state: ReclaimState):

    print("[LANGGRAPH] Preparing unified report...")

    root_cause = state.get("root_cause", {})
    interventions = state.get("interventions", {})
    experiment = state.get("experiment", {})
    actions = state.get("actions", {})

    recommendations = interventions.get(
        "recommendations", []
    )

    sandbox_actions = actions.get("actions", [])

    summary = {
        "root_cause_report_loaded": bool(root_cause),

        "intervention_recommendations": len(
            recommendations
        ),

        "experiment_report_loaded": bool(experiment),

        "sandbox_actions_created": len(
            sandbox_actions
        ),

        "completed_nodes": state.get(
            "completed_nodes", []
        ),

        "errors": state.get("errors", [])
    }

    report = {
        "system": "RECLAIM AI",
        "workflow": "LangGraph Multi-Agent Orchestration",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),

        "workflow_status": (
            "COMPLETED WITH WARNINGS"
            if state.get("errors")
            else "COMPLETED"
        ),

        "summary": summary,

        "agent_reports": {
            "root_cause": root_cause,
            "interventions": interventions,
            "experiment": experiment,
            "actions": actions
        },

        "safety": {
            "environment": "Simulation only",
            "real_world_actions_executed": False,
            "human_approval_required": True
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

    print("\nUnified report saved successfully.")

    return {
        "final_summary": summary,
        "workflow_status": report["workflow_status"]
    }


# ==========================================
# 9. BUILD LANGGRAPH WORKFLOW
# ==========================================

def build_workflow():

    workflow = StateGraph(ReclaimState)

    workflow.add_node(
        "root_cause",
        root_cause_node
    )

    workflow.add_node(
        "intervention",
        intervention_node
    )

    workflow.add_node(
        "experiment",
        experiment_node
    )

    workflow.add_node(
        "autonomous_action",
        action_node
    )

    workflow.add_node(
        "final_report",
        final_report_node
    )

    workflow.add_edge(
        START,
        "root_cause"
    )

    workflow.add_edge(
        "root_cause",
        "intervention"
    )

    workflow.add_edge(
        "intervention",
        "experiment"
    )

    workflow.add_edge(
        "experiment",
        "autonomous_action"
    )

    workflow.add_edge(
        "autonomous_action",
        "final_report"
    )

    workflow.add_edge(
        "final_report",
        END
    )

    return workflow.compile()


# ==========================================
# 10. RUN WORKFLOW
# ==========================================

def main():

    print("\n" + "=" * 60)
    print("RECLAIM AI - LANGGRAPH ORCHESTRATION")
    print("=" * 60)

    app = build_workflow()

    initial_state = {
        "root_cause": {},
        "interventions": {},
        "experiment": {},
        "actions": {},
        "completed_nodes": [],
        "errors": [],
        "workflow_status": "RUNNING"
    }

    print("\nStarting multi-agent workflow...")

    result = app.invoke(initial_state)

    print("\n" + "=" * 60)
    print("WORKFLOW EXECUTION SUMMARY")
    print("=" * 60)

    print(
        "Status:",
        result.get("workflow_status")
    )

    print(
        "Completed nodes:",
        result.get("completed_nodes")
    )

    print(
        "Errors:",
        result.get("errors")
    )

    print(
        "\nFinal summary:",
        result.get("final_summary")
    )

    print("\nOutput file:", OUTPUT_FILE)

    print("\nDAY 27 COMPLETED")


if __name__ == "__main__":
    main()
