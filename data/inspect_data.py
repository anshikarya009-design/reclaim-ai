
from pathlib import Path
import pandas as pd

# Locate the raw data folder
DATA_FOLDER = Path(__file__).parent / "raw"

print("=" * 60)
print("       RECLAIM AI - DATASET INSPECTION")
print("=" * 60)

# Find all CSV files
csv_files = list(DATA_FOLDER.glob("*.csv"))

if not csv_files:
    print("No CSV files found. Check your data/raw folder.")
else:
    print(f"\nTotal CSV files found: {len(csv_files)}")

    for file in csv_files:
        print("\n" + "-" * 60)
        print(f"FILE: {file.name}")

        # Load CSV
        df = pd.read_csv(file)

        print(f"Rows: {df.shape[0]}")
        print(f"Columns: {df.shape[1]}")

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nFirst 3 records:")
        print(df.head(3).to_string(index=False))

print("\nDATASET INSPECTION COMPLETED!")