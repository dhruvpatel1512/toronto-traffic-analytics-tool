import pytest
import pandas as pd
from src.time_trends import collisions_by_day

# Sample data helper
def make_df(days):
    return pd.DataFrame({"OCC_DOW": days})

# Test 1: Output has correct columns
def test_collisions_by_day_columns():
    df = make_df(["Monday", "Monday", "Friday", "Saturday"])
    result = collisions_by_day(df)
    assert "day" in result.columns
    assert "count" in result.columns
    assert "percentage" in result.columns

# Test 2: Days are ordered Monday to Sunday
def test_collisions_by_day_order():
    df = make_df(["Sunday", "Monday", "Wednesday"])
    result = collisions_by_day(df)
    days = result["day"].tolist()
    assert days.index("Monday") < days.index("Wednesday")
    assert days.index("Wednesday") < days.index("Sunday")

# Test 3: Counts are correct
def test_collisions_by_day_counts():
    df = make_df(["Monday", "Monday", "Friday"])
    result = collisions_by_day(df)
    monday_count = result.loc[result["day"] == "Monday", "count"].values[0]
    assert monday_count == 2

# Test 4: Weekend vs weekday column exists
def test_collisions_by_day_weekend_column():
    df = make_df(["Monday", "Saturday", "Sunday"])
    result = collisions_by_day(df)
    assert "is_weekend" in result.columns

# Test 5: Weekend flag is correct
def test_collisions_by_day_weekend_flag():
    df = make_df(["Monday", "Saturday"])
    result = collisions_by_day(df)
    sat_flag = result.loc[result["day"] == "Saturday", "is_weekend"].values[0]
    mon_flag = result.loc[result["day"] == "Monday", "is_weekend"].values[0]
    assert sat_flag == True
    assert mon_flag == False

# Edge case: missing/unknown day values are dropped
def test_collisions_by_day_handles_missing():
    df = make_df(["Monday", None, "Friday"])
    result = collisions_by_day(df)
    assert result is not None
    assert len(result) >= 2