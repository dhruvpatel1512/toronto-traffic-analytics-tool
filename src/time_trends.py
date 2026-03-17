import pandas as pd

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKEND_DAYS = ["Saturday", "Sunday"]


def collisions_by_day(df):
    """Returns collision counts grouped by day of week, ordered Mon to Sun."""
    col = "OCC_DOW"
    data = df[col].dropna()
    counts = data.value_counts().reset_index()
    counts.columns = ["day", "count"]

    # keep only known days
    counts = counts[counts["day"].isin(DAY_ORDER)]

    total = counts["count"].sum()
    counts["percentage"] = (counts["count"] / total * 100).round(2)
    counts["is_weekend"] = counts["day"].isin(WEEKEND_DAYS)

    # sort Monday to Sunday
    counts["day"] = pd.Categorical(counts["day"], categories=DAY_ORDER, ordered=True)
    counts = counts.sort_values("day").reset_index(drop=True)

    return counts