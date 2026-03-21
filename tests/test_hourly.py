import pytest
import pandas as pd
from src.hourly import collisions_by_hour, get_peak_hour


def make_df(hours):
    return pd.DataFrame({"OCC_HOUR": hours})


def test_collisions_by_hour_returns_dataframe():
    df = make_df([8, 9, 10, 8, 8])
    result = collisions_by_hour(df)
    assert isinstance(result, pd.DataFrame)


def test_collisions_by_hour_has_required_columns():
    df = make_df([8, 9, 10])
    result = collisions_by_hour(df)
    assert "hour" in result.columns
    assert "count" in result.columns
    assert "percentage" in result.columns


def test_collisions_by_hour_correct_count():
    df = make_df([8, 8, 8, 9])
    result = collisions_by_hour(df)
    row = result[result["hour"] == 8]
    assert row["count"].values[0] == 3


def test_collisions_by_hour_percentage_sums_to_100():
    df = make_df([8, 9, 10, 22])
    result = collisions_by_hour(df)
    assert abs(result["percentage"].sum() - 100.0) < 0.01


def test_collisions_by_hour_sorted_by_hour():
    df = make_df([22, 5, 8, 13])
    result = collisions_by_hour(df)
    hours = result["hour"].tolist()
    assert hours == sorted(hours)


def test_collisions_by_hour_has_time_of_day():
    df = make_df([8, 14, 20, 2])
    result = collisions_by_hour(df)
    assert "time_of_day" in result.columns


def test_collisions_by_hour_time_of_day_labels():
    df = make_df([6, 12, 18, 0])
    result = collisions_by_hour(df)
    labels = result.set_index("hour")["time_of_day"].to_dict()
    assert labels[6] == "Morning"
    assert labels[12] == "Afternoon"
    assert labels[18] == "Evening"
    assert labels[0] == "Night"


def test_collisions_by_hour_missing_column():
    df = pd.DataFrame({"OTHER": [1, 2, 3]})
    result = collisions_by_hour(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_collisions_by_hour_invalid_hours_dropped():
    df = make_df([8, 25, -1, 9])
    result = collisions_by_hour(df)
    hours = result["hour"].tolist()
    assert 25 not in hours
    assert -1 not in hours


def test_collisions_by_hour_nan_values_dropped():
    df = make_df([8, None, 9])
    result = collisions_by_hour(df)
    assert result["count"].sum() == 2


def test_get_peak_hour_returns_correct_hour():
    df = make_df([8, 8, 8, 9, 9])
    peak = get_peak_hour(df)
    assert peak == 8


def test_get_peak_hour_empty_returns_none():
    df = pd.DataFrame({"OCC_HOUR": []})
    result = get_peak_hour(df)
    assert result is None


def test_get_peak_hour_missing_column_returns_none():
    df = pd.DataFrame({"OTHER": [1, 2]})
    result = get_peak_hour(df)
    assert result is None


def test_collisions_by_hour_single_hour_100_percent():
    df = make_df([14, 14, 14])
    result = collisions_by_hour(df)
    assert result["percentage"].values[0] == 100.0


# Edge case
def test_collisions_by_hour_all_nan():
    df = make_df([None, None, None])
    result = collisions_by_hour(df)
    assert len(result) == 0