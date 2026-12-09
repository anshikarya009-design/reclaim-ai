
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# ==========================================
# 1. PROJECT PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# Load credentials from the project's .env file
load_dotenv(BASE_DIR / ".env")


# ==========================================
# 2. DATABASE CONFIGURATION
# ==========================================

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

required_settings = {
    "DB_HOST": DB_HOST,
    "DB_NAME": DB_NAME,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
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
# 3. CREATE DATABASE CONNECTION
# ==========================================

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME,
)

engine = create_engine(
    database_url,
    pool_pre_ping=True
)


# ==========================================
# 4. DATASET FILES
# ==========================================

datasets = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
}


# ==========================================
# 5. IMPORT CSV FILES INTO POSTGRESQL
# ==========================================

def import_datasets():

    print("\n===================================")
    print("       RECLAIM AI DATA IMPORT")
    print("===================================\n")

    # Test database connection
    with engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database();")
        ).scalar_one()

    print(f"Connected successfully to: {database_name}\n")

    for table_name, file_name in datasets.items():

        file_path = RAW_DATA_DIR / file_name

        print("-----------------------------------")
        print(f"Processing: {file_name}")

        if not file_path.exists():
            print(f"ERROR: File not found: {file_path}")
            raise FileNotFoundError(file_path)

        # Read CSV file
        df = pd.read_csv(file_path)

        if df.empty:
            print(f"WARNING: {file_name} contains no rows.")
            continue

        # Import data into PostgreSQL
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=5000
        )

        print(f"Imported successfully!")
        print(f"Table name: {table_name}")
        print(f"Rows imported: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

    print("\n===================================")
    print("       IMPORT COMPLETED")
    print("===================================\n")

    # Verify imported tables
    with engine.connect() as connection:

        for table_name in datasets:

            count = connection.execute(
                text(f'SELECT COUNT(*) FROM "{table_name}"')
            ).scalar_one()

            print(f"{table_name}: {count:,} rows")

    print("\nAll available datasets have been processed.")


# ==========================================
# 6. RUN PROGRAM
# ==========================================

if __name__ == "__main__":

    try:
        import_datasets()

    except Exception as error:
        print("\nDATABASE IMPORT FAILED")
        print(f"Reason: {error}")

        raise

    finally:
        engine.dispose()
