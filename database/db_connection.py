
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


# ==========================================
# 2. DATABASE CREDENTIALS
# ==========================================

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# ==========================================
# 3. VALIDATE CREDENTIALS
# ==========================================

required_settings = {
    "DB_HOST": DB_HOST,
    "DB_NAME": DB_NAME,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD
}

missing_settings = [
    key for key, value in required_settings.items()
    if not value
]

if missing_settings:
    raise ValueError(
        f"Missing database settings in .env: {missing_settings}"
    )


# ==========================================
# 4. CREATE DATABASE ENGINE
# ==========================================

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)

engine = create_engine(
    database_url,
    pool_pre_ping=True
)


# ==========================================
# 5. ALLOWED DATABASE TABLES
# ==========================================

ALLOWED_TABLES = {
    "orders",
    "order_items",
    "products",
    "reviews",
    "customers"
}


# ==========================================
# 6. TEST DATABASE CONNECTION
# ==========================================

def test_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database();")
            )

            database_name = result.scalar_one()

        return True, database_name

    except Exception as error:

        return False, str(error)


# ==========================================
# 7. LOAD DATA FROM POSTGRESQL
# ==========================================

def load_table(table_name):

    if table_name not in ALLOWED_TABLES:
        raise ValueError(
            f"Table not allowed: {table_name}"
        )

    query = text(
        f'SELECT * FROM "{table_name}"'
    )

    with engine.connect() as connection:

        dataframe = pd.read_sql_query(
            query,
            connection
        )

    return dataframe


# ==========================================
# 8. CHECK AVAILABLE TABLES
# ==========================================

def get_table_counts():

    counts = {}

    with engine.connect() as connection:

        for table_name in sorted(ALLOWED_TABLES):

            query = text(
                f'SELECT COUNT(*) FROM "{table_name}"'
            )

            counts[table_name] = connection.execute(
                query
            ).scalar_one()

    return counts
