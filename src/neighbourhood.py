import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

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
 
 
def plot_top_neighbourhoods(df: pd.DataFrame, top_n: int = 10) -> plt.Figure:
    """
    Horizontal bar chart of the top-N neighbourhoods by collision count.
 
    Parameters
    ----------
    df : pd.DataFrame
        Toronto collisions DataFrame.
    top_n : int
        Number of neighbourhoods to display (default 10).
 
    Returns
    -------
    matplotlib.figure.Figure
    """
    data = collisions_by_neighbourhood(df).head(top_n)
    if data.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, "No valid neighbourhood data available", ha="center", va="center", fontsize=12)
        ax.axis("off")
        return fig
 
    fig, ax = plt.subplots(figsize=(10, 6))
 
    ax.barh(
        data["neighbourhood"][::-1],
        data["count"][::-1],
        color="#e05c5c",
        edgecolor="white",
    )
    ax.set_xlabel("Number of Collisions", fontsize=11)
    ax.set_title(
        f"Top {top_n} Neighbourhoods by Collision Count",
        fontsize=13,
        fontweight="bold",
    )
    ax.tick_params(axis="y", labelsize=9)
 
    for bar, val in zip(ax.patches, data["count"][::-1]):
        ax.text(
            bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            str(val),
            va="center",
            fontsize=8,
        )
 
    fig.tight_layout()
    return fig
 