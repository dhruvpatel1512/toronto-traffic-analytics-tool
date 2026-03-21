import pandas as pd
import matplotlib

NEIGHBOURHOOD_COL = "NEIGHBOURHOOD_158"
INVALID_VALUES = {"NSA", ""}
RESULT_COLUMNS = ["neighbourhood", "count", "percentage", "rank"]

def _empty_result() -> pd.DataFrame:
    return pd.DataFrame(columns=RESULT_COLUMNS)
 
 
def _filter_valid_neighbourhoods(df: pd.DataFrame) -> pd.Series:
    """
    Extracting the neighbourhood column, removing null and placeholder values.
 
    Drops: NaN, empty string "", and the "NSA" placeholder.
    """
    col = df[NEIGHBOURHOOD_COL].dropna()
    col = col.astype(str).str.strip()
    return col[~col.isin(INVALID_VALUES)]
 
 
def _compute_counts(valid: pd.Series) -> pd.DataFrame:
    """
    Grouping a Series of neighbourhood names and return sorted counts.
 
    Returns
    -------
    pd.DataFrame
        Columns: neighbourhood, count. Sorted descending by count.
    """
    counts = valid.value_counts().reset_index()
    counts.columns = ["neighbourhood", "count"]
    return counts.sort_values("count", ascending=False).reset_index(drop=True)
 
 
def _add_percentage_and_rank(counts: pd.DataFrame) -> pd.DataFrame:
    """
    Appending percentage share and rank columns to a counts DataFrame.
 
    Percentage rounded to 2 decimal places. Rank 1 = highest count.
    """
    total = counts["count"].sum()
    result = counts.copy()
    
    if total == 0:
        result["percentage"] = 0.0
    else:
        result["percentage"] = (result["count"] / total * 100).round(2)
    
    result["rank"] = result["count"].rank(method="min", ascending=False).astype(int)
    return result
 
 
def collisions_by_neighbourhood(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregating collision counts by neighbourhood.
 
    Parameters
    ----------
    df : pd.DataFrame
        Toronto collisions DataFrame containing NEIGHBOURHOOD_158.
 
    Returns
    -------
    pd.DataFrame
        Columns: neighbourhood, count, percentage, rank.
        Sorted descending by count. Rank 1 = most collisions.
        Invalid values (null, empty string, "NSA") are excluded.
    """
    if df.empty or NEIGHBOURHOOD_COL not in df.columns:
        return _empty_result()
 
    valid = _filter_valid_neighbourhoods(df)
 
    if valid.empty:
        return _empty_result()
 
    counts = _compute_counts(valid)
    return _add_percentage_and_rank(counts)
 
 
def top_10_neighbourhoods(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returning the 10 neighbourhoods with the most collisions.
 
    Parameters
    ----------
    df : pd.DataFrame
        Toronto collisions DataFrame.
 
    Returns
    -------
    pd.DataFrame
        Top 10 rows from collisions_by_neighbourhood(), all columns preserved.
    """
    return collisions_by_neighbourhood(df).head(10).reset_index(drop=True)
 
 
