#Collision by road user type

import pandas as pd

INVTYPE_COL = "INVTYPE"
 
ROAD_USER_COLS = ["AUTOMOBILE", "MOTORCYCLE", "PASSENGER", "BICYCLE", "PEDESTRIAN"]

def _map_to_category(raw_series: pd.Series) -> pd.Series:
    """Map raw INVTYPE values to high-level road user categories."""
    lookup: dict[str, str] = {}
    for category, keywords in ROAD_USER_COLS.items():
        for kw in keywords:
            lookup[kw] = category
 
    return raw_series.map(lookup).fillna("Other")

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
    result["percentage"] = (result["count"] / total * 100).round(2)
 
    return result.sort_values("count", ascending=False).reset_index(drop=True)

def _normalise_invtype(df: pd.DataFrame) -> pd.Series:
    raise NotImplementedError

def vulnerable_road_users(df: pd.DataFrame) -> pd.DataFrame:
    '''Filtering collisions involving pedestrians and cyclists.'''
    missing = [c for c in ["PEDESTRIAN", "BICYCLE"] if c not in df.columns]
    if missing:
        return df.iloc[0:0]
 
    ped_mask = df["PEDESTRIAN"].astype(str).str.strip().str.upper() == "YES"
    cyc_mask = df["BICYCLE"].astype(str).str.strip().str.upper() == "YES"
 
    return df[ped_mask | cyc_mask].reset_index(drop=True)