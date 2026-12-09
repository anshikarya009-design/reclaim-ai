
import pandas as pd
from sqlalchemy import text

from database.db_connection import engine


# ==========================================
# 1. ORDER STATUS ANALYSIS
# ==========================================

def get_order_status():

    query = """
    SELECT
        order_status,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY order_status
    ORDER BY total_orders DESC;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 2. MONTHLY ORDER ANALYSIS
# ==========================================

def get_monthly_orders():

    query = """
    SELECT
        TO_CHAR(
            DATE_TRUNC('month', order_purchase_timestamp),
            'YYYY-MM'
        ) AS month,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY DATE_TRUNC('month', order_purchase_timestamp)
    ORDER BY DATE_TRUNC('month', order_purchase_timestamp);
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 3. TOP PRODUCT CATEGORIES
# ==========================================

def get_top_categories():

    query = """
    SELECT
        COALESCE(p.product_category_name, 'Unknown')
            AS category,
        ROUND(SUM(oi.price)::numeric, 2)
            AS delivered_item_value
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    JOIN products p
        ON oi.product_id = p.product_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.product_category_name
    ORDER BY delivered_item_value DESC
    LIMIT 10;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 4. CUSTOMER REVIEW ANALYSIS
# ==========================================

def get_review_analysis():

    query = """
    SELECT
        review_score,
        COUNT(*) AS total_reviews,
        ROUND(AVG(review_score)::numeric, 2)
            AS average_score
    FROM reviews
    GROUP BY review_score
    ORDER BY review_score;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 5. DELIVERY PERFORMANCE
# ==========================================

def get_delivery_performance():

    query = """
    SELECT
        COUNT(*) AS delivered_orders,

        COUNT(*) FILTER (
            WHERE order_delivered_customer_date >
                  order_estimated_delivery_date
        ) AS late_orders,

        ROUND(
            100.0 * COUNT(*) FILTER (
                WHERE order_delivered_customer_date >
                      order_estimated_delivery_date
            ) / NULLIF(COUNT(*), 0),
            2
        ) AS late_delivery_percentage

    FROM orders

    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 6. RUN ALL ANALYTICS
# ==========================================

if __name__ == "__main__":

    print("\n========== RECLAIM AI SQL ANALYTICS ==========\n")

    print("\n1. ORDER STATUS")
    print(get_order_status().to_string(index=False))

    print("\n2. MONTHLY ORDERS")
    print(get_monthly_orders().to_string(index=False))

    print("\n3. TOP PRODUCT CATEGORIES")
    print(get_top_categories().to_string(index=False))

    print("\n4. CUSTOMER REVIEWS")
    print(get_review_analysis().to_string(index=False))

    print("\n5. DELIVERY PERFORMANCE")
    print(get_delivery_performance().to_string(index=False))

    print("\n========== ANALYTICS COMPLETED ==========\n")

    engine.dispose()
