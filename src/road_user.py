#Collision by road user type

import pandas as pd
 
ROAD_USER_COLS = ["AUTOMOBILE", "MOTORCYCLE", "PASSENGER", "BICYCLE", "PEDESTRIAN"]

VULNERABLE_USERS = ["PEDESTRIAN", "BICYCLE"]



def _is_yes(series):
    '''Helper function to check if a series contains "YES" (case-insensitive, with whitespace stripped).'''
    return series.astype(str).str.strip().str.upper() == "YES"


def collisions_by_road_user(df: pd.DataFrame) -> pd.DataFrame:

    '''Aggregate collision counts by road user category.'''
    available_cols = [col for col in ROAD_USER_COLS if col in df.columns]
 
    if not available_cols:
        return pd.DataFrame(columns=["road_user_type", "count", "percentage"])
 
    rows = []
    for col in available_cols:
        count = (df[col].astype(str).str.strip().str.upper() == "YES").sum()
        rows.append({"road_user_type": col.capitalize(), "count": int(count)})
 
    result = pd.DataFrame(rows)
    total = result["count"].sum()

    if total == 0:
        result["percentage"] = 0.0
    else:
        result["percentage"] = (result["count"] / total * 100).round(2)
 
    return result.sort_values("count", ascending=False).reset_index(drop=True)

def vulnerable_road_users(df: pd.DataFrame) -> pd.DataFrame:
    '''Filtering collisions involving pedestrians and cyclists.'''
    missing = [c for c in ["PEDESTRIAN", "BICYCLE"] if c not in df.columns]
    if missing:
        return df.iloc[0:0]
 
    ped_mask = df["PEDESTRIAN"].astype(str).str.strip().str.upper() == "YES"
    cyc_mask = df["BICYCLE"].astype(str).str.strip().str.upper() == "YES"
 
    return df[ped_mask | cyc_mask].reset_index(drop=True)

def vulnerable_user_summary(df):
    '''Provides a summary of vulnerable road user collisions.'''
    vulnerable = vulnerable_road_users(df)
    if vulnerable.empty:
        return pd.DataFrame(columns=["road_user_type", "count", "percentage"])
 
    ped_count = (vulnerable["PEDESTRIAN"].astype(str).str.strip().str.upper() == "YES").sum()
    cyc_count = (vulnerable["BICYCLE"].astype(str).str.strip().str.upper() == "YES").sum()
 
    total = ped_count + cyc_count
    if total == 0:
        return pd.DataFrame(columns=["road_user_type", "count", "percentage"])
 
    data = [
        {"road_user_type": "Pedestrian", "count": int(ped_count), "percentage": round(ped_count / total * 100, 2)},
        {"road_user_type": "Bicycle", "count": int(cyc_count), "percentage": round(cyc_count / total * 100, 2)}
    ]
 
    return pd.DataFrame(data).sort_values("count", ascending=False).reset_index(drop=True)