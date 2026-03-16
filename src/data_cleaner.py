 
import pandas as pd


BAD_VALUES = ["N/A","n/a","NA","na","None","none","UNKNOWN","unknown","Unknown", "0", "0.0","",0, 0.0]

def fix_column_name(df):
    """Standardizes column names by stripping whitespace, converting to uppercase, and replacing spaces with underscores."""
    df.columns = df.columns.str.strip().str.upper().str.replace(" ", "_")
    return df

def _report_missing_values(df):
    """Detecting and reporting missing values per column."""
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        print("Missing values detected:")
        print(missing)


def remove_zero_coordinates(df):
    """Removes rows where LATITUDE or LONGITUDE is zero."""
    if 'LATITUDE' not in df.columns or 'LONGITUDE' not in df.columns:
        return df
    before = len(df)
    df = df[(df['LATITUDE'] != 0) & (df['LONGITUDE'] != 0)]
    removed = before - len(df)
    if removed > 0:
        print(f"Removed {removed} rows with zero coordinates.")
    return df


def remove_missing_coordinates(df):
    """Removes rows where LATITUDE or LONGITUDE is missing (NaN)."""
    if "LATITUDE" not in df.columns or "LONGITUDE" not in df.columns:
        return df
 
    df = df.dropna(subset=["LATITUDE", "LONGITUDE"])
    return df

def strip_string_whitespace(df):
    '''Strips leading and trailing whitespace from all string columns in the DataFrame.'''
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()
    return df

def replace_placeholders_strings(df):
    """Replaces common placeholder values in string columns with NaN."""
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].replace(BAD_VALUES, pd.NA)
    return df

def fix_hour_colomn(df):
    """Cleans the HOUR column by converting to numeric and handling invalid entries."""
    if "HOUR" in df.columns:
        df["HOUR"] = pd.to_numeric(df["HOUR"], errors="coerce")
        df = df[df["HOUR"].between(0, 23)]
    return df

def remove_duplicates(df):
    """Removes duplicate rows from the DataFrame."""
    df = df.drop_duplicates()
    return df

def clean_data(df):
    """Applies all cleaning steps to the DataFrame."""

    df = fix_column_name(df)
    _report_missing_values(df)
   
    df = remove_zero_coordinates(df)
    df = remove_missing_coordinates(df)
    df = strip_string_whitespace(df)
    df = replace_placeholders_strings(df)
    df = fix_hour_colomn(df)
    df = remove_duplicates(df)
  
    return df


