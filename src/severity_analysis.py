# severity analysis
import pandas as pd

def collision_severity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Grouping collisions by severity level using actual dataset columns.
    Returning count and percentage share per severity type.
    """
    severity_cols = ['FATALITIES', 'INJURY_COLLISIONS', 'FTR_COLLISIONS', 'PD_COLLISIONS']
    cleaned = df.dropna(subset=severity_cols).copy()

    def classify_severity(row):
        # Handling both numeric and string values
        fatalities = pd.to_numeric(row['FATALITIES'], errors='coerce') or 0
        injury = str(row['INJURY_COLLISIONS']).strip().upper()
        ftr = str(row['FTR_COLLISIONS']).strip().upper()
        pd_col = str(row['PD_COLLISIONS']).strip().upper()

        if fatalities > 0:
            return 'Fatal'
        elif injury == 'YES':
            return 'Non-Fatal Injury'
        elif ftr == 'YES':
            return 'Fail to Remain'
        elif pd_col == 'YES':
            return 'Property Damage Only'
        else:
            return 'Unknown'

    cleaned['severity'] = cleaned.apply(classify_severity, axis=1)

    grouped = cleaned.groupby('severity').size().reset_index(name='count')
    total = grouped['count'].sum()
    grouped['percentage'] = (grouped['count'] / total * 100).round(2)

    return grouped.sort_values('count', ascending=False).reset_index(drop=True)


def fatal_collisions(df: pd.DataFrame) -> pd.DataFrame:
    """Isolating and returning only fatal collision records."""
    df = df.copy()
    df['FATALITIES'] = pd.to_numeric(df['FATALITIES'], errors='coerce').fillna(0)
    return df[df['FATALITIES'] > 0].copy()



































