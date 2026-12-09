
from pathlib import Path
from typing import TypedDict, Any
from datetime import datetime
import json

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"

INPUT_FILE = DATA_DIR / "intervention_strategy.json"

OUTPUT_FILE = DATA_DIR / "human_approval_report.json"


# ==========================================
# 2. SHARED STATE
# ==========================================

class ApprovalState(TypedDict, total=False):

    proposal: dict[str, Any]
    approval_decision: str
    approval_status: str
    decision_reason: str
    workflow_status: str


# ==========================================
# 3. LOAD RECOMMENDATIONS
# ==========================================

def load_recommendations():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "intervention_strategy.json not found. "
            "Complete Day 24 first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    return report.get("recommendations", [])


# ==========================================
# 4. PREPARE ACTION PROPOSAL
# ==========================================

def prepare_proposal(state: ApprovalState):

    print("\n[AI] Preparing action proposal...")

    recommendations = load_recommendations()

    if not recommendations:

        return {
            "proposal": {},
            "approval_status": "NO ACTION AVAILABLE",
            "workflow_status": "COMPLETED"
        }

    # Select the highest-ranked recommendation
    selected = recommendations[0]

    proposal = {
        "action_id": "RECLAIM-APPROVAL-001",
        "theme": selected["theme"],
        "recommended_action": selected["recommended_action"],
        "priority": selected.get("priority", "Not specified"),
        "priority_score": selected.get("priority_score", 0),
        "environment": "SIMULATION ONLY"
    }

    print("\n[AI] Action proposal created.")

    return {
        "proposal": proposal
    }


# ==========================================
# 5. HUMAN APPROVAL NODE
# ==========================================

def human_approval_node(state: ApprovalState):

    proposal = state.get("proposal", {})

    if not proposal:
        return {
            "approval_status": "NOT REQUIRED",
            "decision_reason": "No action proposal was available."
        }

    print("\n[HUMAN APPROVAL] Waiting for decision...")

    # Pause workflow and request a human decision.
    # LangGraph resumes this node using Command(resume=...).

    decision = interrupt({
        "message": "Human approval is required.",
        "action": proposal,
        "allowed_decisions": ["approve", "reject"]
    })

    decision = str(decision).strip().lower()

    if decision == "approve":

        return {
            "approval_decision": "APPROVED",
            "approval_status": "APPROVED FOR SANDBOX SIMULATION",
            "decision_reason": "Human approved the proposed action."
        }

    return {
        "approval_decision": "REJECTED",
        "approval_status": "REJECTED",
        "decision_reason": "Human rejected the proposed action."
    }


# ==========================================
# 6. FINAL REPORT NODE
# ==========================================

def final_report_node(state: ApprovalState):

    print("\n[AI] Generating approval report...")

    proposal = state.get("proposal", {})

    report = {
        "system": "RECLAIM AI",
        "agent": "Human Approval Controller",

        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),

        "proposal": proposal,

        "approval_decision": state.get(
            "approval_decision",
            "NOT REVIEWED"
        ),

        "approval_status": state.get(
            "approval_status",
            "PENDING"
        ),

        "decision_reason": state.get(
            "decision_reason",
            "No decision recorded."
        ),

        "safety": {
            "real_world_execution": False,
            "sandbox_simulation_only": True,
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

    print("Approval report saved.")

    return {
        "workflow_status": "COMPLETED"
    }


# ==========================================
# 7. BUILD LANGGRAPH WORKFLOW
# ==========================================

def build_workflow():

    workflow = StateGraph(ApprovalState)

    workflow.add_node(
        "prepare_proposal",
        prepare_proposal
    )

    workflow.add_node(
        "human_approval",
        human_approval_node
    )

    workflow.add_node(
        "final_report",
        final_report_node
    )

    workflow.add_edge(
        START,
        "prepare_proposal"
    )

    workflow.add_edge(
        "prepare_proposal",
        "human_approval"
    )

    workflow.add_edge(
        "human_approval",
        "final_report"
    )

    workflow.add_edge(
        "final_report",
        END
    )

    # MemorySaver stores workflow state during this run.
    memory = MemorySaver()

    return workflow.compile(
        checkpointer=memory
    )


# ==========================================
# 8. RUN WORKFLOW
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("RECLAIM AI - HUMAN APPROVAL WORKFLOW")
    print("=" * 55)

    app = build_workflow()

    config = {
        "configurable": {
            "thread_id": "reclaim-approval-day29"
        }
    }

    initial_state = {}

    print("\nStarting approval workflow...")

    result = app.invoke(
        initial_state,
        config=config
    )

    # Check whether LangGraph paused for approval.
    interruptions = result.get("__interrupt__", [])

    if interruptions:

        approval_request = interruptions[0].value

        print("\n" + "-" * 55)
        print("ACTION REQUIRES YOUR APPROVAL")
        print("-" * 55)

        print(
            "\nTheme:",
            approval_request["action"]["theme"]
        )

        print(
            "\nProposed action:",
            approval_request["action"]["recommended_action"]
        )

        print(
            "\nPriority:",
            approval_request["action"]["priority"]
        )

        while True:

            decision = input(
                "\nType APPROVE or REJECT: "
            ).strip().lower()

            if decision in ["approve", "reject"]:
                break

            print("Invalid choice. Type APPROVE or REJECT.")

        print("\nResuming LangGraph workflow...")

        result = app.invoke(
            Command(resume=decision),
            config=config
        )

    else:

        print("\nNo approval was required.")

    print("\n" + "=" * 55)
    print("APPROVAL WORKFLOW RESULT")
    print("=" * 55)

    print(
        "Decision:",
        result.get("approval_decision", "NOT REVIEWED")
    )

    print(
        "Status:",
        result.get("approval_status", "NOT AVAILABLE")
    )

    print("\nOutput:", OUTPUT_FILE)

    print("\nDAY 29 COMPLETED")


if __name__ == "__main__":
    main()
