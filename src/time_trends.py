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

def _clean_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Drops rows with null OCC_DATE. Raises KeyError if column is missing."""
    _ = df['OCC_DATE']
    return df.dropna(subset=['OCC_DATE']).copy()

def _get_yoy_change(row: pd.Series, grouped: pd.DataFrame) -> float:
    """Calculates year-over-year percentage change for a given row."""
    prev_year = row['year'] - 1
    prev_row = grouped[(grouped['year'] == prev_year) & (grouped['month'] == row['month'])]

    if len(prev_row) == 0:
        return float('nan')

    prev_count = prev_row['collision_count'].values[0]
    if prev_count == 0:
        return float('nan')

    change = ((row['collision_count'] - prev_count) / prev_count) * 100
    return round(change, 2)


def _count_by_year_month(df: pd.DataFrame) -> pd.DataFrame:
    """Counts collisions per year and month, sorted chronologically."""
    temp = pd.DataFrame()
    temp['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'], errors='coerce')
    temp = temp.dropna(subset=['OCC_DATE'])

    temp['year'] = temp['OCC_DATE'].dt.year.astype(int)
    temp['month'] = temp['OCC_DATE'].dt.month.astype(int)

    grouped = temp.groupby(['year', 'month']).size().reset_index()
    grouped.columns = ['year', 'month', 'collision_count']
    grouped = grouped.sort_values(['year', 'month']).reset_index(drop=True)
    return grouped


def _count_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """Counts total collisions per year."""
    temp = pd.DataFrame()
    temp['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'], errors='coerce')
    temp = temp.dropna(subset=['OCC_DATE'])

    temp['year'] = temp['OCC_DATE'].dt.year.astype(int)

    yearly = temp.groupby('year').size().reset_index()
    yearly.columns = ['year', 'count']
    return yearly

def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Returns monthly collision counts and year-over-year percentage change."""
    _ = df['OCC_DATE']
 
    if df.empty:
        return pd.DataFrame(columns=['year', 'month', 'collision_count', 'yoy_change_pct'])
 
    clean = _clean_dates(df)
    result = _count_by_year_month(clean)
    result['yoy_change_pct'] = result.apply(_get_yoy_change, axis=1, grouped=result)
    return result
 
 
def get_busiest_month(df: pd.DataFrame) -> tuple:
    """Returns the calendar month (1-12) with the most total collisions across all years."""
    clean = _clean_dates(df)
    clean['month'] = pd.to_datetime(clean['OCC_DATE'], errors='coerce').dt.month.astype(int)
    monthly = clean.groupby('month').size().reset_index()
    monthly.columns = ['month', 'count']
    row = monthly.loc[monthly['count'].idxmax()]
    return int(row['month']), int(row['count'])
 
 
def get_quietest_month(df: pd.DataFrame) -> tuple:
    """Returns the calendar month (1-12) with the fewest total collisions across all years."""
    clean = _clean_dates(df)
    clean['month'] = pd.to_datetime(clean['OCC_DATE'], errors='coerce').dt.month.astype(int)
    monthly = clean.groupby('month').size().reset_index()
    monthly.columns = ['month', 'count']
    row = monthly.loc[monthly['count'].idxmin()]
    return int(row['month']), int(row['count'])
 
 
def worst_year(df: pd.DataFrame) -> tuple:
    """Returns the year with the most total collisions."""
    clean = _clean_dates(df)
    yearly = _count_by_year(clean)
    row = yearly.loc[yearly['count'].idxmax()]
    return int(row['year']), int(row['count'])
 
 
def best_year(df: pd.DataFrame) -> tuple:
    """Returns the year with the fewest total collisions."""
    clean = _clean_dates(df)
    yearly = _count_by_year(clean)
    row = yearly.loc[yearly['count'].idxmin()]
    return int(row['year']), int(row['count'])
 
 
def top_3_worst_months(df: pd.DataFrame) -> pd.DataFrame:
    """Returns the top 3 year-month combinations by collision count."""
    result = monthly_trends(df)
    return result.sort_values('collision_count', ascending=False).head(3).reset_index(drop=True)
 
 
def average_collisions_per_month(df: pd.DataFrame) -> float:
    """Returns the average number of collisions per month across the full dataset."""
    result = monthly_trends(df)
    return round(float(result['collision_count'].mean()), 2)
 
