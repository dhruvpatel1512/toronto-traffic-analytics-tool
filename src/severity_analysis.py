# severity analysis

import numpy as np
import pandas as pd

def _classify_severity(cleaned):
    """Assigning severity label to each row based on collision type columns."""
    fatalities = pd.to_numeric(cleaned['FATALITIES'], errors='coerce').fillna(0)
    injury = cleaned['INJURY_COLLISIONS'].astype(str).str.strip().str.upper()
    ftr = cleaned['FTR_COLLISIONS'].astype(str).str.strip().str.upper()
    pd_col = cleaned['PD_COLLISIONS'].astype(str).str.strip().str.upper()

    conditions = [
        fatalities > 0,
        injury == 'YES',
        ftr == 'YES',
        pd_col == 'YES',
    ]
    labels = ['Fatal', 'Non-Fatal Injury', 'Fail to Remain', 'Property Damage Only']
    cleaned['severity'] = np.select(conditions, labels, default='Unknown')
    return cleaned


def collision_severity(df: pd.DataFrame) -> pd.DataFrame:
    """Grouping collisions by severity level and 
    returning count and percentage share per severity type.
    """
    severity_cols = ['FATALITIES', 'INJURY_COLLISIONS', 'FTR_COLLISIONS', 'PD_COLLISIONS']
    if not all(col in df.columns for col in severity_cols):
        return pd.DataFrame(columns=['severity', 'count', 'percentage'])

    cleaned = df.dropna(subset=severity_cols).copy()
    cleaned = _classify_severity(cleaned)

    grouped = cleaned.groupby('severity').size().reset_index(name='count')
    total = grouped['count'].sum()
    grouped['percentage'] = 0.0 if total == 0 else (grouped['count'] / total * 100).round(2)

    return grouped.sort_values('count', ascending=False).reset_index(drop=True)

def fatal_collisions(df: pd.DataFrame) -> pd.DataFrame:
    """Isolating and returning only fatal collision records."""
    df = df.copy()
    df['FATALITIES'] = pd.to_numeric(df['FATALITIES'], errors='coerce').fillna(0)
    return df[df['FATALITIES'] > 0].copy()
































