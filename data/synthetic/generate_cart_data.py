
from pathlib import Path

import numpy as np
import pandas as pd


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = BASE_DIR / "data" / "synthetic"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_FILE = OUTPUT_DIR / "cart_abandonment_data.csv"

np.random.seed(42)

TOTAL_RECORDS = 10000


# ==========================================
# 2. GENERATE CUSTOMER SESSION FEATURES
# ==========================================

data = pd.DataFrame({

    "session_id": [
        f"SESSION_{i:06d}"
        for i in range(1, TOTAL_RECORDS + 1)
    ],

    "product_views": np.random.randint(
        1, 16, TOTAL_RECORDS
    ),

    "session_duration_minutes": np.random.randint(
        1, 61, TOTAL_RECORDS
    ),

    "cart_value": np.random.uniform(
        50, 2000, TOTAL_RECORDS
    ).round(2),

    "shipping_cost": np.random.uniform(
        0, 300, TOTAL_RECORDS
    ).round(2),

    "delivery_days": np.random.randint(
        1, 16, TOTAL_RECORDS
    ),

    "checkout_attempts": np.random.randint(
        0, 5, TOTAL_RECORDS
    ),

    "payment_failed": np.random.binomial(
        1, 0.15, TOTAL_RECORDS
    ),

    "discount_shown": np.random.binomial(
        1, 0.30, TOTAL_RECORDS
    ),

    "previous_orders": np.random.randint(
        0, 11, TOTAL_RECORDS
    ),

    "device_type": np.random.choice(
        ["Mobile", "Desktop", "Tablet"],
        TOTAL_RECORDS,
        p=[0.65, 0.30, 0.05]
    )
})


# ==========================================
# 3. CREATE SIMULATED ABANDONMENT PATTERNS
# ==========================================

shipping_ratio = (
    data["shipping_cost"]
    / data["cart_value"].clip(lower=1)
)

score = (
    -1.2
    + 2.0 * shipping_ratio
    + 0.16 * data["delivery_days"]
    + 0.65 * data["payment_failed"]
    + 0.18 * data["checkout_attempts"]
    - 0.025 * data["session_duration_minutes"]
    - 0.12 * data["product_views"]
    - 0.09 * data["previous_orders"]
    - 0.25 * data["discount_shown"]
)

# Convert score into probability
probability = 1 / (1 + np.exp(-score))

# Generate simulated binary outcome
data["cart_abandoned"] = np.random.binomial(
    1,
    probability
)


# ==========================================
# 4. SAVE DATASET
# ==========================================

data.to_csv(
    OUTPUT_FILE,
    index=False
)


# ==========================================
# 5. DISPLAY DATASET SUMMARY
# ==========================================

print("\n======================================")
print(" RECLAIM AI CART DATA GENERATION")
print("======================================")

print(f"\nTotal sessions: {len(data):,}")

print("\nDataset preview:")
print(data.head(10).to_string(index=False))

print("\nAbandonment distribution:")
print(
    data["cart_abandoned"]
    .value_counts()
    .rename(index={
        0: "Completed (simulated)",
        1: "Abandoned (simulated)"
    })
)

print("\nAbandonment percentage:")
print(
    f"{data['cart_abandoned'].mean() * 100:.2f}%"
)

print("\nMissing values:")
print(data.isnull().sum())

print("\nDataset saved at:")
print(OUTPUT_FILE)

print("\nSynthetic dataset generated successfully!")
