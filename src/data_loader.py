#Refactoring
import pandas as pd


def load_data(filepath):
    """
    Loading and validating the Toronto Traffic Collisions dataset.
    Return a cleaned DataFrame, or None if the file path is invalid.
    """
    df = _read_csv(filepath)
    if df is None:
        return None
    _print_summary(df)
    _report_missing_values(df)
    df = _remove_zero_coordinates(df)
    return df


def _read_csv(filepath):
    """Reads CSV file"""
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File not found — {filepath}")
        return None


def _print_summary(df):
    """Prints basic summary of the DataFrame."""
    print(f"Rows: {len(df)}, Columns: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")


def _report_missing_values(df):
    """Detecting and reporting missing values per column."""
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        print("Missing values detected:")
        print(missing)


def _remove_zero_coordinates(df):
    """Removing rows where LATITUDE or LONGITUDE is zero."""
    if 'LATITUDE' not in df.columns or 'LONGITUDE' not in df.columns:
        return df
    before = len(df)
    df = df[(df['LATITUDE'] != 0) & (df['LONGITUDE'] != 0)]
    removed = before - len(df)
    if removed > 0:
        print(f"Removed {removed} rows with zero coordinates.")
    return df