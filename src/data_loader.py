import pandas as pd

#Load file path
def load_data(filepath):
    df = _read_csv(filepath)
    if df is None:
        return None

    _print_summary(df)
    _report_missing_values(df)
    df = _remove_zero_coordinates(df)

    return df


def _read_csv(filepath):
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File not found — {filepath}")
        return None

#Summary of the data, missing values, and zero coordinates 
def _print_summary(df):
    print(f"Rows: {len(df)}, Columns: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")


def _report_missing_values(df):
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        print("Missing values detected:")
        print(missing)


def _remove_zero_coordinates(df):
    if 'LATITUDE' not in df.columns or 'LONGITUDE' not in df.columns:
        return df
    before = len(df)
    df = df[(df['LATITUDE'] != 0) & (df['LONGITUDE'] != 0)]
    removed = before - len(df)
    if removed > 0:
        print(f"Removed {removed} rows with zero coordinates.")
    return df
