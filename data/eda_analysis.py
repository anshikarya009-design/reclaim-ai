
from pathlib import Path
import pandas as pd
import numpy as np

# Project data locations
BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "raw"
PROCESSED_DIR = BASE_DIR / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("          RECLAIM AI - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# ------------------------------------------------
# 1. LOAD IMPORTANT DATASETS
# ------------------------------------------------

customers = pd.read_csv(RAW_DIR / "olist_customers_dataset.csv")
orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
payments = pd.read_csv(RAW_DIR / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(RAW_DIR / "olist_order_reviews_dataset.csv")

datasets = {
    "Customers": customers,
    "Orders": orders,
    "Order Items": items,
    "Products": products,
    "Payments": payments,
    "Reviews": reviews
}

# ------------------------------------------------
# 2. DATASET OVERVIEW
# ------------------------------------------------

print("\n1. DATASET OVERVIEW")

for name, df in datasets.items():
    print(f"\n{name}")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

# ------------------------------------------------
# 3. MISSING VALUES
# ------------------------------------------------

print("\n2. MISSING VALUE ANALYSIS")

for name, df in datasets.items():
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    print(f"\n{name}:")

    if missing.empty:
        print("No missing values found.")
    else:
        print(missing)

# ------------------------------------------------
# 4. DUPLICATE RECORDS
# ------------------------------------------------

print("\n3. DUPLICATE RECORD ANALYSIS")

for name, df in datasets.items():
    print(f"{name}: {df.duplicated().sum()} duplicate rows")

# ------------------------------------------------
# 5. ORDER STATUS ANALYSIS
# ------------------------------------------------

print("\n4. ORDER STATUS DISTRIBUTION")

print(orders["order_status"].value_counts())

# ------------------------------------------------
# 6. CUSTOMER REVIEW ANALYSIS
# ------------------------------------------------

print("\n5. CUSTOMER REVIEW SCORE")

print(reviews["review_score"].value_counts().sort_index())

# ------------------------------------------------
# 7. SALES ANALYSIS
# ------------------------------------------------

print("\n6. SALES ANALYSIS")

sales = items["price"].sum()

print("Total item sales value:", round(sales, 2))

print(
    "Total freight value:",
    round(items["freight_value"].sum(), 2)
)

# ------------------------------------------------
# 8. DELIVERY PERFORMANCE
# ------------------------------------------------

print("\n7. DELIVERY PERFORMANCE")

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"],
    errors="coerce"
)

orders["order_estimated_delivery_date"] = pd.to_datetime(
    orders["order_estimated_delivery_date"],
    errors="coerce"
)

delivered = orders[
    orders["order_status"] == "delivered"
].copy()

delivered["delivery_delay_days"] = (
    delivered["order_delivered_customer_date"]
    - delivered["order_estimated_delivery_date"]
).dt.days

print(
    "Average delivery delay (days):",
    round(delivered["delivery_delay_days"].mean(), 2)
)

print(
    "Orders delivered late:",
    (delivered["delivery_delay_days"] > 0).sum()
)

# ------------------------------------------------
# 9. PRODUCT CATEGORY ANALYSIS
# ------------------------------------------------

print("\n8. TOP PRODUCT CATEGORIES")

category_sales = items.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

top_categories = (
    category_sales.groupby("product_category_name")["price"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(top_categories)

# ------------------------------------------------
# 10. SAVE INITIAL ANALYSIS FILES
# ------------------------------------------------

orders.to_csv(
    PROCESSED_DIR / "orders_initial_analysis.csv",
    index=False
)

top_categories.to_csv(
    PROCESSED_DIR / "top_product_categories.csv"
)

print("\n" + "=" * 60)
print("EDA ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 60)
