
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

OUTPUT_FILE = DATA_DIR / "conditional_workflow_report.json"


# ==========================================
# 2. SHARED STATE
# ==========================================

class WorkflowState(TypedDict, total=False):

    root_cause: dict[str, Any]
    interventions: dict[str, Any]
    experiment: dict[str, Any]
    actions: dict[str, Any]

    errors: list[str]
    completed_nodes: list[str]

    next_step: str
    workflow_status: str
    decision_log: list[str]


# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================

def load_json(file_path):

    if not file_path.exists():
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


def add_completed(state, node_name):

    completed = list(state.get("completed_nodes", []))
    completed.append(node_name)

    return completed


# ==========================================
# 4. ROOT CAUSE NODE
# ==========================================

def root_cause_node(state):

    print("\n[ROOT CAUSE] Checking evidence...")

    report = load_json(ROOT_FILE)

    if not report:
        return {
            "root_cause": {},
            "errors": ["Root cause report is missing or invalid."],
            "next_step": "stop",
            "decision_log": ["Stopped because root cause evidence is unavailable."]
        }

    return {
        "root_cause": report,
        "completed_nodes": add_completed(
            state, "root_cause"
        ),
        "next_step": "continue",
        "decision_log": ["Root cause report loaded successfully."]
    }


# ==========================================
# 5. CONDITIONAL ROUTER
# ==========================================

def route_after_root(state):

    if state.get("next_step") == "stop":
        return "stop"

    return "intervention"


# ==========================================
# 6. INTERVENTION NODE
# ==========================================

def intervention_node(state):

    print("[INTERVENTION] Loading recommendations...")

    report = load_json(INTERVENTION_FILE)

    if report is None:
        return {
            "interventions": {},
            "errors": state.get("errors", []) + [
                "Intervention report is missing or invalid."
            ],
            "next_step": "stop",
            "decision_log": state.get("decision_log", []) + [
                "Stopped because intervention recommendations are unavailable."
            ]
        }

    recommendations = report.get("recommendations", [])

    if not recommendations:
        return {
            "interventions": report,
            "completed_nodes": add_completed(
                state, "intervention"
            ),
            "next_step": "no_recommendations",
            "decision_log": state.get("decision_log", []) + [
                "No recommendations found. Experiment will be skipped."
            ]
        }

    return {
        "interventions": report,
        "completed_nodes": add_completed(
            state, "intervention"
        ),
        "next_step": "continue",
        "decision_log": state.get("decision_log", []) + [
            f"{len(recommendations)} recommendations found."
        ]
    }


# ==========================================
# 7. CONDITIONAL ROUTER
# ==========================================

def route_after_intervention(state):

    if state.get("next_step") == "stop":
        return "stop"

    if state.get("next_step") == "no_recommendations":
        return "finish"

    return "experiment"


# ==========================================
# 8. EXPERIMENT NODE
# ==========================================

def experiment_node(state):

    print("[EXPERIMENT] Checking experiment evidence...")

    report = load_json(EXPERIMENT_FILE)

    if report is None:
        return {
            "experiment": {},
            "errors": state.get("errors", []) + [
                "Experiment report is missing or invalid."
            ],
            "next_step": "finish",
            "decision_log": state.get("decision_log", []) + [
                "Experiment unavailable. No new action will be created."
            ]
        }

    data_type = (
        report.get("experiment_design", {})
        .get("data_type", "Unknown")
    )

    return {
        "experiment": report,
        "completed_nodes": add_completed(
            state, "experiment"
        ),
        "next_step": "continue",
        "decision_log": state.get("decision_log", []) + [
            f"Experiment report loaded. Data type: {data_type}."
        ]
    }


# ==========================================
# 9. ACTION NODE
# ==========================================

def action_node(state):

    print("[ACTION] Checking sandbox action report...")

    report = load_json(ACTION_FILE)

    if report is None:
        return {
            "actions": {},
            "errors": state.get("errors", []) + [
                "Sandbox action report is missing or invalid."
            ],
            "decision_log": state.get("decision_log", []) + [
                "No sandbox action report available."
            ]
        }

    # This node only reads existing sandbox records.
    # It does not execute or approve any action.

    return {
        "actions": report,
        "completed_nodes": add_completed(
            state, "action"
        ),
        "decision_log": state.get("decision_log", []) + [
            "Existing sandbox actions loaded. No action executed."
        ]
    }


# ==========================================
# 10. FINAL REPORT NODE
# ==========================================

def final_node(state):

    print("[FINAL] Creating conditional workflow report...")

    errors = state.get("errors", [])

    report = {
        "system": "RECLAIM AI",
        "workflow": "Conditional LangGraph Workflow",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),

        "workflow_status": (
            "COMPLETED WITH WARNINGS"
            if errors else "COMPLETED"
        ),

        "completed_nodes": state.get(
            "completed_nodes", []
        ),

        "decision_log": state.get(
            "decision_log", []
        ),

        "errors": errors,

        "summary": {
            "recommendation_count": len(
                state.get("interventions", {}).get(
                    "recommendations", []
                )
            ),

            "experiment_loaded": bool(
                state.get("experiment")
            ),

            "sandbox_actions_loaded": len(
                state.get("actions", {}).get(
                    "actions", []
                )
            )
        },

        "safety": {
            "execution_environment": "Simulation only",
            "real_world_actions_executed": False,
            "human_approval_required": True
        }
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)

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

    print("Conditional workflow report saved.")

    return {
        "workflow_status": report["workflow_status"]
    }


# ==========================================
# 11. BUILD GRAPH
# ==========================================

def build_graph():

    workflow = StateGraph(WorkflowState)

    workflow.add_node("root_cause", root_cause_node)
    workflow.add_node("intervention", intervention_node)
    workflow.add_node("experiment", experiment_node)
    workflow.add_node("action", action_node)
    workflow.add_node("final", final_node)

    workflow.add_edge(START, "root_cause")

    workflow.add_conditional_edges(
        "root_cause",
        route_after_root,
        {
            "intervention": "intervention",
            "stop": "final"
        }
    )

    workflow.add_conditional_edges(
        "intervention",
        route_after_intervention,
        {
            "experiment": "experiment",
            "finish": "final",
            "stop": "final"
        }
    )

    workflow.add_edge("experiment", "action")
    workflow.add_edge("action", "final")
    workflow.add_edge("final", END)

    return workflow.compile()


# ==========================================
# 12. RUN WORKFLOW
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("RECLAIM AI - CONDITIONAL LANGGRAPH WORKFLOW")
    print("=" * 55)

    app = build_graph()

    initial_state = {
        "errors": [],
        "completed_nodes": [],
        "decision_log": [],
        "next_step": "continue"
    }

    result = app.invoke(initial_state)

    print("\nWORKFLOW SUMMARY")
    print("-" * 55)

    print("Status:", result.get("workflow_status"))
    print("Completed:", result.get("completed_nodes", []))
    print("Decisions:", result.get("decision_log", []))
    print("Errors:", result.get("errors", []))

    print("\nOutput:", OUTPUT_FILE)
    print("\nDAY 28 COMPLETED")


if __name__ == "__main__":
    main()
