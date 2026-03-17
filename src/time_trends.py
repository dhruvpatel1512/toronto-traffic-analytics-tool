import pandas as pd

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKEND_DAYS = ["Saturday", "Sunday"]

# US-07 Day of the week
def collisions_by_day(df):
    """Returns collision counts by day of week, Mon–Sun order, with weekend flag."""
    counts = _count_by_day(df)
    counts = _add_percentage(counts)
    counts = _add_weekend_flag(counts)
    counts = _sort_by_day_order(counts)
    return counts


def get_busiest_day(df):
    """Returns the day with the most collisions."""
    counts = collisions_by_day(df)
    row = counts.loc[counts["count"].idxmax()]
    return row["day"], row["count"]


def get_safest_day(df):
    """Returns the day with the fewest collisions."""
    counts = collisions_by_day(df)
    row = counts.loc[counts["count"].idxmin()]
    return row["day"], row["count"]


def weekend_weekday_split(df):
    """Returns percentage of collisions on weekdays vs weekends."""
    counts = collisions_by_day(df)
    total = counts["count"].sum()
    weekend = counts[counts["is_weekend"] == True]["count"].sum()
    weekday = counts[counts["is_weekend"] == False]["count"].sum()
    return {
        "weekday_count": weekday,
        "weekend_count": weekend,
        "weekday_pct": round(weekday / total * 100, 2),
        "weekend_pct": round(weekend / total * 100, 2)
    }


def average_per_day_type(df):
    """Returns average collisions per weekday and per weekend day."""
    counts = collisions_by_day(df)
    weekend_avg = counts[counts["is_weekend"] == True]["count"].mean().round(1)
    weekday_avg = counts[counts["is_weekend"] == False]["count"].mean().round(1)
    return {"avg_weekday": weekday_avg, "avg_weekend_day": weekend_avg}


def top_3_dangerous_days(df):
    """Returns top 3 days ranked by collision count."""
    counts = collisions_by_day(df)
    return counts.sort_values("count", ascending=False).head(3).reset_index(drop=True)


def _count_by_day(df):
    """Counts collisions per day, drops missing and unknown days."""
    data = df["OCC_DOW"].dropna()
    counts = data.value_counts().reset_index()
    counts.columns = ["day", "count"]
    return counts[counts["day"].isin(DAY_ORDER)]


def _add_percentage(counts):
    """Adds percentage share column."""
    total = counts["count"].sum()
    counts["percentage"] = (counts["count"] / total * 100).round(2)
    return counts


def _add_weekend_flag(counts):
    """Adds is_weekend boolean column."""
    counts["is_weekend"] = counts["day"].isin(WEEKEND_DAYS)
    return counts


def _sort_by_day_order(counts):
    """Sorts rows Monday to Sunday."""
    counts["day"] = pd.Categorical(counts["day"], categories=DAY_ORDER, ordered=True)
    return counts.sort_values("day").reset_index(drop=True)


# US-08 Monthly trends

def monthly_trends(df: pd.DataFrame)-> pd.DataFrame:
    """Returns monthly collision counts and year-over-year percentage change."""
    dates = df['OCC_DATE']
 
    # handle empty dataframe
    if len(df) == 0:
        empty = pd.DataFrame(columns=['year', 'month', 'collision_count', 'yoy_change_pct'])
        return empty
 
    #seperate year and months
    temp = df.copy()
    temp['year'] = pd.to_datetime(temp['OCC_DATE']).dt.year
    temp['month'] = pd.to_datetime(temp['OCC_DATE']).dt.month
 
    #collisions count per year+month
    grouped = temp.groupby(['year', 'month']).size().reset_index()
    grouped.columns = ['year', 'month', 'collision_count']
 
    #oldest to newest
    grouped = grouped.sort_values(['year', 'month']).reset_index(drop=True)
 
    yoy_list = []
    for i, row in grouped.iterrows():
        prev_year = row['year'] - 1
        prev_row = grouped[(grouped['year'] == prev_year) & (grouped['month'] == row['month'])]
 
        if len(prev_row) == 0:
            yoy_list.append(float('nan'))
        else:
            prev_count = prev_row['collision_count'].values[0]
            if prev_count == 0:
                yoy_list.append(float('nan'))
            else:
                change = ((row['collision_count'] - prev_count) / prev_count) * 100
                yoy_list.append(round(change, 2))
 
    grouped['yoy_change_pct'] = yoy_list
 
    return grouped
 