import pytest
import pandas as pd
from src.time_trends import (collisions_by_day, get_busiest_day, get_safest_day,
                              weekend_weekday_split, average_per_day_type, top_3_dangerous_days)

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

# Test 6: Missing/unknown day values are dropped
def test_collisions_by_day_handles_missing():
    df = make_df(["Monday", None, "Friday"])
    result = collisions_by_day(df)
    assert result is not None
    assert len(result) >= 2

# Edge case: empty dataframe returns empty result
def test_collisions_by_day_empty_df():
    df = pd.DataFrame({"OCC_DOW": []})
    result = collisions_by_day(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0

# Edge case: all missing values returns empty result
def test_collisions_by_day_all_none():
    df = pd.DataFrame({"OCC_DOW": [None, None, None]})
    result = collisions_by_day(df)
    assert len(result) == 0

# Edge case: unknown day values are ignored
def test_collisions_by_day_unknown_values():
    df = make_df(["Monday", "Funday", "Someday", "Friday"])
    result = collisions_by_day(df)
    days = result["day"].tolist()
    assert "Funday" not in days
    assert "Someday" not in days

# Edge case: single day only
def test_collisions_by_day_single_day():
    df = make_df(["Wednesday", "Wednesday", "Wednesday"])
    result = collisions_by_day(df)
    assert len(result) == 1
    assert result["count"].values[0] == 3
    assert result["percentage"].values[0] == 100.0

# Edge case: busiest day returns correct day
def test_get_busiest_day():
    df = make_df(["Monday", "Monday", "Monday", "Friday", "Friday"])
    day, count = get_busiest_day(df)
    assert day == "Monday"
    assert count == 3

# Edge case: safest day returns correct day
def test_get_safest_day():
    df = make_df(["Monday", "Monday", "Friday"])
    day, count = get_safest_day(df)
    assert day == "Friday"
    assert count == 1

# Edge case: weekend split adds up to 100%
def test_weekend_weekday_split_totals():
    df = make_df(["Monday", "Tuesday", "Saturday", "Sunday"])
    split = weekend_weekday_split(df)
    total_pct = split["weekday_pct"] + split["weekend_pct"]
    assert round(total_pct, 1) == 100.0

# Edge case: top 3 returns max 3 rows
def test_top_3_dangerous_days_length():
    df = make_df(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
    result = top_3_dangerous_days(df)
    assert len(result) <= 3