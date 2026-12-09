
import json
import csv
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SIMULATOR_DIR = BASE_DIR / "simulator"

INTERVENTION_FILE = PROCESSED_DIR / "intervention_strategy.json"
EXPERIMENT_FILE = PROCESSED_DIR / "experiment_impact_report.json"

JSON_OUTPUT = PROCESSED_DIR / "business_impact_report.json"
CSV_OUTPUT = PROCESSED_DIR / "business_impact_comparison.csv"


# ==========================================
# 2. EDITABLE BUSINESS ASSUMPTIONS
# ==========================================
# These are illustrative assumptions.
# They are NOT verified real-world business results.

BASELINE_SESSIONS = 10000
BASELINE_CONVERSION_RATE = 0.30
AVERAGE_ORDER_VALUE = 150.0
BASELINE_RETURN_RATE = 0.12

# Currency is BRL because the Olist dataset uses
# Brazilian Real (R$).

SCENARIOS = [
    {
        "name": "Shipping Cost Transparency",
        "description": "Show shipping charges earlier in the shopping journey.",
        "conversion_lift": 0.04,
        "return_rate_reduction": 0.00,
        "cost_per_session": 0.50,
    },
    {
        "name": "Improved Product Information",
        "description": "Improve product descriptions, images and size information.",
        "conversion_lift": 0.06,
        "return_rate_reduction": 0.02,
        "cost_per_session": 0.35,
    },
    {
        "name": "Simplified Checkout",
        "description": "Reduce unnecessary checkout steps and friction.",
        "conversion_lift": 0.08,
        "return_rate_reduction": 0.00,
        "cost_per_session": 0.40,
    },
]


# ==========================================
# 3. LOAD EXISTING PROJECT REPORTS
# ==========================================

def load_json_file(file_path):
    if not file_path.exists():
        print(f"WARNING: File not found: {file_path}")
        return {}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError) as error:
        print(f"WARNING: Could not read {file_path.name}: {error}")
        return {}


def count_recommendations(data):
    """Count recommendation-like entries in the intervention report."""

    if isinstance(data, list):
        return len(data)

    if isinstance(data, dict):
        for key, value in data.items():
            if "recommend" in key.lower() and isinstance(value, list):
                return len(value)

        total = 0
        for value in data.values():
            if isinstance(value, list):
                total += len(value)
        return total

    return 0


# ==========================================
# 4. CALCULATE BASELINE PERFORMANCE
# ==========================================

def calculate_baseline():
    orders = round(
        BASELINE_SESSIONS * BASELINE_CONVERSION_RATE
    )

    gross_revenue = orders * AVERAGE_ORDER_VALUE

    returned_revenue = (
        gross_revenue * BASELINE_RETURN_RATE
    )

    retained_revenue = gross_revenue - returned_revenue

    return {
        "scenario": "Baseline - No Intervention",
        "sessions": BASELINE_SESSIONS,
        "conversion_rate": BASELINE_CONVERSION_RATE,
        "orders": orders,
        "average_order_value": AVERAGE_ORDER_VALUE,
        "gross_revenue": round(gross_revenue, 2),
        "return_rate": BASELINE_RETURN_RATE,
        "estimated_returned_revenue": round(returned_revenue, 2),
        "intervention_cost": 0.0,
        "estimated_retained_revenue": round(retained_revenue, 2),
        "incremental_retained_revenue": 0.0,
    }


# ==========================================
# 5. SIMULATE EACH INTERVENTION
# ==========================================

def simulate_scenario(scenario, baseline):
    new_conversion_rate = min(
        BASELINE_CONVERSION_RATE + scenario["conversion_lift"],
        1.0
    )

    new_return_rate = max(
        BASELINE_RETURN_RATE - scenario["return_rate_reduction"],
        0.0
    )

    estimated_orders = round(
        BASELINE_SESSIONS * new_conversion_rate
    )

    gross_revenue = (
        estimated_orders * AVERAGE_ORDER_VALUE
    )

    estimated_returned_revenue = (
        gross_revenue * new_return_rate
    )

    intervention_cost = (
        BASELINE_SESSIONS * scenario["cost_per_session"]
    )

    retained_revenue = (
        gross_revenue
        - estimated_returned_revenue
        - intervention_cost
    )

    incremental_revenue = (
        retained_revenue
        - baseline["estimated_retained_revenue"]
    )

    return {
        "scenario": scenario["name"],
        "description": scenario["description"],
        "sessions": BASELINE_SESSIONS,
        "conversion_rate": round(new_conversion_rate, 4),
        "orders": estimated_orders,
        "average_order_value": AVERAGE_ORDER_VALUE,
        "gross_revenue": round(gross_revenue, 2),
        "return_rate": round(new_return_rate, 4),
        "estimated_returned_revenue": round(
            estimated_returned_revenue, 2
        ),
        "intervention_cost": round(intervention_cost, 2),
        "estimated_retained_revenue": round(
            retained_revenue, 2
        ),
        "incremental_retained_revenue": round(
            incremental_revenue, 2
        ),
    }


# ==========================================
# 6. RUN BUSINESS IMPACT SIMULATION
# ==========================================

def run_simulation():
    print("\n" + "=" * 60)
    print("RECLAIM AI - BUSINESS IMPACT SIMULATOR")
    print("=" * 60)

    intervention_data = load_json_file(INTERVENTION_FILE)
    experiment_data = load_json_file(EXPERIMENT_FILE)

    recommendation_count = count_recommendations(
        intervention_data
    )

    print("\nProject reports loaded:")
    print(f"Intervention report available: {bool(intervention_data)}")
    print(f"Experiment report available: {bool(experiment_data)}")
    print(f"Recommendation entries detected: {recommendation_count}")

    baseline = calculate_baseline()

    results = [baseline]

    for scenario in SCENARIOS:
        result = simulate_scenario(scenario, baseline)
        results.append(result)

    # Sort interventions by incremental retained revenue.
    ranked_scenarios = sorted(
        results[1:],
        key=lambda item: item["incremental_retained_revenue"],
        reverse=True
    )

    print("\nBASELINE PERFORMANCE")
    print("-" * 60)
    print(f"Sessions: {baseline['sessions']:,}")
    print(f"Conversion rate: {baseline['conversion_rate']:.1%}")
    print(f"Orders: {baseline['orders']:,}")
    print(
        f"Estimated retained revenue: "
        f"R$ {baseline['estimated_retained_revenue']:,.2f}"
    )

    print("\nINTERVENTION COMPARISON")
    print("-" * 60)

    for index, result in enumerate(ranked_scenarios, start=1):
        print(f"\n{index}. {result['scenario']}")
        print(f"   Conversion rate: {result['conversion_rate']:.1%}")
        print(f"   Estimated orders: {result['orders']:,}")
        print(
            f"   Incremental retained revenue: "
            f"R$ {result['incremental_retained_revenue']:,.2f}"
        )
        print(
            f"   Intervention cost: "
            f"R$ {result['intervention_cost']:,.2f}"
        )

    # ======================================
    # 7. SAVE CSV REPORT
    # ======================================

    CSV_OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(dict.fromkeys(
    key for row in results for key in row.keys()
    ))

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
        writer.writerows(results)

    # ======================================
    # 8. SAVE JSON REPORT
    # ======================================

    report = {
        "project": "RECLAIM AI",
        "report_type": "Business Impact Scenario Simulation",
        "generated_at": datetime.now().isoformat(),
        "currency": "BRL",
        "data_type": "Illustrative scenario estimates",
        "assumptions": {
            "sessions": BASELINE_SESSIONS,
            "baseline_conversion_rate": BASELINE_CONVERSION_RATE,
            "average_order_value": AVERAGE_ORDER_VALUE,
            "baseline_return_rate": BASELINE_RETURN_RATE,
            "note": (
                "All scenario inputs are editable assumptions. "
                "Results are estimates, not measured business outcomes."
            ),
        },
        "project_context": {
            "intervention_report_loaded": bool(intervention_data),
            "experiment_report_loaded": bool(experiment_data),
            "recommendation_entries_detected": recommendation_count,
        },
        "baseline": baseline,
        "scenarios": results[1:],
        "ranked_scenarios": ranked_scenarios,
        "limitations": [
            "Scenario conversion lifts are assumed, not proven.",
            "Return-rate reductions are assumed, not verified.",
            "Average order value is an illustrative input.",
            "Returned revenue is estimated using the assumed return rate.",
            "No causal business impact can be claimed from this simulation.",
        ],
    }

    with open(
        JSON_OUTPUT,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 60)
    print("SIMULATION COMPLETED SUCCESSFULLY")
    print("=" * 60)
    print(f"CSV report: {CSV_OUTPUT}")
    print(f"JSON report: {JSON_OUTPUT}")
    print("\nRemember: These are scenario estimates, not actual results.")


if __name__ == "__main__":
    run_simulation()
