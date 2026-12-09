
from pathlib import Path
import json
import csv
from datetime import datetime


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "root_cause_investigation.json"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"

JSON_OUTPUT = OUTPUT_DIR / "intervention_strategy.json"
CSV_OUTPUT = OUTPUT_DIR / "intervention_strategy.csv"


# ==========================================
# 2. LOAD ROOT CAUSE REPORT
# ==========================================

def load_root_cause_report():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Root cause report not found: {INPUT_FILE}\n"
            "Please complete Day 23 first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# 3. EXTRACT TEXT FROM REPORT
# ==========================================

def extract_text(data):
    """Convert nested report data into searchable text."""

    if isinstance(data, dict):
        return " ".join(
            extract_text(key) + " " + extract_text(value)
            for key, value in data.items()
        )

    if isinstance(data, list):
        return " ".join(extract_text(item) for item in data)

    if data is None:
        return ""

    return str(data)


# ==========================================
# 4. INTERVENTION KNOWLEDGE BASE
# ==========================================

INTERVENTIONS = [
    {
        "theme": "Delivery Issues",
        "keywords": [
            "delivery", "late delivery", "delivery delay",
            "shipping delay", "logistics"
        ],
        "action": "Improve delivery tracking and proactively notify customers about delays.",
        "benefit": 5,
        "effort": 3,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Shipping Cost",
        "keywords": [
            "shipping cost", "freight", "shipping charge",
            "delivery charge"
        ],
        "action": "Display shipping charges earlier in the shopping journey and review shipping-cost transparency.",
        "benefit": 5,
        "effort": 2,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Payment Friction",
        "keywords": [
            "payment", "payment failure", "payment failed",
            "transaction"
        ],
        "action": "Investigate payment failures and simplify the payment process.",
        "benefit": 4,
        "effort": 3,
        "risk": 2,
        "confidence": "Medium"
    },
    {
        "theme": "Checkout Friction",
        "keywords": [
            "checkout", "checkout friction", "checkout attempts",
            "cart abandonment"
        ],
        "action": "Reduce unnecessary checkout steps and make the checkout process easier.",
        "benefit": 4,
        "effort": 3,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Product Information",
        "keywords": [
            "product description", "description mismatch",
            "product information", "size mismatch",
            "product details"
        ],
        "action": "Improve product descriptions, sizing information and product images.",
        "benefit": 5,
        "effort": 2,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Product Quality",
        "keywords": [
            "product quality", "quality issue", "defective",
            "damaged product"
        ],
        "action": "Review product quality complaints and investigate recurring supplier or manufacturing issues.",
        "benefit": 5,
        "effort": 4,
        "risk": 2,
        "confidence": "Medium"
    },
    {
        "theme": "Product Handling",
        "keywords": [
            "packaging", "handling", "damaged packaging",
            "packaging issue"
        ],
        "action": "Review packaging standards and handling procedures to reduce product damage.",
        "benefit": 4,
        "effort": 3,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Customer Service",
        "keywords": [
            "customer service", "support", "complaint resolution"
        ],
        "action": "Improve customer support response time and complaint resolution.",
        "benefit": 3,
        "effort": 2,
        "risk": 1,
        "confidence": "Medium"
    },
    {
        "theme": "Product Price",
        "keywords": [
            "price", "pricing", "expensive", "discount"
        ],
        "action": "Review pricing competitiveness and test non-discount improvements before offering discounts.",
        "benefit": 3,
        "effort": 2,
        "risk": 2,
        "confidence": "Low"
    }
]


# ==========================================
# 5. IDENTIFY ROOT CAUSE THEMES
# ==========================================

def identify_themes(report):
    searchable_text = extract_text(report).lower()

    identified = []

    for item in INTERVENTIONS:
        matched_keywords = [
            keyword
            for keyword in item["keywords"]
            if keyword.lower() in searchable_text
        ]

        if matched_keywords:
            identified.append({
                **item,
                "matched_keywords": matched_keywords
            })

    return identified


# ==========================================
# 6. PRIORITIZE INTERVENTIONS
# ==========================================

def calculate_priority(item):
    """
    Planning score only.
    This is not measured business impact or ROI.
    """

    score = (
        item["expected_benefit"] * 2
        + item["confidence_score"]
        - item["implementation_effort"]
        - item["business_risk"]
    )

    return score


def build_intervention_plan(identified):
    recommendations = []

    for item in identified:

        confidence_scores = {
            "High": 3,
            "Medium": 2,
            "Low": 1
        }

        recommendation = {
            "theme": item["theme"],
            "recommended_action": item["action"],
            "expected_benefit": item["benefit"],
            "implementation_effort": item["effort"],
            "business_risk": item["risk"],
            "confidence": item["confidence"],
            "matched_evidence_keywords": item["matched_keywords"],
            "approval_status": "Pending human approval",
            "priority_score": 0
        }

        recommendation["confidence_score"] = confidence_scores[
            item["confidence"]
        ]

        recommendation["priority_score"] = calculate_priority(
            recommendation
        )

        del recommendation["confidence_score"]

        recommendations.append(recommendation)

    recommendations.sort(
        key=lambda item: item["priority_score"],
        reverse=True
    )

    for index, item in enumerate(recommendations, start=1):
        item["priority_rank"] = index

        if index == 1:
            item["priority"] = "High"
        elif index <= 3:
            item["priority"] = "Medium"
        else:
            item["priority"] = "Low"

    return recommendations


# ==========================================
# 7. SAVE JSON REPORT
# ==========================================

def save_json(recommendations):
    report = {
        "agent": "Intervention Strategy Agent",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "total_recommendations": len(recommendations),
        "scoring_note": (
            "Priority scores are heuristic planning scores. "
            "They are not measured revenue impact, ROI, or causal effects."
        ),
        "execution_policy": (
            "No action is executed automatically. "
            "Every recommendation requires human approval."
        ),
        "recommendations": recommendations
    }

    with open(JSON_OUTPUT, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


# ==========================================
# 8. SAVE CSV REPORT
# ==========================================

def save_csv(recommendations):
    if not recommendations:
        return

    fieldnames = [
        "priority_rank",
        "priority",
        "theme",
        "recommended_action",
        "priority_score",
        "expected_benefit",
        "implementation_effort",
        "business_risk",
        "confidence",
        "matched_evidence_keywords",
        "approval_status"
    ]

    with open(
        CSV_OUTPUT,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()

        for item in recommendations:
            row = item.copy()

            row["matched_evidence_keywords"] = ", ".join(
                row["matched_evidence_keywords"]
            )

            writer.writerow(row)


# ==========================================
# 9. MAIN AGENT
# ==========================================

def main():
    print("\n" + "=" * 55)
    print("RECLAIM AI - INTERVENTION STRATEGY AGENT")
    print("=" * 55)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\nLoading root cause investigation...")
    report = load_root_cause_report()

    print("Identifying business problems...")
    identified = identify_themes(report)

    print("Generating intervention recommendations...")
    recommendations = build_intervention_plan(identified)

    save_json(recommendations)
    save_csv(recommendations)

    print("\nINTERVENTION RECOMMENDATIONS")
    print("-" * 55)

    if not recommendations:
        print(
            "No matching root cause themes were identified. "
            "Review the Day 23 report and evidence keywords."
        )

    for item in recommendations:
        print(f"\nRank: {item['priority_rank']}")
        print(f"Theme: {item['theme']}")
        print(f"Priority: {item['priority']}")
        print(f"Action: {item['recommended_action']}")
        print(f"Planning score: {item['priority_score']}")
        print(f"Approval: {item['approval_status']}")

    print("\n" + "=" * 55)
    print("DAY 24 COMPLETED")
    print("=" * 55)

    print(f"\nJSON saved: {JSON_OUTPUT}")
    print(f"CSV saved: {CSV_OUTPUT}")

    print(
        "\nNote: These are rule-based recommendations. "
        "Scores are planning estimates, not measured business results."
    )


if __name__ == "__main__":
    main()
