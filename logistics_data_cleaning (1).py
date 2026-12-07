"""
Week 1 Task: Data Collection and Cleaning Strategies in Logistics
Dataset: City of Chicago Taxi Trips (2013-2023)
This script downloads a manageable sample through the public Socrata API,
previews it, cleans common data-quality issues, and saves CSV outputs.
"""

import requests
import pandas as pd
from pathlib import Path
import ssl
import certifi

DATASET_ID = "wrvz-psew"
API_URL = f"https://data.cityofchicago.org/resource/{DATASET_ID}.json"
OUTPUT_DIR = Path("logistics_output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Request only the columns needed for this exercise.
SELECT_FIELDS = [
    "trip_id", "taxi_id", "trip_start_timestamp", "trip_end_timestamp",
    "trip_seconds", "trip_miles", "pickup_community_area",
    "dropoff_community_area", "fare", "tips", "tolls", "extras",
    "trip_total"
]

def collect_data(limit=20000):
    """Collect a limited sample so the exercise runs on an ordinary laptop."""
    params = {
        "$select": ",".join(SELECT_FIELDS),
        "$limit": limit,
        "$order": "trip_start_timestamp DESC"
    }
    response = requests.get(API_URL, params=params, timeout=60)
    response.raise_for_status()
    rows = response.json()
    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError("The API returned no rows. Check the dataset ID or connection.")
    return df

def clean_data(df):
    """Apply transparent, conservative cleaning rules."""
    cleaned = df.copy()

    # Standardize column labels and text identifiers.
    cleaned.columns = [c.strip().lower() for c in cleaned.columns]
    for col in ["trip_id", "taxi_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype("string").str.strip()
            cleaned[col] = cleaned[col].replace("", pd.NA)

    # Convert timestamps; invalid strings become missing values.
    for col in ["trip_start_timestamp", "trip_end_timestamp"]:
        cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce", utc=True)

    # Convert measured and financial fields to numeric values.
    numeric_cols = [
        "trip_seconds", "trip_miles", "pickup_community_area",
        "dropoff_community_area", "fare", "tips", "tolls", "extras",
        "trip_total"
    ]
    for col in numeric_cols:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # Remove exact duplicate rows, then duplicate trip IDs where available.
    cleaned = cleaned.drop_duplicates()
    if "trip_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["trip_id"], keep="first")

    # Remove records that cannot describe a valid trip.
    cleaned = cleaned.dropna(subset=["trip_id", "trip_start_timestamp",
                                     "trip_end_timestamp"])
    cleaned = cleaned[
        (cleaned["trip_end_timestamp"] >= cleaned["trip_start_timestamp"]) &
        (cleaned["trip_seconds"].isna() | (cleaned["trip_seconds"] > 0)) &
        (cleaned["trip_miles"].isna() | (cleaned["trip_miles"] >= 0))
    ].copy()

    # Fill missing optional monetary components with zero only when absent
    # values mean "no recorded charge" for this analysis. Keep other missing
    # values missing rather than inventing trip measurements.
    for col in ["tips", "tolls", "extras"]:
        cleaned[col] = cleaned[col].fillna(0)

    # Add consistent, analysis-friendly derived fields.
    cleaned["trip_duration_minutes"] = (
        cleaned["trip_seconds"] / 60
    )
    cleaned["trip_start_date"] = cleaned["trip_start_timestamp"].dt.date

    return cleaned

def main():
    raw = collect_data(limit=20000)
    print("\\nRAW DATA PREVIEW")
    print(raw.head())
    print("\\nRAW SHAPE:", raw.shape)
    print("\\nMISSING VALUES BEFORE CLEANING")
    print(raw.isna().sum())

    cleaned = clean_data(raw)
    print("\\nCLEANED DATA PREVIEW")
    print(cleaned.head())
    print("\\nCLEANED SHAPE:", cleaned.shape)
    print("\\nMISSING VALUES AFTER CLEANING")
    print(cleaned.isna().sum())

    raw.to_csv(OUTPUT_DIR / "chicago_taxi_raw_sample.csv", index=False)
    cleaned.to_csv(OUTPUT_DIR / "chicago_taxi_cleaned.csv", index=False)

    summary = {
        "raw_rows": len(raw),
        "cleaned_rows": len(cleaned),
        "rows_removed": len(raw) - len(cleaned),
        "average_trip_miles": cleaned["trip_miles"].mean(),
        "average_duration_minutes": cleaned["trip_duration_minutes"].mean(),
        "average_trip_total": cleaned["trip_total"].mean()
    }
    pd.Series(summary).to_csv(OUTPUT_DIR / "cleaning_summary.csv", header=["value"])
    print("\\nCLEANING SUMMARY")
    for key, value in summary.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
