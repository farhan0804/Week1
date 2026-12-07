# Week1
Whole Info about data collection and cleaning with example


WEEK 1 TASK

Data Collection and Cleaning
Strategies in Logistics

A practical Python-based study using public transportation data



Submitted by: Shaikh Farhan Shaikh Ahemad
Class / Course: BSc(CS)
Submitted to: Logistics Data Analyst Internship in Jaipur
Date:07/12/2026


1. Introduction
Logistics depends on information being accurate, complete and available at the right time. A delivery company may collect details about orders, vehicles, routes, delivery times, fuel use and customer locations. If these records contain errors, the business can make poor decisions. For example, an incorrect delivery time can make a route appear slower than it really is, while duplicate shipment records can inflate the number of completed deliveries.
This task explores how Python can be used to collect, inspect and clean transportation data. The aim is not simply to remove every blank cell. It is to understand what each field means, decide which problems matter, and apply cleaning rules without changing valid information.
2. Objectives
Identify a suitable public dataset related to logistics or transportation.
Explain how the data can be collected and what limitations may affect it.
Use Python and pandas to import and preview a sample of the data.
Detect missing values, duplicate records, inconsistent formats and suspicious measurements.
Apply and justify cleaning rules, then save an analysis-ready dataset.
Reflect on the limits of the cleaned data and how it could be improved.
3. Datasets Selection and Rationale
For this exercise, I selected the City of Chicago's Taxi Trips (2013–2023) dataset from the official Chicago Data Portal. The dataset contains trip-level records reported to the city. Each row represents a trip, and the available fields include a trip identifier, taxi identifier, start and end timestamps, trip duration, distance, pickup and drop-off community areas, fare, tips, tolls, extras and trip total.
I chose this dataset because it is publicly accessible, directly related to the movement of people and vehicles, and contains the kinds of fields that also appear in fleet and delivery operations. Although taxi trips are not the same as parcel deliveries, the dataset is a useful transportation example for practising time, distance, location and cost data cleaning.
Dataset detail	Information
Dataset name	Taxi Trips (2013–2023)
Publisher	For e.g (City of Chicago, Department of Business Affairs & Consumer Protection)
Portal	Chicago Data Portal
Dataset identifier	wrvz-psew
Unit of observation	One taxi trip per row
Main uses	Trip volume, duration, distance, area-level movement and fare analysis
Important limitation	Not every trip may be reported; timestamps are rounded and some location fields are suppressed
4. Data Collection Strategy
The data is collected from the portal's public Socrata API. Instead of downloading the entire historical dataset, the script requests a limited sample of 20,000 recent records and selects only the columns needed for this task. This makes the exercise faster and reduces memory use on a student laptop. The sample size can be increased after the workflow has been tested.
The collection workflow is:
Open the official dataset page and review its description and field definitions.
Choose relevant fields rather than requesting every available column.
Send an HTTP GET request to the public API with a row limit.
Check that the request succeeded and that records were returned.
Load the returned records into a pandas DataFrame.
Save the original sample separately so the cleaning process remains reproducible.
Potential collection challenges include a slow internet connection, API rate limits, changes to field names, very large datasets, and incomplete reporting. The script uses a request timeout, checks the HTTP response, and limits the number of rows. For a larger project, I would also add retry handling, pagination, a collection date log and a data dictionary.
5. Tools and Setup
The project uses Python 3, pandas for tabular data processing, and requests for the API call.
pip install pandas requests
Save the accompanying Python file as logistics_data_cleaning.py and run:
python logistics_data_cleaning.py
The script creates a logistics_output folder containing the raw sample, cleaned dataset and a small cleaning summary. An internet connection is required when collecting the data.
6. Data Preview and Initial Inspection
Before changing any values, the script displays the first five records, the number of rows and columns, and the missing-value count for each field. This first inspection is important because cleaning should be based on evidence. For example, a blank pickup census tract may be expected for privacy or location-coverage reasons, rather than being a data-entry mistake.
raw = collect_data(limit=20000)
print(raw.head())
print(raw.shape)
print(raw.isna().sum())
The raw sample is also saved before cleaning. Keeping an untouched copy allows the results to be checked later and prevents accidental loss of the original information.
7. Data Cleaning Methodology
The cleaning rules are deliberately conservative. A value is changed or a row is removed only when there is a clear reason. Missing location details are not automatically filled with guessed locations, and missing trip measurements are not replaced with averages.
Issue	Cleaning action	Reason
Missing values	Count missing values first. Remove rows only when essential fields such as trip ID or trip timestamps are absent. Optional charge fields (tips, tolls and extras) are filled with zero for this exercise, while other missing measurements remain missing.	Preserves usable records without inventing distance or duration.
Duplicate records	Remove exact duplicate rows. If trip_id is present, keep one record per trip ID.	Avoids counting the same trip more than once. The unique identifier is the most suitable key.
Date and time formats	Parse start and end timestamps using pandas.to_datetime with errors='coerce'. Invalid values become missing and can be handled consistently.	Makes time calculations possible and exposes malformed dates.
Numeric formats	Convert duration, distance, area codes and monetary fields with pandas.to_numeric.	Prevents numbers stored as text from breaking calculations.
Impossible or suspicious values	Exclude records where the end time is earlier than the start time, or where recorded duration or distance is negative. Zero distance is not automatically removed because it may represent a legitimate short trip or a recording issue requiring review.	Removes clear contradictions while avoiding aggressive deletion.
Consistent identifiers	Treat trip_id and taxi_id as strings and trim surrounding spaces.	Identifiers are labels, not quantities; converting them to numbers could remove leading zeros.
Derived fields	Create trip_duration_minutes and trip_start_date from the original measurements and timestamp.	Makes later summaries easier while retaining the source fields.
8. Annotated Python Code
The complete runnable script is supplied as a separate .py file. The following excerpts show the main stages. They are included here so the report explains not only what the code does, but why each step is used.
8.1 Collecting the data
params = {
    "$select": ",".join(SELECT_FIELDS),
    "$limit": 20000,
    "$order": "trip_start_timestamp DESC"
}
response = requests.get(API_URL, params=params, timeout=60)
response.raise_for_status()
df = pd.DataFrame(response.json())
The request selects the required columns and limits the response to 20,000 records. raise_for_status() stops the program if the server returns an HTTP error instead of silently continuing with an invalid response.
8.2 Converting data types
cleaned["trip_start_timestamp"] = pd.to_datetime(
    cleaned["trip_start_timestamp"], errors="coerce", utc=True
)
cleaned["trip_miles"] = pd.to_numeric(
    cleaned["trip_miles"], errors="coerce"
)
The errors='coerce' option converts unrecognised values to missing values. This makes them visible in the missing-value report and avoids a program crash caused by one malformed value.
8.3 Removing duplicates and invalid records
cleaned = cleaned.drop_duplicates()
cleaned = cleaned.drop_duplicates(subset=["trip_id"], keep="first")
cleaned = cleaned.dropna(subset=[
    "trip_id", "trip_start_timestamp", "trip_end_timestamp"
])
cleaned = cleaned[
    cleaned["trip_end_timestamp"] >= cleaned["trip_start_timestamp"]
]
Exact duplicates are removed first. The trip ID check then protects against repeated trip identifiers. Rows without the basic information needed to identify and time a trip are removed. The timestamp comparison filters out records with an impossible sequence.
8.4 Saving the cleaned output
cleaned.to_csv("logistics_output/chicago_taxi_cleaned.csv", index=False)
Saving the result as CSV makes it easy to open in spreadsheet software or reuse in a later pandas analysis. The raw and cleaned files are kept separate for comparison.
9. Expected Outcomes and How to Report Actual Results
After the script runs, it prints the raw row count, cleaned row count, number of removed rows, average trip distance, average duration and average trip total. It also prints missing-value counts before and after cleaning. These are the actual measurements that should be copied into the final submission after running the script.
I have not inserted made-up row counts or averages in this report. The API sample can change over time, and the results depend on the date the script is run. The cleaning summary file provides a reproducible record of the results for the sample collected.
Use the following table to record your own run:
Measure	Result from your run
Rows collected	Fill in after running the Python script
Rows after cleaning	Fill in after running the Python script
Rows removed	Fill in after running the Python script
Average trip distance (miles)	Fill in after running the Python script
Average duration (minutes)	Fill in after running the Python script
Average trip total	Fill in after running the Python script
10. Logistics Data Quality Challenges
Incomplete reporting
The city notes that not all trips are reported. This means the dataset should not automatically be treated as a perfect count of every trip that occurred. Findings should be described as patterns in the reported records.
Privacy-related missing locations
Some census tract values are suppressed, and location fields can be blank for trips outside the city. Filling these blanks with guessed areas would create false precision. The safer choice is to leave them missing and avoid analyses that require those fields unless a suitable method is available.
Rounded timestamps
Trip times are rounded to the nearest 15 minutes. This limits minute-level analysis and means calculated durations may not match the exact time experienced by a passenger or driver.
Incorrect or inconsistent measurements
Distance, duration and fare values may be missing, stored in unexpected formats or contain unusual values. Type conversion and range checks help identify these issues.
Duplicate submissions
A repeated trip record can inflate trip counts and revenue totals. Removing exact duplicates and checking the trip identifier reduces this risk.
Different meanings of zero and missing
A zero tip may mean no tip was recorded, while a missing trip distance means the distance is unknown. These cases should not be treated as interchangeable. The script fills only selected optional charge fields with zero and leaves other missing measurements untouched.
11. Limitations and Possible Improvements
This is a teaching workflow, not a production-grade transport data platform. The script downloads a limited sample rather than the full dataset. It does not perform advanced route validation, geospatial checks, anomaly detection or reconciliation between trip_total and the sum of fare components. It also uses a simple rule for duplicate trip IDs; in a larger study, records should be checked against the provider's data dictionary before deciding which version to keep.
Use pagination or a date filter to collect larger datasets in manageable batches.
Add logging, retry logic and a record of the collection date and API parameters.
Check whether trip_total is consistent with fare, tips, tolls and extras, allowing for documented rounding.
Investigate extreme speeds or unusually long trips instead of deleting them automatically.
Validate pickup and drop-off area codes against an official area reference table.
Create a data dictionary describing units, data types, missing-value meanings and cleaning decisions.
12. Conclusion and Personal Reflection
This task showed me that data cleaning is not just a technical process of deleting blank cells and duplicate rows. It requires understanding how the data was collected and what each field represents. In transportation data, a missing location may be connected to privacy protection, and a rounded timestamp may be a deliberate design choice rather than a mistake.
Using Python made the process repeatable. Instead of manually editing thousands of records, the script applies the same documented rules each time and saves both the original sample and the cleaned output. I also learned that cleaning decisions should be conservative: removing clearly invalid records is reasonable, but guessing missing values or deleting unusual records without investigation can introduce a new kind of error.
Overall, a reliable dataset is the foundation for useful logistics analysis. Better data quality can support more trustworthy decisions about fleet activity, travel time, operating costs and service performance.
13. References
City of Chicago. Taxi Trips (2013–2023), Chicago Data Portal. https://data.cityofchicago.org/Transportation/Taxi-Trips-2013-2023-/wrvz-psew
Data.gov. Taxi Trips (2013–2023), dataset catalogue entry. https://catalog.data.gov/dataset/taxi-trips-2013-2023
pandas documentation. https://pandas.pydata.org/docs/
Requests documentation. https://requests.readthedocs.io/
Appendix A: Full Python Script
The full script is provided in the accompanying file logistics_data_cleaning.py. It includes data collection, preview, cleaning, export and a summary of the results. Keep the Python file in the same working folder from which you run the command.
Academic note: Before submitting, add your name and course details, run the script, fill in the results table, and make sure you can explain the cleaning decisions in your own words.

Code:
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


Output:



