
from pathlib import Path
import sys

import pandas as pd
import streamlit as st
import plotly.express as px


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

# Ensure the project root is available for imports
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database.db_connection import (
    engine,
    test_connection,
    load_table
)

st.set_page_config(
    page_title="RECLAIM AI | Business Intelligence",
    page_icon="📊",
    layout="wide"
)


# =====================================================
# 2. DATABASE CONNECTION STATUS
# =====================================================

st.title("📊 RECLAIM AI")

st.subheader(
    "E-Commerce Returns & Cart Abandonment Intelligence"
)

connection_ok, connection_info = test_connection()

if connection_ok:
    st.success(
        f"PostgreSQL Connected Successfully | Database: {connection_info}"
    )
else:
    st.error("PostgreSQL connection failed.")
    st.code(str(connection_info))
    st.stop()


# =====================================================
# 3. LOAD DATA FROM POSTGRESQL
# =====================================================

@st.cache_data(ttl=300)
def load_data():

    orders = load_table("orders")
    items = load_table("order_items")
    products = load_table("products")
    reviews = load_table("reviews")
    customers = load_table("customers")

    # Convert order date columns
    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in date_columns:
        orders[column] = pd.to_datetime(
            orders[column],
            errors="coerce"
        )

    # Translate product categories where possible
    translation_file = (
        RAW_DIR / "product_category_name_translation.csv"
    )

    if translation_file.exists():

        translation = pd.read_csv(translation_file)

        products = products.merge(
            translation,
            on="product_category_name",
            how="left"
        )

        products["category_display"] = (
            products["product_category_name_english"]
            .fillna(products["product_category_name"])
            .fillna("Unknown")
        )

    else:

        products["category_display"] = (
            products["product_category_name"]
            .fillna("Unknown")
        )

    return orders, items, products, reviews, customers


try:

    (
        orders,
        items,
        products,
        reviews,
        customers
    ) = load_data()

except Exception as error:

    st.error("Unable to load dashboard data from PostgreSQL.")
    st.exception(error)
    st.stop()


# =====================================================
# 4. DASHBOARD HEADER
# =====================================================

st.markdown(
    """
    An analytical platform for understanding customer purchasing,
    product performance, delivery performance and customer satisfaction.
    """
)

st.caption(
    "Business Intelligence | Historical E-Commerce Analysis | PostgreSQL"
)

st.divider()


# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("Dashboard Filters")

valid_purchase_dates = (
    orders["order_purchase_timestamp"].dropna()
)

if valid_purchase_dates.empty:

    st.error("No valid order purchase dates are available.")
    st.stop()


minimum_date = valid_purchase_dates.min().date()
maximum_date = valid_purchase_dates.max().date()

st.sidebar.subheader("Order Date Range")

selected_dates = st.sidebar.date_input(
    "Select purchase period",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:

    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:

    st.error("Start date cannot be after end date.")
    st.stop()


start_timestamp = pd.Timestamp(start_date)

end_timestamp = (
    pd.Timestamp(end_date) + pd.Timedelta(days=1)
)

filtered_orders = orders[
    (orders["order_purchase_timestamp"] >= start_timestamp)
    &
    (orders["order_purchase_timestamp"] < end_timestamp)
].copy()


# =====================================================
# 6. PREPARE FILTERED DATA
# =====================================================

filtered_order_ids = filtered_orders["order_id"].unique()

filtered_reviews = reviews[
    reviews["order_id"].isin(filtered_order_ids)
].copy()

filtered_items = items[
    items["order_id"].isin(filtered_order_ids)
].copy()


order_items = filtered_items.merge(
    filtered_orders[
        [
            "order_id",
            "order_status",
            "order_purchase_timestamp"
        ]
    ],
    on="order_id",
    how="left"
)


# Delivered orders
delivered_orders = filtered_orders[
    filtered_orders["order_status"] == "delivered"
].copy()


# =====================================================
# 7. DELIVERY PERFORMANCE CALCULATIONS
# =====================================================

delivered_orders["delivery_delay_days"] = (
    delivered_orders["order_delivered_customer_date"]
    - delivered_orders["order_estimated_delivery_date"]
).dt.days


valid_delivery = delivered_orders.dropna(
    subset=["delivery_delay_days"]
).copy()


late_orders = valid_delivery[
    valid_delivery["delivery_delay_days"] > 0
]


average_delivery_difference = (
    valid_delivery["delivery_delay_days"].mean()
    if not valid_delivery.empty else 0
)


average_lateness = (
    late_orders["delivery_delay_days"].mean()
    if not late_orders.empty else 0
)


late_delivery_rate = (
    len(late_orders) / len(valid_delivery) * 100
    if len(valid_delivery) > 0 else 0
)


# =====================================================
# 8. SALES AND CUSTOMER ANALYSIS
# =====================================================

delivered_items = order_items[
    order_items["order_status"] == "delivered"
].copy()


delivered_sales = delivered_items["price"].sum()

delivered_count = delivered_orders["order_id"].nunique()

average_order_value = (
    delivered_sales / delivered_count
    if delivered_count > 0 else 0
)


filtered_customer_data = filtered_orders[
    ["customer_id"]
].merge(
    customers[
        ["customer_id", "customer_unique_id"]
    ],
    on="customer_id",
    how="left"
)


total_customers = (
    filtered_customer_data["customer_unique_id"].nunique()
)

total_orders = filtered_orders["order_id"].nunique()


# =====================================================
# 9. PRODUCT CATEGORY ANALYSIS
# =====================================================

category_data = delivered_items.merge(
    products[
        ["product_id", "category_display"]
    ],
    on="product_id",
    how="left"
)

category_data["category_display"] = (
    category_data["category_display"].fillna("Unknown")
)


available_categories = sorted(
    category_data["category_display"]
    .dropna()
    .unique()
    .tolist()
)


st.sidebar.subheader("Product Category")

selected_category = st.sidebar.selectbox(
    "Choose a category",
    ["All Categories"] + available_categories
)


if selected_category != "All Categories":

    selected_category_data = category_data[
        category_data["category_display"] == selected_category
    ].copy()

else:

    selected_category_data = category_data.copy()


category_sales = (
    selected_category_data
    .groupby("category_display")["price"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)


# =====================================================
# 10. ORDER STATUS AND REVIEW ANALYSIS
# =====================================================

status_counts = (
    filtered_orders["order_status"].value_counts()
)


review_counts = (
    filtered_reviews["review_score"]
    .value_counts()
    .sort_index()
)


total_reviews = filtered_reviews["review_id"].nunique()

average_rating = (
    filtered_reviews["review_score"].mean()
    if total_reviews > 0 else 0
)


low_reviews = filtered_reviews[
    filtered_reviews["review_score"] <= 2
]


low_review_count = low_reviews["review_id"].nunique()

low_review_rate = (
    low_review_count / total_reviews * 100
    if total_reviews > 0 else 0
)


# =====================================================
# 11. MONTHLY ORDER AND SALES TRENDS
# =====================================================

monthly_orders = filtered_orders.copy()

monthly_orders["month"] = (
    monthly_orders["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)


monthly_order_counts = (
    monthly_orders
    .groupby("month")["order_id"]
    .nunique()
    .reset_index(name="Total Orders")
)


monthly_sales_data = delivered_items.copy()

monthly_sales_data["month"] = (
    monthly_sales_data["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)


monthly_sales = (
    monthly_sales_data
    .groupby("month")["price"]
    .sum()
    .reset_index(name="Delivered Item Value (BRL)")
)


# =====================================================
# 12. KEY PERFORMANCE INDICATORS
# =====================================================

st.subheader("Business Performance Overview")

st.caption(
    f"Selected period: {start_date.strftime('%d %b %Y')} "
    f"to {end_date.strftime('%d %b %Y')}"
)


col1, col2, col3 = st.columns(3)

col1.metric("Total Orders", f"{total_orders:,}")

col2.metric("Unique Customers", f"{total_customers:,}")

col3.metric("Delivered Orders", f"{delivered_count:,}")


col4, col5, col6 = st.columns(3)

col4.metric(
    "Delivered Item Sales",
    f"R$ {delivered_sales:,.2f}"
)

col5.metric(
    "Average Order Value",
    f"R$ {average_order_value:,.2f}"
)

col6.metric(
    "Average Review Score",
    f"{average_rating:.2f}/5"
)


col7, col8 = st.columns(2)

col7.metric("Late Delivery Rate", f"{late_delivery_rate:.2f}%")

col8.metric("Low Review Rate", f"{low_review_rate:.2f}%")


st.divider()


# =====================================================
# 13. ORDER STATUS ANALYSIS
# =====================================================

st.subheader("1. Order Status Distribution")

if not status_counts.empty:

    status_chart = px.bar(
        x=status_counts.index,
        y=status_counts.values,
        labels={
            "x": "Order Status",
            "y": "Number of Orders"
        },
        title="Distribution of E-Commerce Orders",
        text=status_counts.values
    )

    st.plotly_chart(
        status_chart,
        use_container_width=True
    )

else:

    st.info("No orders found for this date range.")


# =====================================================
# 14. PRODUCT CATEGORY ANALYSIS
# =====================================================

st.subheader("2. Top 10 Product Categories")

if not category_sales.empty:

    category_chart = px.bar(
        x=category_sales.values,
        y=category_sales.index,
        orientation="h",
        labels={
            "x": "Delivered Item Value (BRL)",
            "y": "Product Category"
        },
        title="Top Categories by Delivered Item Value",
        text_auto=".2s"
    )

    category_chart.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        category_chart,
        use_container_width=True
    )

else:

    st.info("No delivered product items found for this selection.")


# =====================================================
# 15. CUSTOMER SATISFACTION
# =====================================================

st.subheader("3. Customer Review Analysis")

if not review_counts.empty:

    review_chart = px.bar(
        x=review_counts.index,
        y=review_counts.values,
        labels={
            "x": "Review Score",
            "y": "Number of Reviews"
        },
        title="Customer Review Score Distribution",
        text=review_counts.values
    )

    st.plotly_chart(
        review_chart,
        use_container_width=True
    )

else:

    st.info("No customer reviews found for this date range.")


# =====================================================
# 16. DELIVERY PERFORMANCE
# =====================================================

st.subheader("4. Delivery Performance")

delivery_col1, delivery_col2, delivery_col3 = st.columns(3)


delivery_col1.metric(
    "Late Delivered Orders",
    f"{len(late_orders):,}"
)


delivery_col2.metric(
    "Average Lateness",
    f"{average_lateness:.2f} days"
)


delivery_col3.metric(
    "Average Date Difference",
    f"{average_delivery_difference:.2f} days"
)


if not valid_delivery.empty:

    delivery_chart = px.histogram(
        valid_delivery,
        x="delivery_delay_days",
        nbins=40,
        title="Distribution of Delivery Date Differences",
        labels={
            "delivery_delay_days": "Days (Actual - Estimated)",
            "count": "Number of Orders"
        }
    )

    st.plotly_chart(
        delivery_chart,
        use_container_width=True
    )

else:

    st.info("No valid delivery dates found for this period.")


# =====================================================
# 17. MONTHLY ORDER TRENDS
# =====================================================

st.subheader("5. Monthly Order Trends")

if not monthly_order_counts.empty:

    order_trend_chart = px.line(
        monthly_order_counts,
        x="month",
        y="Total Orders",
        markers=True,
        title="Monthly Order Volume",
        labels={
            "month": "Month",
            "Total Orders": "Number of Orders"
        }
    )

    st.plotly_chart(
        order_trend_chart,
        use_container_width=True
    )

else:

    st.info("No monthly order data available.")


# =====================================================
# 18. MONTHLY SALES TRENDS
# =====================================================

st.subheader("6. Monthly Delivered Item Value")

if not monthly_sales.empty:

    sales_trend_chart = px.line(
        monthly_sales,
        x="month",
        y="Delivered Item Value (BRL)",
        markers=True,
        title="Monthly Delivered Item Value",
        labels={
            "month": "Month",
            "Delivered Item Value (BRL)": "Value (BRL)"
        }
    )

    st.plotly_chart(
        sales_trend_chart,
        use_container_width=True
    )

else:

    st.info("No monthly sales data available.")


# =====================================================
# 19. CATEGORY PERFORMANCE TABLE
# =====================================================

st.subheader("7. Category Performance Table")

if not category_sales.empty:

    category_table = (
        category_sales
        .rename("Delivered Item Value (BRL)")
        .reset_index()
    )

    category_table.columns = [
        "Product Category",
        "Delivered Item Value (BRL)"
    ]

    st.dataframe(
        category_table,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No category data available.")


# =====================================================
# 20. BUSINESS INSIGHTS
# =====================================================

st.subheader("8. Business Insights")

insight_col1, insight_col2 = st.columns(2)


with insight_col1:

    if not category_sales.empty:

        top_category = category_sales.index[0]

        st.info(
            f"Highest-value category in the selected view: "
            f"{top_category}."
        )

    st.info(
        f"{late_delivery_rate:.2f}% of delivered orders "
        f"with valid delivery dates arrived late."
    )


with insight_col2:

    st.info(
        f"{low_review_rate:.2f}% of reviews "
        f"have a rating of 1 or 2."
    )

    st.info(
        f"Average customer review score: "
        f"{average_rating:.2f}/5."
    )


# =====================================================
# 21. DATA DISCLAIMER
# =====================================================

st.divider()

st.subheader("Data Source and Limitations")

st.caption(
    """
    Data source: Brazilian E-Commerce Public Dataset by Olist.

    Data is retrieved from PostgreSQL database: reclaim_ai.

    All dashboard metrics are calculated for the selected purchase-date period.

    Delivered item value is the sum of item prices for delivered orders.
    It is not net profit or total recognised revenue.

    Average Order Value is delivered item value divided by delivered orders.

    Delivery date difference is actual delivery date minus estimated
    delivery date. Average lateness considers only positive differences.

    The category filter changes category analysis, not the overall KPIs.

    Low review rate represents reviews with scores of 1 or 2.

    This dashboard analyses historical order data. It does not yet
    measure verified product returns or cart abandonment.

    Future versions will add clearly labelled synthetic events,
    predictive models and agentic AI capabilities.
    """
)


st.success(
    "RECLAIM AI PostgreSQL-Connected Business Intelligence Dashboard is running!"
)
