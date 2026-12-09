
from pathlib import Path

import joblib
import pandas as pd


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "ml" / "models"
    / "cart_abandonment_model.joblib"
)

OUTPUT_PATH = (
    BASE_DIR / "ml" / "models"
    / "new_session_predictions.csv"
)


# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

model = joblib.load(MODEL_PATH)

print("\nRECLAIM AI MODEL LOADED SUCCESSFULLY!")


# ==========================================
# 3. CREATE NEW CUSTOMER SESSIONS
# ==========================================

new_sessions = pd.DataFrame({

    "product_views": [3, 12, 5, 9, 2],

    "session_duration_minutes": [5, 45, 12, 35, 3],

    "cart_value": [500, 1200, 800, 1500, 300],

    "shipping_cost": [250, 30, 200, 50, 180],

    "delivery_days": [12, 3, 10, 4, 14],

    "checkout_attempts": [1, 1, 3, 2, 0],

    "payment_failed": [1, 0, 1, 0, 0],

    "discount_shown": [0, 1, 0, 1, 0],

    "previous_orders": [0, 5, 1, 4, 0],

    "device_type": [
        "Mobile",
        "Desktop",
        "Mobile",
        "Desktop",
        "Mobile"
    ]
})


# ==========================================
# 4. GENERATE PREDICTIONS
# ==========================================

predictions = model.predict(new_sessions)

probabilities = model.predict_proba(new_sessions)[:, 1]


# ==========================================
# 5. CREATE RESULTS
# ==========================================

results = new_sessions.copy()

results["abandonment_probability"] = (
    probabilities * 100
).round(2)

results["prediction"] = [
    "Abandoned" if value == 1 else "Completed"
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

print("\n========== CUSTOMER SESSION PREDICTIONS ==========\n")

print(
    results[
        [
            "abandonment_probability",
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

print("\nDAY 13 COMPLETED SUCCESSFULLY!")
