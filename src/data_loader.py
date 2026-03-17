#Refactoring
import pandas as pd
from src.data_cleaner import fix_column_name, _report_missing_values, remove_zero_coordinates, strip_string_whitespace, replace_placeholders_strings, fix_hour_colomn, remove_duplicates    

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
    df = remove_zero_coordinates(df)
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

