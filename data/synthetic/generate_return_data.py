
from pathlib import Path

import numpy as np
import pandas as pd


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "synthetic"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "return_prediction_data.csv"


# ==========================================
# 2. LOAD OLIST DATA
# ==========================================

orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")

print("Olist datasets loaded successfully.")


# ==========================================
# 3. FILTER DELIVERED ORDERS
# ==========================================

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"],
    errors="coerce"
)

orders["order_estimated_delivery_date"] = pd.to_datetime(
    orders["order_estimated_delivery_date"],
    errors="coerce"
)

orders = orders[
    orders["order_status"].eq("delivered")
].copy()

orders["delivery_delay_days"] = (
    orders["order_delivered_customer_date"]
    - orders["order_estimated_delivery_date"]
).dt.total_seconds() / 86400

orders["delivery_delay_days"] = (
    orders["delivery_delay_days"].fillna(0).clip(-30, 60)
)


# ==========================================
# 4. MERGE ORDER, ITEM AND PRODUCT DATA
# ==========================================

data = items.merge(
    orders[
        ["order_id", "delivery_delay_days"]
    ],
    on="order_id",
    how="inner"
)

data = data.merge(
    products[
        [
            "product_id",
            "product_category_name",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm"
        ]
    ],
    on="product_id",
    how="left"
)


# ==========================================
# 5. CLEAN FEATURES
# ==========================================

numeric_columns = [
    "price",
    "freight_value",
    "delivery_delay_days",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

for column in numeric_columns:
    data[column] = pd.to_numeric(
        data[column],
        errors="coerce"
    ).fillna(0)

data["product_category_name"] = (
    data["product_category_name"]
    .fillna("unknown")
)


# ==========================================
# 6. GENERATE SIMULATED RETURN LABELS
# ==========================================

rng = np.random.default_rng(42)

# Higher price, heavier items, late delivery
# and freight cost increase simulated return risk.

score = (
    -2.0
    + 0.35 * (data["delivery_delay_days"].clip(0, 20) / 5)
    + 0.25 * (data["freight_value"] / 50).clip(0, 5)
    + 0.20 * (data["price"] / 200).clip(0, 5)
    + 0.20 * (data["product_weight_g"] / 3000).clip(0, 5)
)

probability = 1 / (1 + np.exp(-score))

data["return_probability_simulated"] = probability.round(4)

data["returned_simulated"] = rng.binomial(
    1,
    probability
)


# ==========================================
# 7. SELECT FINAL COLUMNS
# ==========================================

final_data = data[
    [
        "order_id",
        "product_id",
        "price",
        "freight_value",
        "delivery_delay_days",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
        "product_category_name",
        "return_probability_simulated",
        "returned_simulated"
    ]
].copy()


# ==========================================
# 8. SAVE DATASET
# ==========================================

final_data.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nRETURN DATASET GENERATED SUCCESSFULLY!")
print("Dataset shape:", final_data.shape)

print("\nSimulated return percentage:")
print(
    f"{final_data['returned_simulated'].mean() * 100:.2f}%"
)

print("\nMissing values:")
print(final_data.isnull().sum())

print("\nSaved at:")
print(OUTPUT_FILE)


# ==========================================
# 9. FINAL CHECK
# ==========================================

print("\nDAY 14 COMPLETED SUCCESSFULLY!")
