import pandas as pd


def collisions_by_hour(df):
    """
    Groups collisions by hour of day.
    Returns a DataFrame with count, percentage, and peak hour flag.
    """
    if 'OCC_HOUR' not in df.columns:
        return pd.DataFrame(columns=['hour', 'count', 'percentage'])

    # drop missing hour values
    hour_data = df['OCC_HOUR'].dropna()

    # keep only valid hours 0-23
    hour_data = hour_data[hour_data.between(0, 23)]

    counts = hour_data.value_counts().reset_index()
    counts.columns = ['hour', 'count']
    counts = counts.sort_values('hour').reset_index(drop=True)

    total = counts['count'].sum()
    counts['percentage'] = (counts['count'] / total * 100).round(2)

    return counts


def get_peak_hour(df):
    """Returns the hour with the highest number of collisions."""
    hourly = collisions_by_hour(df)
    if hourly.empty:
        return None
    return int(hourly.loc[hourly['count'].idxmax(), 'hour'])


