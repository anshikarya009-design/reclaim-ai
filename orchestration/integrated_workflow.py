
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

PROCESSED_DIR = BASE_DIR / "data" / "processed"

INPUT_REPORTS = [
    PROCESSED_DIR / "customer_journey_report.json",
    PROCESSED_DIR / "cart_abandonment_investigation.json",
    PROCESSED_DIR / "return_prediction_investigation.json",
    PROCESSED_DIR / "review_intelligence_investigation.json",
    PROCESSED_DIR / "root_cause_investigation.json",
    PROCESSED_DIR / "intervention_strategy.json",
    PROCESSED_DIR / "experiment_impact_report.json",
    BASE_DIR / "simulator" / "simulated_actions.json",
]

RELIABILITY_REPORT = (
    PROCESSED_DIR / "reliability_report.json"
)

BUSINESS_IMPACT_REPORT = (
    PROCESSED_DIR / "business_impact_report.json"
)

FINAL_REPORT = (
    PROCESSED_DIR / "integrated_reclaim_report.json"
)


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def load_json(path):
    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        print(f"WARNING: Could not read {path.name}: {error}")
        return {}


def run_stage(stage_name, module_name, expected_output):
    print("\n" + "=" * 60)
    print(f"RUNNING: {stage_name}")
    print("=" * 60)

    try:
        result = subprocess.run(
            [sys.executable, "-m", module_name],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=180
        )

        if result.stdout:
            print(result.stdout)

        if result.stderr:
            print("ERROR / LOG OUTPUT:")
            print(result.stderr)

        output_exists = expected_output.exists()

        success = (
            result.returncode == 0
            and output_exists
        )

        return {
            "stage": stage_name,
            "module": module_name,
            "return_code": result.returncode,
            "output_file": str(expected_output.relative_to(BASE_DIR)),
            "output_created": output_exists,
            "status": "SUCCESS" if success else "FAILED",
        }

    except subprocess.TimeoutExpired:
        print(f"ERROR: {stage_name} exceeded the time limit.")

        return {
            "stage": stage_name,
            "module": module_name,
            "status": "TIMEOUT",
            "output_created": expected_output.exists(),
        }

    except OSError as error:
        print(f"ERROR: Could not start {stage_name}: {error}")

        return {
            "stage": stage_name,
            "module": module_name,
            "status": "FAILED",
            "error": str(error),
            "output_created": expected_output.exists(),
        }


# ==========================================
# 3. CHECK AGENT REPORTS
# ==========================================

def check_input_reports():
    print("\n" + "=" * 60)
    print("CHECKING EXISTING AGENT REPORTS")
    print("=" * 60)

    report_status = {}

    for path in INPUT_REPORTS:
        exists = path.exists()

        report_status[path.name] = (
            "AVAILABLE" if exists else "MISSING"
        )

        print(
            f"{path.name}: "
            f"{report_status[path.name]}"
        )

    return report_status


# ==========================================
# 4. RUN INTEGRATED WORKFLOW
# ==========================================

def run_integrated_workflow():

    print("\n")
    print("#" * 60)
    print("       RECLAIM AI - INTEGRATED WORKFLOW")
    print("#" * 60)

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Stage 1: Check reports
    input_status = check_input_reports()

    # Stage 2: Reliability workflow
    reliability_result = run_stage(
        "Reliability and Error Recovery",
        "orchestration.reliable_workflow",
        RELIABILITY_REPORT
    )

    # Stage 3: Business impact simulator
    impact_result = run_stage(
        "Business Impact Simulation",
        "simulator.business_impact_simulator",
        BUSINESS_IMPACT_REPORT
    )

    # Stage 4: Load final reports
    reliability_data = load_json(
        RELIABILITY_REPORT
    )

    impact_data = load_json(
        BUSINESS_IMPACT_REPORT
    )

    # Stage 5: Prepare integrated summary
    successful_inputs = sum(
        status == "AVAILABLE"
        for status in input_status.values()
    )

    total_inputs = len(input_status)

    stage_results = [
        reliability_result,
        impact_result
    ]

    successful_stages = sum(
        result["status"] == "SUCCESS"
        for result in stage_results
    )

    overall_status = (
        "COMPLETED"
        if successful_stages == len(stage_results)
        and successful_inputs == total_inputs
        else "COMPLETED WITH WARNINGS"
    )

    # Extract scenario ranking
    ranked_scenarios = impact_data.get(
        "ranked_scenarios", []
    )

    best_scenario = (
        ranked_scenarios[0]
        if ranked_scenarios
        else None
    )

    # ======================================
    # 6. CREATE FINAL INTEGRATED REPORT
    # ======================================

    final_report = {
        "project": "RECLAIM AI",
        "report_type": "Integrated Workflow Report",
        "generated_at": datetime.now().isoformat(),

        "overall_status": overall_status,

        "input_report_summary": {
            "total_reports": total_inputs,
            "available_reports": successful_inputs,
            "missing_reports": total_inputs - successful_inputs,
            "details": input_status,
        },

        "workflow_stages": stage_results,

        "reliability_summary": {
            "report_generated": bool(reliability_data),
            "report_path": str(
                RELIABILITY_REPORT.relative_to(BASE_DIR)
            ),
        },

        "business_impact_summary": {
            "report_generated": bool(impact_data),
            "currency": impact_data.get("currency", "BRL"),
            "scenario_count": len(
                impact_data.get("scenarios", [])
            ),
            "best_scenario": best_scenario,
        },

        "safety_and_limitations": [
            "Existing agent reports are reused, not regenerated.",
            "Business impact values are illustrative estimates.",
            "Synthetic data is not verified customer behaviour.",
            "No real customer, payment or store actions are executed.",
            "Human approval remains necessary for consequential actions.",
        ],
    }

    with open(
        FINAL_REPORT,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            final_report,
            file,
            indent=4
        )

    # ======================================
    # 7. DISPLAY FINAL STATUS
    # ======================================

    print("\n" + "#" * 60)
    print("           INTEGRATED WORKFLOW SUMMARY")
    print("#" * 60)

    print(f"\nOverall status: {overall_status}")

    print(
        f"Input reports available: "
        f"{successful_inputs}/{total_inputs}"
    )

    print(
        f"Successful workflow stages: "
        f"{successful_stages}/{len(stage_results)}"
    )

    if best_scenario:
        print(
            "\nHighest-ranked scenario: "
            f"{best_scenario.get('scenario', 'Not available')}"
        )

        print(
            "Estimated incremental retained revenue: "
            f"R$ {best_scenario.get('incremental_retained_revenue', 0):,.2f}"
        )

    print("\nFinal report created:")
    print(FINAL_REPORT)

    print("\n" + "#" * 60)
    print("RECLAIM AI INTEGRATED WORKFLOW FINISHED")
    print("#" * 60)


if __name__ == "__main__":
    run_integrated_workflow()
