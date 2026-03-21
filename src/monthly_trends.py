# US-08 Monthly Trends
import pandas as pd


def _clean_dates(df: pd.DataFrame) -> pd.DataFrame:
    """It drops rows with null OCC_DATE and raises KeyError if column is missing."""
    _ = df['OCC_DATE']
    return df.dropna(subset=['OCC_DATE']).copy()


def _get_yoy_change(row: pd.Series, grouped: pd.DataFrame) -> float:
    """Calculating year-over-year percentage change for a given row."""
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
    """Counting collisions per year and month, sorted chronologically."""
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
    """Counting total collisions per year."""
    temp = pd.DataFrame()
    temp['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'], errors='coerce')
    temp = temp.dropna(subset=['OCC_DATE'])
    temp['year'] = temp['OCC_DATE'].dt.year.astype(int)
    yearly = temp.groupby('year').size().reset_index()
    yearly.columns = ['year', 'count']
    return yearly


def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """It returns monthly collision counts and year-over-year percentage change."""
    _ = df['OCC_DATE']
    if df.empty:
        return pd.DataFrame(columns=['year', 'month', 'collision_count', 'yoy_change_pct'])
    clean = _clean_dates(df)
    result = _count_by_year_month(clean)
    result['yoy_change_pct'] = result.apply(_get_yoy_change, axis=1, grouped=result)
    return result


def get_busiest_month(df: pd.DataFrame) -> tuple:
    """It returns the calendar month with the most total collisions."""
    clean = _clean_dates(df)
    clean['month'] = pd.to_datetime(clean['OCC_DATE'], errors='coerce').dt.month.astype(int)
    monthly = clean.groupby('month').size().reset_index()
    monthly.columns = ['month', 'count']
    row = monthly.loc[monthly['count'].idxmax()]
    return int(row['month']), int(row['count'])


def get_quietest_month(df: pd.DataFrame) -> tuple:
    """it returns the calendar month with the fewest total collisions."""
    clean = _clean_dates(df)
    clean['month'] = pd.to_datetime(clean['OCC_DATE'], errors='coerce').dt.month.astype(int)
    monthly = clean.groupby('month').size().reset_index()
    monthly.columns = ['month', 'count']
    row = monthly.loc[monthly['count'].idxmin()]
    return int(row['month']), int(row['count'])


def worst_year(df: pd.DataFrame) -> tuple:
    """It returns the year with the most total collisions."""
    clean = _clean_dates(df)
    yearly = _count_by_year(clean)
    row = yearly.loc[yearly['count'].idxmax()]
    return int(row['year']), int(row['count'])


def best_year(df: pd.DataFrame) -> tuple:
    """It returns the year with the fewest total collisions."""
    clean = _clean_dates(df)
    yearly = _count_by_year(clean)
    row = yearly.loc[yearly['count'].idxmin()]
    return int(row['year']), int(row['count'])


def top_3_worst_months(df: pd.DataFrame) -> pd.DataFrame:
    """It returns the top 3 year-month combinations by collision count."""
    result = monthly_trends(df)
    return result.sort_values('collision_count', ascending=False).head(3).reset_index(drop=True)


def average_collisions_per_month(df: pd.DataFrame) -> float:
    """Returning the average number of collisions per month."""
    result = monthly_trends(df)
    return round(float(result['collision_count'].mean()), 2)