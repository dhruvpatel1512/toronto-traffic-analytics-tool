import pandas as pd

ROAD_USER_COLS = ['AUTOMOBILE', 'MOTORCYCLE', 'PASSENGER', 'BICYCLE', 'PEDESTRIAN']


def risk_index(df):
    """
    Calculate risk score per road user type.
    Risk score = count for that type / total collisions.
    Returns DataFrame with ROAD_USER_TYPE, COUNT, RISK_SCORE, RISK_LEVEL.
    """
    total = len(df)
    if total == 0:
        return pd.DataFrame(columns=['ROAD_USER_TYPE', 'COUNT', 'RISK_SCORE', 'RISK_LEVEL'])

    available = [col for col in ROAD_USER_COLS if col in df.columns]
    if not available:
        return pd.DataFrame(columns=['ROAD_USER_TYPE', 'COUNT', 'RISK_SCORE', 'RISK_LEVEL'])

    rows = []
    for col in available:
        count = (df[col].str.upper() == 'YES').sum()
        rows.append({'ROAD_USER_TYPE': col, 'COUNT': count})

    result = pd.DataFrame(rows)
    result['RISK_SCORE'] = (result['COUNT'] / total).round(4)

    #flag above/below average risk
    avg_score = result['RISK_SCORE'].mean()
    result['RISK_LEVEL'] = result['RISK_SCORE'].apply(
        lambda x: 'Above Average' if x > avg_score else 'Below Average'
    )

    result = result.sort_values('RISK_SCORE', ascending=False).reset_index(drop=True)
    return result


def pedestrian_risk(df):
    """Return formatted string summary for pedestrian risk."""
    result = risk_index(df)
    mask = result['ROAD_USER_TYPE'].str.upper() == 'PEDESTRIAN'
    ped = result[mask].reset_index(drop=True)
    if ped.empty:
        return "No pedestrian data found."
    return (
        f"Pedestrian risk score: {ped['RISK_SCORE'].values[0]} "
        f"({ped['RISK_LEVEL'].values[0]})\n"
        f"Pedestrian collision count: {ped['COUNT'].values[0]}"
    )


def cyclist_risk(df):
    """Return formatted string summary for cyclist risk."""
    result = risk_index(df)
    mask = result['ROAD_USER_TYPE'].str.upper() == 'BICYCLE'
    cyc = result[mask].reset_index(drop=True)
    if cyc.empty:
        return "No cyclist data found."
    return (
        f"Cyclist risk score: {cyc['RISK_SCORE'].values[0]} "
        f"({cyc['RISK_LEVEL'].values[0]})\n"
        f"Cyclist collision count: {cyc['COUNT'].values[0]}"
    )


def vulnerable_user_risk(df):
    """
    Combined risk score for pedestrians and cyclists together.
    Returns a single-row summary DataFrame.
    """
    total = len(df)
    if total == 0:
        return pd.DataFrame(columns=['GROUP', 'PEDESTRIAN_COUNT', 'CYCLIST_COUNT', 'COMBINED_COUNT', 'RISK_SCORE'])

    ped_count = 0
    cyc_count = 0

    if 'PEDESTRIAN' in df.columns:
        ped_count = (df['PEDESTRIAN'].str.upper() == 'YES').sum()
    if 'BICYCLE' in df.columns:
        cyc_count = (df['BICYCLE'].str.upper() == 'YES').sum()

    combined = ped_count + cyc_count
    result = pd.DataFrame([{
        'GROUP': 'Pedestrian + Cyclist',
        'PEDESTRIAN_COUNT': ped_count,
        'CYCLIST_COUNT': cyc_count,
        'COMBINED_COUNT': combined,
        'RISK_SCORE': round(combined / total, 4)
    }])
    return result

def _compute_yearly_risk(year, group, available_cols):
    """Computing risk score per road user type for a single year."""
    total = len(group)
    rows = []
    for col in available_cols:
        count = (group[col].str.upper() == 'YES').sum()
        rows.append({
            'YEAR': year,
            'USER_TYPE': col,
            'COUNT': count,
            'RISK_SCORE': round(count / total, 4)
        })
    return rows


def yoy_risk_trend(df):
    """This inculdes these three:
    Year-over-year risk score for pedestrians, cyclists and automobiles.
    Risk score per year = involved count/total collisions that year.
    Returns DataFrame or a no-data message string.
    """
    if 'OCC_YEAR' not in df.columns:
        return "No year data available."

    available = [col for col in ['PEDESTRIAN', 'BICYCLE', 'AUTOMOBILE'] if col in df.columns]
    if not available:
        return "No year data available."

    rows = []
    for year, group in df.groupby('OCC_YEAR'):
        rows.extend(_compute_yearly_risk(year, group, available))

    return pd.DataFrame(rows).sort_values(['USER_TYPE', 'YEAR']).reset_index(drop=True)

def worst_best_year(trend, user_type):
    """Returning worst year, best year and avg risk score for a given user type."""
    filtered = trend[trend['USER_TYPE'] == user_type]
    if filtered.empty:
        return f"No data found for {user_type}."
    worst = filtered.loc[filtered['RISK_SCORE'].idxmax(), 'YEAR']
    best = filtered.loc[filtered['RISK_SCORE'].idxmin(), 'YEAR']
    avg = round(filtered['RISK_SCORE'].mean(), 4)
    worst_score = filtered['RISK_SCORE'].max()
    best_score = filtered['RISK_SCORE'].min()
    return (
        f"Worst year: {worst} (risk score: {worst_score})\n"
        f"Safest year: {best} (risk score: {best_score})\n"
        f"Avg risk score: {avg}"
    )


def top_3_vulnerable_years(trend):
    """Returning top 3 worst years for pedestrians and cyclists combined."""
    combined = trend[trend['USER_TYPE'].isin(['PEDESTRIAN', 'BICYCLE'])]
    combined = combined.groupby('YEAR')['COUNT'].sum().reset_index()
    combined.columns = ['YEAR', 'COMBINED_COUNT']
    combined = combined.sort_values('COMBINED_COUNT', ascending=False).reset_index(drop=True)
    return combined.head(3)