
from pathlib import Path

import joblib
import pandas as pd


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "ml" / "models"
    / "return_prediction_model.joblib"
)

OUTPUT_PATH = (
    BASE_DIR / "ml" / "models"
    / "new_return_predictions.csv"
)


# ==========================================
# 2. LOAD MODEL
# ==========================================

model = joblib.load(MODEL_PATH)

print("\nRECLAIM AI RETURN MODEL LOADED!")


# ==========================================
# 3. CREATE SAMPLE ORDERS
# ==========================================

new_orders = pd.DataFrame({

    "price": [120, 850, 250, 1500, 400],

    "freight_value": [15, 180, 25, 250, 40],

    "delivery_delay_days": [0, 8, -2, 12, 1],

    "product_weight_g": [500, 4500, 800, 6000, 1200],

    "product_length_cm": [15, 40, 20, 60, 25],

    "product_height_cm": [10, 30, 15, 40, 20],

    "product_width_cm": [12, 35, 18, 50, 22],

    "product_category_name": [
        "books",
        "furniture_decor",
        "health_beauty",
        "computers_accessories",
        "sports_leisure"
    ]
})


# ==========================================
# 4. PREDICT RETURN RISK
# ==========================================

predictions = model.predict(new_orders)

probabilities = model.predict_proba(new_orders)[:, 1]


# ==========================================
# 5. PREPARE RESULTS
# ==========================================

results = new_orders.copy()

results["return_probability"] = (
    probabilities * 100
).round(2)

results["prediction"] = [
    "High Return Risk" if value == 1
    else "Low Return Risk"
    for value in predictions
]

results["risk_level"] = [
    "High" if probability >= 0.70
    else "Medium" if probability >= 0.40
    else "Low"
    for probability in probabilities
]


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

print("\n========== RETURN PREDICTIONS ==========\n")

print(
    results[
        [
            "product_category_name",
            "return_probability",
            "prediction",
            "risk_level"
        ]
    ].to_string(index=False)
)


# ==========================================
# 7. SAVE RESULTS
# ==========================================

results.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nPredictions saved at:")
print(OUTPUT_PATH)

print("\nDAY 16 COMPLETED SUCCESSFULLY!")
