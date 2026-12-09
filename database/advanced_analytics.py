
import pandas as pd
from sqlalchemy import text

from database.db_connection import engine


# ==========================================
# 1. CUSTOMER STATE ANALYSIS
# ==========================================

def customer_state_analysis():

    query = """
    SELECT
        c.customer_state,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM orders o
    JOIN customers c
        ON o.customer_id = c.customer_id
    GROUP BY c.customer_state
    ORDER BY total_orders DESC
    LIMIT 10;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 2. TOP SELLER ANALYSIS
# ==========================================

def seller_analysis():

    query = """
    SELECT
        oi.seller_id,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        ROUND(SUM(oi.price)::numeric, 2) AS total_sales
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
    ORDER BY total_sales DESC
    LIMIT 10;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 3. PRODUCT PRICE ANALYSIS
# ==========================================

def product_price_analysis():

    query = """
    SELECT
        COALESCE(p.product_category_name, 'Unknown')
            AS category,
        COUNT(*) AS total_items,
        ROUND(AVG(oi.price)::numeric, 2)
            AS average_price
    FROM order_items oi
    JOIN products p
        ON oi.product_id = p.product_id
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.product_category_name
    HAVING COUNT(*) >= 20
    ORDER BY average_price DESC
    LIMIT 10;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 4. FREIGHT COST ANALYSIS
# ==========================================

def freight_analysis():

    query = """
    SELECT
        ROUND(SUM(price)::numeric, 2) AS total_item_value,
        ROUND(SUM(freight_value)::numeric, 2) AS total_freight,
        ROUND(AVG(freight_value)::numeric, 2) AS average_freight,
        ROUND(
            100.0 * SUM(freight_value)
            / NULLIF(SUM(price), 0),
            2
        ) AS freight_percentage
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered';
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 5. LOW-RATED PRODUCT CATEGORIES
# ==========================================

def low_rating_categories():

    query = """
    SELECT
        COALESCE(p.product_category_name, 'Unknown')
            AS category,
        COUNT(DISTINCT r.review_id) AS total_reviews,
        ROUND(AVG(r.review_score)::numeric, 2)
            AS average_rating
    FROM reviews r
    JOIN orders o
        ON r.order_id = o.order_id
    JOIN order_items oi
        ON o.order_id = oi.order_id
    JOIN products p
        ON oi.product_id = p.product_id
    GROUP BY p.product_category_name
    HAVING COUNT(DISTINCT r.review_id) >= 20
    ORDER BY average_rating ASC
    LIMIT 10;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


# ==========================================
# 6. RUN ALL ANALYTICS
# ==========================================

if __name__ == "__main__":

    analyses = [
        ("TOP CUSTOMER STATES", customer_state_analysis),
        ("TOP SELLERS", seller_analysis),
        ("HIGHEST-PRICED CATEGORIES", product_price_analysis),
        ("FREIGHT COST ANALYSIS", freight_analysis),
        ("LOW-RATED CATEGORIES", low_rating_categories)
    ]

    try:

        for title, analysis_function in analyses:

            print("\n" + "=" * 60)
            print(title)
            print("=" * 60)

            result = analysis_function()

            if result.empty:
                print("No data available.")
            else:
                print(result.to_string(index=False))

        print("\nADVANCED ANALYTICS COMPLETED SUCCESSFULLY!")

    finally:
        engine.dispose()
