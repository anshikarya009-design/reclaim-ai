
from pathlib import Path
import json
import pandas as pd
import joblib


# =========================================================
# 1. PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "synthetic" / "return_prediction_data.csv"
MODEL_PATH = BASE_DIR / "ml" / "models" / "return_prediction_model.joblib"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_COLUMN = "returned_simulated"


# =========================================================
# 2. LOAD DATA AND MODEL
# =========================================================

def load_resources():

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    data = pd.read_csv(DATA_PATH)
    model = joblib.load(MODEL_PATH)

    if data.empty:
        raise ValueError("Return prediction dataset is empty.")

    # Get the exact feature columns used when training the model.
    feature_names = getattr(model, "feature_names_in_", None)

    if feature_names is None and hasattr(model, "named_steps"):
        for step in model.named_steps.values():
            if hasattr(step, "feature_names_in_"):
                feature_names = step.feature_names_in_
                break

    if feature_names is None:
        raise ValueError(
            "Could not identify the model's training features. "
            "Please share the error and your train_return_model.py file."
        )

    feature_columns = list(feature_names)

    missing = [
        column for column in feature_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset is missing model features: {missing}"
        )

    return data, model, feature_columns


# =========================================================
# 3. INVESTIGATION TOOLS
# =========================================================

def inspect_order_details(row):
    """Tool 1: Collect available order and product information."""

    details = {}

    for column, value in row.items():
        if pd.notna(value):
            if isinstance(value, (int, float)):
                details[column] = round(float(value), 2)
            else:
                details[column] = str(value)

    return details


def predict_return_risk(row, model, feature_columns):
    """Tool 2: Predict the probability of a simulated return."""

    input_data = pd.DataFrame(
        [{column: row[column] for column in feature_columns}]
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
        "return_probability": round(probability * 100, 2),
        "predicted_return": bool(prediction),
        "risk_level": risk_level,
    }


def investigate_risk_factors(row):
    """Tool 3: Find possible risk signals in available data."""

    reasons = []

    for column, value in row.items():

        if pd.isna(value):
            continue

        name = column.lower()

        # Delivery delay
        if "delay" in name and isinstance(value, (int, float)):
            if value > 0:
                reasons.append({
                    "factor": "Delivery delay",
                    "evidence": f"{column} = {value}",
                })

        # Delivery time
        elif "delivery_days" in name and isinstance(value, (int, float)):
            if value >= 7:
                reasons.append({
                    "factor": "Long delivery duration",
                    "evidence": f"{column} = {value} days",
                })

        # Freight cost
        elif "freight" in name and isinstance(value, (int, float)):
            if value > 50:
                reasons.append({
                    "factor": "High freight cost",
                    "evidence": f"{column} = {value}",
                })

        # Product price
        elif "price" in name and isinstance(value, (int, float)):
            if value > 200:
                reasons.append({
                    "factor": "Higher-priced product",
                    "evidence": f"{column} = {value}",
                })

        # Product weight
        elif "weight" in name and isinstance(value, (int, float)):
            if value > 10000:
                reasons.append({
                    "factor": "Heavy product",
                    "evidence": f"{column} = {value} grams",
                })

    if not reasons:
        reasons.append({
            "factor": "No obvious risk signal",
            "evidence": (
                "The simple investigation rules did not identify "
                "a major risk factor in the available fields."
            ),
        })

    return reasons


def recommend_actions(reasons):
    """Tool 4: Recommend possible preventive actions."""

    recommendations = []

    factors = [item["factor"] for item in reasons]

    if "Delivery delay" in factors:
        recommendations.append(
            "Investigate delivery delays and improve delivery tracking."
        )

    if "Long delivery duration" in factors:
        recommendations.append(
            "Review delivery estimates and explore faster fulfilment."
        )

    if "High freight cost" in factors:
        recommendations.append(
            "Review shipping charges and communicate them clearly."
        )

    if "Higher-priced product" in factors:
        recommendations.append(
            "Provide accurate product specifications and detailed images."
        )

    if "Heavy product" in factors:
        recommendations.append(
            "Check product packaging and handling during transportation."
        )

    if not recommendations:
        recommendations.append(
            "Review product information and delivery experience "
            "before selecting a preventive action."
        )

    recommendations.append(
        "Test preventive actions and measure actual return outcomes "
        "before claiming that returns have been reduced."
    )

    return recommendations


# =========================================================
# 4. RETURN PREDICTION AGENT
# =========================================================

class ReturnPredictionAgent:

    def __init__(self, model, feature_columns):
        self.model = model
        self.feature_columns = feature_columns
        self.tool_log = []

    def use_tool(self, name, function, *args):

        print(f"Agent is using tool: {name}")
        self.tool_log.append(name)

        return function(*args)

    def investigate(self, row):

        self.tool_log = []

        print("\nReturn Prediction Agent started.")

        details = self.use_tool(
            "inspect_order_details",
            inspect_order_details,
            row
        )

        prediction = self.use_tool(
            "predict_return_risk",
            predict_return_risk,
            row,
            self.model,
            self.feature_columns
        )

        reasons = self.use_tool(
            "investigate_risk_factors",
            investigate_risk_factors,
            row
        )

        recommendations = self.use_tool(
            "recommend_actions",
            recommend_actions,
            reasons
        )

        # This is a simulated label, not a verified return.
        historical_outcome = None

        if TARGET_COLUMN in row.index and pd.notna(row[TARGET_COLUMN]):
            historical_outcome = int(row[TARGET_COLUMN])

        return {
            "order_id": str(row.get("order_id", "Not available")),
            "order_details": details,
            "prediction": prediction,
            "risk_factors": reasons,
            "recommended_actions": recommendations,
            "simulated_historical_outcome": historical_outcome,
            "tools_used": self.tool_log.copy(),
            "data_limitation": (
                "Return labels are simulated using a heuristic. "
                "These predictions do not represent verified real-world "
                "return probabilities."
            ),
        }


# =========================================================
# 5. DISPLAY REPORT
# =========================================================

def display_report(report):

    print("\n" + "=" * 60)
    print("          RETURN PREDICTION INVESTIGATION")
    print("=" * 60)

    print("\nORDER ID:", report["order_id"])

    print("\nMODEL PREDICTION")
    print(
        "Return Probability:",
        str(report["prediction"]["return_probability"]) + "%"
    )
    print("Risk Level:", report["prediction"]["risk_level"])
    print("Predicted Return:", report["prediction"]["predicted_return"])

    print("\nRISK FACTORS")

    for reason in report["risk_factors"]:
        print("-", reason["factor"])
        print("  Evidence:", reason["evidence"])

    print("\nRECOMMENDED ACTIONS")

    for action in report["recommended_actions"]:
        print("-", action)

    print("\nSIMULATED HISTORICAL OUTCOME:")
    print(report["simulated_historical_outcome"])

    print("\nTOOLS USED")

    for tool in report["tools_used"]:
        print("-", tool)

    print("\nDATA LIMITATION")
    print(report["data_limitation"])

    print("\n" + "=" * 60)


# =========================================================
# 6. SAVE REPORT
# =========================================================

def save_report(report):

    json_path = OUTPUT_DIR / "return_prediction_investigation.json"
    csv_path = OUTPUT_DIR / "return_prediction_investigation.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False, default=str)

    flat_report = {
        "order_id": report["order_id"],
        "return_probability": report["prediction"]["return_probability"],
        "risk_level": report["prediction"]["risk_level"],
        "predicted_return": report["prediction"]["predicted_return"],
        "simulated_historical_outcome": (
            report["simulated_historical_outcome"]
        ),
        "risk_factors": " | ".join(
            item["factor"] for item in report["risk_factors"]
        ),
        "recommended_actions": " | ".join(
            report["recommended_actions"]
        ),
    }

    pd.DataFrame([flat_report]).to_csv(csv_path, index=False)

    print("\nInvestigation reports saved successfully!")
    print("JSON:", json_path)
    print("CSV:", csv_path)


# =========================================================
# 7. MAIN PROGRAM
# =========================================================

def main():

    print("=" * 60)
    print("          RECLAIM AI - RETURN PREDICTION AGENT")
    print("=" * 60)

    data, model, feature_columns = load_resources()

    order_id = input(
        "\nEnter an Order ID (press Enter for a sample): "
    ).strip()

    if order_id and "order_id" in data.columns:

        matching = data[
            data["order_id"].astype(str) == order_id
        ]

        if matching.empty:
            print("Order ID not found in the return dataset.")
            return

        row = matching.iloc[0]

    else:
        row = data.iloc[0]
        print("\nUsing sample order:", row.get("order_id", "Sample row"))

    agent = ReturnPredictionAgent(model, feature_columns)

    report = agent.investigate(row)

    display_report(report)
    save_report(report)


if __name__ == "__main__":
    main()
