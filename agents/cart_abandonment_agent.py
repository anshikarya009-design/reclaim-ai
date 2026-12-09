
from pathlib import Path
import json
import pandas as pd
import joblib


# =========================================================
# 1. PROJECT PATHS AND CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "synthetic" / "cart_abandonment_data.csv"
MODEL_PATH = BASE_DIR / "ml" / "models" / "cart_abandonment_model.joblib"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


FEATURES = [
    "product_views",
    "session_duration_minutes",
    "cart_value",
    "shipping_cost",
    "delivery_days",
    "checkout_attempts",
    "payment_failed",
    "discount_shown",
    "previous_orders",
    "device_type",
]


# =========================================================
# 2. LOAD DATA AND MODEL
# =========================================================

def load_resources():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cart dataset not found: {DATA_PATH}"
        )

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Cart prediction model not found: {MODEL_PATH}"
        )

    data = pd.read_csv(DATA_PATH)
    model = joblib.load(MODEL_PATH)

    missing_columns = [
        column for column in FEATURES
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Dataset is missing these columns: {missing_columns}"
        )

    return data, model


# =========================================================
# 3. INVESTIGATION TOOLS
# =========================================================

def analyze_session_details(session):
    """Tool 1: Understand the customer's shopping activity."""

    return {
        "session_id": str(session["session_id"]),
        "product_views": int(session["product_views"]),
        "session_duration_minutes": float(
            session["session_duration_minutes"]
        ),
        "cart_value": round(float(session["cart_value"]), 2),
        "shipping_cost": round(float(session["shipping_cost"]), 2),
        "delivery_days": int(session["delivery_days"]),
        "checkout_attempts": int(session["checkout_attempts"]),
        "payment_failed": int(session["payment_failed"]),
        "discount_shown": int(session["discount_shown"]),
        "previous_orders": int(session["previous_orders"]),
        "device_type": str(session["device_type"]),
    }


def predict_abandonment_risk(session, model):
    """Tool 2: Use the trained ML model to estimate risk."""

    input_data = pd.DataFrame(
        [{
            feature: session[feature]
            for feature in FEATURES
        }]
    )

    probability = float(model.predict_proba(input_data)[0][1])
    prediction = int(model.predict(input_data)[0])

    if probability >= 0.70:
        risk_level = "High"
    elif probability >= 0.40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "predicted_abandonment": bool(prediction),
        "abandonment_probability": round(probability * 100, 2),
        "risk_level": risk_level,
    }


def investigate_abandonment_reasons(session):
    """Tool 3: Identify possible friction points using session evidence."""

    reasons = []

    cart_value = float(session["cart_value"])
    shipping_cost = float(session["shipping_cost"])

    if cart_value > 0:
        shipping_ratio = shipping_cost / cart_value

        if shipping_ratio >= 0.20:
            reasons.append({
                "issue": "High shipping cost relative to cart value",
                "evidence": (
                    f"Shipping is {shipping_ratio * 100:.1f}% "
                    "of the cart value."
                ),
            })

    if int(session["delivery_days"]) >= 7:
        reasons.append({
            "issue": "Long estimated delivery time",
            "evidence": (
                f"Estimated delivery is "
                f"{int(session['delivery_days'])} days."
            ),
        })

    if int(session["payment_failed"]) == 1:
        reasons.append({
            "issue": "Payment failure",
            "evidence": "The session records a failed payment attempt.",
        })

    if int(session["checkout_attempts"]) >= 3:
        reasons.append({
            "issue": "Repeated checkout attempts",
            "evidence": (
                f"There were {int(session['checkout_attempts'])} "
                "checkout attempts."
            ),
        })

    if int(session["product_views"]) <= 2:
        reasons.append({
            "issue": "Limited product exploration",
            "evidence": (
                f"Only {int(session['product_views'])} "
                "product views were recorded."
            ),
        })

    if not reasons:
        reasons.append({
            "issue": "No major friction signal detected",
            "evidence": (
                "The available session features do not show "
                "a strong issue using the current investigation rules."
            ),
        })

    return reasons


def recommend_interventions(reasons):
    """Tool 4: Suggest actions based on detected evidence."""

    issue_names = [item["issue"] for item in reasons]
    recommendations = []

    if "High shipping cost relative to cart value" in issue_names:
        recommendations.append(
            "Show shipping charges earlier and clearly before checkout."
        )

    if "Long estimated delivery time" in issue_names:
        recommendations.append(
            "Show accurate delivery estimates and available faster options."
        )

    if "Payment failure" in issue_names:
        recommendations.append(
            "Display clear payment error messages and offer alternative "
            "payment methods."
        )

    if "Repeated checkout attempts" in issue_names:
        recommendations.append(
            "Review checkout usability and investigate possible form "
            "or payment friction."
        )

    if "Limited product exploration" in issue_names:
        recommendations.append(
            "Improve product information, images and comparison details."
        )

    if not recommendations:
        recommendations.append(
            "Collect more session evidence before choosing an intervention."
        )

    recommendations.append(
        "Test the recommended change against a control group before "
        "claiming business impact."
    )

    return recommendations


# =========================================================
# 4. CART ABANDONMENT INVESTIGATOR AGENT
# =========================================================

class CartAbandonmentInvestigator:

    def __init__(self, model):
        self.model = model
        self.tool_log = []

    def use_tool(self, tool_name, function, *args):
        self.tool_log.append(tool_name)
        print(f"Agent is using tool: {tool_name}")
        return function(*args)

    def investigate(self, session):

        self.tool_log = []

        print("\nCart Abandonment Investigator started.")
        print(
            "Investigating session:",
            session["session_id"]
        )

        details = self.use_tool(
            "analyze_session_details",
            analyze_session_details,
            session
        )

        risk = self.use_tool(
            "predict_abandonment_risk",
            predict_abandonment_risk,
            session,
            self.model
        )

        reasons = self.use_tool(
            "investigate_abandonment_reasons",
            investigate_abandonment_reasons,
            session
        )

        recommendations = self.use_tool(
            "recommend_interventions",
            recommend_interventions,
            reasons
        )

        # The dataset contains a synthetic historical label.
        # It is shown separately and is NOT used as a model feature.
        actual_outcome = None

        if "cart_abandoned" in session.index:
            actual_outcome = int(session["cart_abandoned"])

        report = {
            "session_details": details,
            "prediction": risk,
            "investigated_reasons": reasons,
            "recommended_interventions": recommendations,
            "synthetic_dataset_outcome": actual_outcome,
            "tools_used": self.tool_log.copy(),
            "data_note": (
                "This dataset is synthetic. Predictions and findings "
                "are for project development, not verified customer "
                "behaviour."
            ),
        }

        return report


# =========================================================
# 5. DISPLAY INVESTIGATION REPORT
# =========================================================

def display_report(report):

    details = report["session_details"]
    risk = report["prediction"]

    print("\n" + "=" * 60)
    print("       CART ABANDONMENT INVESTIGATION REPORT")
    print("=" * 60)

    print("\nSESSION DETAILS")
    print("Session ID:", details["session_id"])
    print("Cart Value: R$", details["cart_value"])
    print("Shipping Cost: R$", details["shipping_cost"])
    print("Delivery Days:", details["delivery_days"])
    print("Product Views:", details["product_views"])
    print("Device:", details["device_type"])

    print("\nML MODEL PREDICTION")
    print(
        "Abandonment Probability:",
        str(risk["abandonment_probability"]) + "%"
    )
    print("Risk Level:", risk["risk_level"])
    print(
        "Predicted Abandonment:",
        risk["predicted_abandonment"]
    )

    print("\nPOSSIBLE ABANDONMENT REASONS")

    for reason in report["investigated_reasons"]:
        print("-", reason["issue"])
        print("  Evidence:", reason["evidence"])

    print("\nRECOMMENDED INTERVENTIONS")

    for recommendation in report["recommended_interventions"]:
        print("-", recommendation)

    print("\nSYNTHETIC HISTORICAL OUTCOME")
    print(report["synthetic_dataset_outcome"])

    print("\nTOOLS USED")
    for tool in report["tools_used"]:
        print("-", tool)

    print("\nDATA LIMITATION")
    print(report["data_note"])

    print("\n" + "=" * 60)


# =========================================================
# 6. SAVE REPORT
# =========================================================

def save_report(report):

    json_path = OUTPUT_DIR / "cart_abandonment_investigation.json"
    csv_path = OUTPUT_DIR / "cart_abandonment_investigation.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    details = report["session_details"]
    risk = report["prediction"]

    flat_report = {
        "session_id": details["session_id"],
        "cart_value": details["cart_value"],
        "shipping_cost": details["shipping_cost"],
        "delivery_days": details["delivery_days"],
        "abandonment_probability": risk["abandonment_probability"],
        "risk_level": risk["risk_level"],
        "predicted_abandonment": risk["predicted_abandonment"],
        "synthetic_dataset_outcome": (
            report["synthetic_dataset_outcome"]
        ),
        "investigated_reasons": " | ".join(
            item["issue"]
            for item in report["investigated_reasons"]
        ),
        "recommended_interventions": " | ".join(
            report["recommended_interventions"]
        ),
    }

    pd.DataFrame([flat_report]).to_csv(csv_path, index=False)

    print("\nReports saved successfully!")
    print("JSON:", json_path)
    print("CSV:", csv_path)


# =========================================================
# 7. MAIN PROGRAM
# =========================================================

def main():

    print("=" * 60)
    print("       RECLAIM AI - CART ABANDONMENT INVESTIGATOR")
    print("=" * 60)

    data, model = load_resources()

    if data.empty:
        print("The cart dataset is empty.")
        return

    session_id = input(
        "\nEnter a Session ID (press Enter for a sample): "
    ).strip()

    if session_id:
        matching = data[
            data["session_id"].astype(str) == session_id
        ]

        if matching.empty:
            print("Session ID not found. Please check the ID.")
            return

        session = matching.iloc[0]

    else:
        session = data.iloc[0]
        print("\nUsing sample session:", session["session_id"])

    agent = CartAbandonmentInvestigator(model)

    report = agent.investigate(session)

    display_report(report)
    save_report(report)


if __name__ == "__main__":
    main()
