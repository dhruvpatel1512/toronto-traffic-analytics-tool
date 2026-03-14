# collision severity analysis
import pandas as pd

def collision_severity(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.dropna(subset=['ACCLASS'])
    grouped = cleaned.groupby('ACCLASS').size().reset_index(name='count')
    grouped.rename(columns={'ACCLASS': 'severity'}, inplace=True)
    total = grouped['count'].sum()
    grouped['percentage'] = (grouped['count'] / total * 100).round(2)
    grouped = grouped.sort_values('count', ascending=False).reset_index(drop=True)
    return grouped

def fatal_collisions(df: pd.DataFrame) -> pd.DataFrame:
    return df[df['ACCLASS'] == 'Fatal'].copy()