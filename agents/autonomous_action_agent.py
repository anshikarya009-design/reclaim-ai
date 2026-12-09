
from pathlib import Path
import json
import csv
from datetime import datetime


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"
SANDBOX_DIR = BASE_DIR / "simulator"

RECOMMENDATION_FILE = DATA_DIR / "intervention_strategy.json"
EXPERIMENT_FILE = DATA_DIR / "experiment_impact_report.json"

ACTION_JSON = SANDBOX_DIR / "simulated_actions.json"
AUDIT_CSV = DATA_DIR / "action_audit_log.csv"


# ==========================================
# 2. LOAD JSON FILE
# ==========================================

def load_json(file_path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# 3. VALIDATE RECOMMENDATIONS
# ==========================================

def validate_recommendations(recommendations):

    validated = []

    for item in recommendations:

        required_fields = [
            "theme",
            "recommended_action",
            "priority_score",
            "approval_status"
        ]

        missing = [
            field for field in required_fields
            if field not in item
        ]

        if missing:
            print(
                f"Skipping invalid recommendation. "
                f"Missing fields: {missing}"
            )
            continue

        validated.append(item)

    return validated


# ==========================================
# 4. CHECK EXPERIMENT EVIDENCE
# ==========================================

def check_experiment_evidence(experiment):

    limitations = experiment.get("limitations", [])

    data_type = (
        experiment.get("experiment_design", {})
        .get("data_type", "Unknown")
    )

    return {
        "experiment_available": True,
        "data_type": data_type,
        "synthetic_data": "synthetic" in data_type.lower(),
        "has_statistical_test": not any(
            "statistical significance" in str(item).lower()
            for item in limitations
        )
    }


# ==========================================
# 5. CREATE SANDBOX ACTIONS
# ==========================================

def create_sandbox_actions(recommendations, evidence):

    actions = []

    for index, item in enumerate(recommendations, start=1):

        action = {
            "action_id": f"RECLAIM-ACTION-{index:03d}",
            "theme": item["theme"],
            "action_description": item["recommended_action"],
            "priority_score": item["priority_score"],
            "decision": "REQUIRES HUMAN APPROVAL",
            "execution_status": "NOT EXECUTED",
            "experiment_data_type": evidence["data_type"],
            "evidence_is_synthetic": evidence["synthetic_data"],
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        # Synthetic experiment data cannot authorize
        # real-world execution.
        if evidence["synthetic_data"]:
            action["reason"] = (
                "Experiment uses synthetic data. "
                "Real-world execution is not permitted."
            )

        else:
            action["reason"] = (
                "Human approval and further validation required."
            )

        actions.append(action)

    return actions


# ==========================================
# 6. SAVE SANDBOX ACTIONS
# ==========================================

def save_actions(actions):

    SANDBOX_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report = {
        "system": "RECLAIM AI Autonomous Action Agent",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "environment": "SIMULATION ONLY",
        "total_actions": len(actions),
        "actions": actions
    }

    with open(
        ACTION_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# 7. CREATE AUDIT LOG
# ==========================================

def save_audit_log(actions):

    fields = [
        "action_id",
        "theme",
        "action_description",
        "priority_score",
        "decision",
        "execution_status",
        "evidence_is_synthetic",
        "reason",
        "created_at"
    ]

    with open(
        AUDIT_CSV,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(actions)


# ==========================================
# 8. MAIN AGENT
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("RECLAIM AI - AUTONOMOUS ACTION AGENT")
    print("=" * 55)

    print("\nLoading intervention recommendations...")

    recommendation_report = load_json(
        RECOMMENDATION_FILE
    )

    recommendations = recommendation_report.get(
        "recommendations", []
    )

    recommendations = validate_recommendations(
        recommendations
    )

    print("Loading experiment impact report...")

    experiment = load_json(
        EXPERIMENT_FILE
    )

    print("Checking experiment evidence...")

    evidence = check_experiment_evidence(
        experiment
    )

    print("Creating simulated actions...")

    actions = create_sandbox_actions(
        recommendations,
        evidence
    )

    print("Saving sandbox actions and audit log...")

    save_actions(actions)
    save_audit_log(actions)

    print("\nACTION SUMMARY")
    print("-" * 55)

    print("Total recommendations:", len(recommendations))
    print("Simulated actions created:", len(actions))
    print("Experiment data:", evidence["data_type"])

    for action in actions:

        print(
            f"\n{action['action_id']} | "
            f"{action['theme']}"
        )

        print("Decision:", action["decision"])
        print("Execution:", action["execution_status"])
        print("Reason:", action["reason"])

    print("\n" + "=" * 55)
    print("DAY 26 COMPLETED")
    print("=" * 55)

    print("\nSandbox output:", ACTION_JSON)
    print("Audit log:", AUDIT_CSV)

    print(
        "\nSAFETY: No real-world action was executed."
    )


if __name__ == "__main__":
    main()
