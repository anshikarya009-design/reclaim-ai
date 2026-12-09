
from pathlib import Path
import pandas as pd
import json
from datetime import datetime

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data" / "processed"
INPUT_FILE = OUTPUT_DIR / "intervention_strategy.json"

CSV_OUTPUT = OUTPUT_DIR / "experiment_results.csv"
JSON_OUTPUT = OUTPUT_DIR / "experiment_impact_report.json"


# ==========================================
# 2. LOAD RECOMMENDATIONS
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
# 3. GENERATE SYNTHETIC EXPERIMENT DATA
# ==========================================

def generate_experiment_data():

    # Reproducible simulated experiment
    data = []

    # 500 customers in each group
    for group, conversions in [
        ("Control", 150),
        ("Treatment", 190)
    ]:

        for customer_id in range(500):

            converted = 1 if customer_id < conversions else 0

            data.append({
                "customer_id": f"{group}_{customer_id + 1}",
                "experiment_group": group,
                "converted": converted
            })

    return pd.DataFrame(data)


# ==========================================
# 4. ANALYZE EXPERIMENT
# ==========================================

def analyze_experiment(df):

    results = []

    for group in ["Control", "Treatment"]:

        group_data = df[
            df["experiment_group"] == group
        ]

        total_customers = len(group_data)
        conversions = int(group_data["converted"].sum())

        conversion_rate = (
            conversions / total_customers
        ) * 100 if total_customers else 0

        results.append({
            "experiment_group": group,
            "total_customers": total_customers,
            "conversions": conversions,
            "conversion_rate_percent": round(
                conversion_rate, 2
            )
        })

    return results


# ==========================================
# 5. CALCULATE EXPERIMENT IMPACT
# ==========================================

def calculate_impact(results):

    control = next(
        item for item in results
        if item["experiment_group"] == "Control"
    )

    treatment = next(
        item for item in results
        if item["experiment_group"] == "Treatment"
    )

    absolute_lift = (
        treatment["conversion_rate_percent"]
        - control["conversion_rate_percent"]
    )

    relative_lift = (
        absolute_lift / control["conversion_rate_percent"]
    ) * 100 if control["conversion_rate_percent"] else 0

    return {
        "control_conversion_rate": control[
            "conversion_rate_percent"
        ],
        "treatment_conversion_rate": treatment[
            "conversion_rate_percent"
        ],
        "absolute_lift_percentage_points": round(
            absolute_lift, 2
        ),
        "relative_lift_percent": round(
            relative_lift, 2
        ),
        "additional_conversions_in_sample": (
            treatment["conversions"] - control["conversions"]
        )
    }


# ==========================================
# 6. GENERATE EXPERIMENT REPORT
# ==========================================

def generate_report(recommendations, results, impact):

    selected_action = (
        recommendations[0]["recommended_action"]
        if recommendations else
        "Test a general checkout improvement"
    )

    return {
        "agent": "Experiment and Impact Agent",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "experiment_name": "Checkout Improvement Experiment",
        "intervention_tested": selected_action,
        "experiment_design": {
            "control_group": "Existing customer experience",
            "treatment_group": "Customer experience with intervention",
            "allocation": "50% control and 50% treatment",
            "data_type": "Synthetic demonstration data"
        },
        "group_results": results,
        "impact_analysis": impact,
        "interpretation": (
            "The synthetic treatment group has a higher "
            "conversion rate in this demonstration. "
            "This does not establish real-world effectiveness."
        ),
        "deployment_status": "Not approved for deployment",
        "limitations": [
            "Data is simulated, not collected from real customers.",
            "No statistical significance test is performed.",
            "No causal business impact is established.",
            "A real experiment requires random assignment and adequate sample size."
        ]
    }


# ==========================================
# 7. SAVE OUTPUTS
# ==========================================

def save_outputs(df, report):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        CSV_OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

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


# ==========================================
# 8. MAIN
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("RECLAIM AI - EXPERIMENT & IMPACT AGENT")
    print("=" * 55)

    print("\nLoading intervention recommendations...")
    recommendations = load_recommendations()

    print("Generating synthetic experiment...")
    df = generate_experiment_data()

    print("Analyzing control and treatment groups...")
    results = analyze_experiment(df)

    print("Calculating conversion impact...")
    impact = calculate_impact(results)

    report = generate_report(
        recommendations,
        results,
        impact
    )

    save_outputs(df, report)

    print("\nEXPERIMENT RESULTS")
    print("-" * 55)

    for result in results:
        print(
            f"{result['experiment_group']}: "
            f"{result['conversion_rate_percent']}% "
            f"conversion rate"
        )

    print("\nIMPACT ANALYSIS")
    print("-" * 55)

    print(
        "Absolute lift:",
        impact["absolute_lift_percentage_points"],
        "percentage points"
    )

    print(
        "Relative lift:",
        impact["relative_lift_percent"],
        "%"
    )

    print(
        "\nAdditional conversions in sample:",
        impact["additional_conversions_in_sample"]
    )

    print("\n" + "=" * 55)
    print("DAY 25 COMPLETED")
    print("=" * 55)

    print("\nCSV:", CSV_OUTPUT)
    print("JSON:", JSON_OUTPUT)

    print(
        "\nIMPORTANT: These are synthetic demonstration results, "
        "not real business impact."
    )


if __name__ == "__main__":
    main()
