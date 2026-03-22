import pytest
import pandas as pd
from src.road_user import collisions_by_road_user, vulnerable_road_users, vulnerable_user_summary


def make_df():
    return pd.DataFrame({
        "AUTOMOBILE":  ["YES", "YES", "NO",  "YES", "NO"],
        "MOTORCYCLE":  ["NO",  "YES", "NO",  "NO",  "NO"],
        "PASSENGER":   ["NO",  "NO",  "NO",  "NO",  "NO"],
        "BICYCLE":     ["NO",  "NO",  "YES", "NO",  "YES"],
        "PEDESTRIAN":  ["NO",  "NO",  "NO",  "YES", "YES"],
    })


def test_collisions_by_road_user_returns_dataframe():
    result = collisions_by_road_user(make_df())
    assert isinstance(result, pd.DataFrame)


def test_collisions_by_road_user_has_required_columns():
    result = collisions_by_road_user(make_df())
    assert "road_user_type" in result.columns
    assert "count" in result.columns
    assert "percentage" in result.columns


def test_collisions_by_road_user_automobile_count():
    result = collisions_by_road_user(make_df())
    row = result[result["road_user_type"] == "Automobile"]
    assert row["count"].values[0] == 3

def test_collisions_by_road_user_percentage_sums_to_100():
    result = collisions_by_road_user(make_df())
    assert abs(result["percentage"].sum() - 100.0) < 0.01


def test_collisions_by_road_user_sorted_descending():
    result = collisions_by_road_user(make_df())
    counts = result["count"].tolist()
    assert counts == sorted(counts, reverse=True)

def test_collisions_by_road_user_no_matching_columns():
    df = pd.DataFrame({"RANDOM_COL": ["YES", "NO"]})
    result = collisions_by_road_user(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_collisions_by_road_user_all_no_values():
    df = pd.DataFrame({
        "AUTOMOBILE": ["NO", "NO"],
        "BICYCLE": ["NO", "NO"],
    })
    result = collisions_by_road_user(df)
    assert (result["percentage"] == 0.0).all()


def test_collisions_by_road_user_case_insensitive():
    df = pd.DataFrame({
        "AUTOMOBILE": ["yes", "Yes", "YES"],
        "BICYCLE": ["NO", "NO", "NO"],
    })
    result = collisions_by_road_user(df)
    row = result[result["road_user_type"] == "Automobile"]
    assert row["count"].values[0] == 3


def test_vulnerable_road_users_returns_correct_rows():
    result = vulnerable_road_users(make_df())
    assert isinstance(result, pd.DataFrame)
    ped = (result["PEDESTRIAN"].str.upper() == "YES")
    cyc = (result["BICYCLE"].str.upper() == "YES")
    assert (ped | cyc).all()


def test_vulnerable_road_users_missing_columns_returns_empty():
    df = pd.DataFrame({"AUTOMOBILE": ["YES", "YES"]})
    result = vulnerable_road_users(df)
    assert len(result) == 0


def test_vulnerable_user_summary_returns_dataframe():
    result = vulnerable_user_summary(make_df())
    assert isinstance(result, pd.DataFrame)
    assert "road_user_type" in result.columns
    assert "count" in result.columns
    assert "percentage" in result.columns


def test_vulnerable_user_summary_percentages_sum_to_100():
    result = vulnerable_user_summary(make_df())
    assert abs(result["percentage"].sum() - 100.0) < 0.01


def test_vulnerable_user_summary_empty_when_none():
    df = pd.DataFrame({
        "PEDESTRIAN": ["NO", "NO"],
        "BICYCLE": ["NO", "NO"],
    })
    result = vulnerable_user_summary(df)
    assert len(result) == 0

def test_vulnerable_road_users_index_reset():
    result = vulnerable_road_users(make_df())
    assert list(result.index) == list(range(len(result)))