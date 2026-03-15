# collision severity analysis
import pandas as pd

def collision_severity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Groups collisions by severity level.
    Returns count and percentage share per severity type.
    Missing severity values are excluded.
    """
    cleaned = df.dropna(subset=['ACCLASS'])
    
    # Counting collisions per severity type
    grouped = cleaned.groupby('ACCLASS').size().reset_index(name='count')
    grouped.rename(columns={'ACCLASS': 'severity'}, inplace=True)
    
    # Calculating percentage share
    total = grouped['count'].sum()
    grouped['percentage'] = (grouped['count'] / total * 100).round(2)
    
    return grouped.sort_values('count', ascending=False).reset_index(drop=True)


def fatal_collisions(df: pd.DataFrame) -> pd.DataFrame:
    """Isolating and returning only fatal collision records."""
    return df[df['ACCLASS'] == 'Fatal'].copy()









