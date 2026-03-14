import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def collisions_by_neighbourhood(df: pd.DataFrame) -> pd.DataFrame:
    
    empty = pd.DataFrame(columns=["neighbourhood", "count", "percentage", "rank"])
 
    if df.empty or "NEIGHBOURHOOD_158" not in df.columns:
        return empty
 
    col = df["NEIGHBOURHOOD_158"].dropna()
    col = col[~col.isin({"NSA", ""})]
 
    if col.empty:
        return empty
 
    counts = col.value_counts().reset_index()
    counts.columns = ["neighbourhood", "count"]
    counts = counts.sort_values("count", ascending=False).reset_index(drop=True)
 
    total = counts["count"].sum()
    counts["percentage"] = (counts["count"] / total * 100).round(2)
    counts["rank"] = range(1, len(counts) + 1)
 
    return counts    

def top_10_neighbourhoods(df: pd.DataFrame) -> pd.DataFrame:

    return collisions_by_neighbourhood(df).head(10).reset_index(drop=True)

def plot_top_neighbourhoods(df: pd.DataFrame, top_n: int = 10) -> plt.Figure:

    top_neighbourhoods = collisions_by_neighbourhood(df).head(top_n)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_neighbourhoods["neighbourhood"], top_neighbourhoods["count"], color="skyblue")
    ax.set_xlabel("Number of Collisions")
    ax.set_title(f"Top {top_n} Neighbourhoods by Collision Count")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    return fig

