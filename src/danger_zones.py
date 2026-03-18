import pandas as pd


#US-09 Top Danger Zones


def _filter_zero_coords(df: pd.DataFrame) -> pd.DataFrame:
    """Removing rows where latitude or longitude is zero or null."""
    df = df.dropna(subset=['LATITUDE', 'LONGITUDE'])
    df = df[(df['LATITUDE'] != 0) & (df['LONGITUDE'] != 0)]
    return df.copy()


def _group_by_location(df: pd.DataFrame) -> pd.DataFrame:
    """Grouping collisions by rounded lat/lng and counts them."""
    df = df.copy()
    df['lat'] = df['LATITUDE'].round(4)
    df['lon'] = df['LONGITUDE'].round(4)
    grouped = df.groupby(['lat', 'lon']).size().reset_index()
    grouped.columns = ['lat', 'lon', 'collision_count']
    return grouped.sort_values('collision_count', ascending=False).reset_index(drop=True)


def _add_severity_breakdown(df: pd.DataFrame, clean: pd.DataFrame) -> pd.DataFrame:
    """Adding severity breakdown columns to the grouped location DataFrame."""
    clean = clean.copy()
    clean['lat'] = clean['LATITUDE'].round(4)
    clean['lon'] = clean['LONGITUDE'].round(4)

    severity = (
        clean.groupby(['lat', 'lon', 'ACCLASS'])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )

    result = df.merge(severity, on=['lat', 'lon'], how='left')
    return result


def top_danger_zones(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """It returns top N locations by collision count with severity breakdown.


    Args:
        df: Toronto collisions DataFrame.
        top_n: Number of top locations to return. Defaults to 10.

    Returns:
        DataFrame with lat, lon, collision_count, and severity breakdown columns.
    """
    if 'LATITUDE' not in df.columns or 'LONGITUDE' not in df.columns:
        raise KeyError("DataFrame must contain 'LATITUDE' and 'LONGITUDE' columns.")

    if df.empty:
        return pd.DataFrame(columns=['lat', 'lon', 'collision_count'])

    clean = _filter_zero_coords(df)

    if clean.empty:
        return pd.DataFrame(columns=['lat', 'lon', 'collision_count'])

    grouped = _group_by_location(clean)
    top = grouped.head(top_n).copy()

    if 'ACCLASS' in df.columns:
        top = _add_severity_breakdown(top, clean)

    return top.reset_index(drop=True)