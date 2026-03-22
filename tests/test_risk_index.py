import pytest
import pandas as pd
from src.risk_index import (
    risk_index, pedestrian_risk, cyclist_risk,
    vulnerable_user_risk, yoy_risk_trend, worst_best_year, top_3_vulnerable_years
)


def make_df():
    return pd.DataFrame({
        "AUTOMOBILE":  ["YES", "YES", "NO",  "YES"],
        "MOTORCYCLE":  ["NO",  "YES", "NO",  "NO"],
        "PASSENGER":   ["NO",  "NO",  "NO",  "NO"],
        "BICYCLE":     ["NO",  "NO",  "YES", "NO"],
        "PEDESTRIAN":  ["NO",  "NO",  "NO",  "YES"],
        "OCC_YEAR":    [2020,  2020,  2021,  2021],
    })


def test_risk_index_returns_dataframe():
    result = risk_index(make_df())
    assert isinstance(result, pd.DataFrame)


def test_risk_index_has_required_columns():
    result = risk_index(make_df())
    assert "ROAD_USER_TYPE" in result.columns
    assert "COUNT" in result.columns
    assert "RISK_SCORE" in result.columns
    assert "RISK_LEVEL" in result.columns


def test_risk_index_scores_between_0_and_1():
    result = risk_index(make_df())
    assert (result["RISK_SCORE"] >= 0).all()
    assert (result["RISK_SCORE"] <= 1).all()

def test_risk_index_automobile_count():
    result = risk_index(make_df())
    row = result[result["ROAD_USER_TYPE"] == "AUTOMOBILE"]
    assert row["COUNT"].values[0] == 3


def test_risk_index_empty_dataframe():
    df = pd.DataFrame()
    result = risk_index(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_risk_index_no_matching_columns():
    df = pd.DataFrame({"RANDOM": ["YES", "NO"]})
    result = risk_index(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_risk_index_risk_level_values():
    result = risk_index(make_df())
    valid = {"Above Average", "Below Average"}
    assert set(result["RISK_LEVEL"].unique()).issubset(valid)


def test_risk_index_sorted_descending():
    result = risk_index(make_df())
    scores = result["RISK_SCORE"].tolist()
    assert scores == sorted(scores, reverse=True)


def test_pedestrian_risk_returns_string():
    result = pedestrian_risk(make_df())
    assert isinstance(result, str)


def test_pedestrian_risk_contains_keyword():
    result = pedestrian_risk(make_df())
    assert "Pedestrian" in result or "pedestrian" in result.lower()


def test_pedestrian_risk_no_column():
    df = pd.DataFrame({"AUTOMOBILE": ["YES", "NO"]})
    result = pedestrian_risk(df)
    assert "No pedestrian data found" in result


def test_cyclist_risk_returns_string():
    result = cyclist_risk(make_df())
    assert isinstance(result, str)


def test_cyclist_risk_no_column():
    df = pd.DataFrame({"AUTOMOBILE": ["YES", "NO"]})
    result = cyclist_risk(df)
    assert "No cyclist data found" in result


def test_vulnerable_user_risk_returns_dataframe():
    result = vulnerable_user_risk(make_df())
    assert isinstance(result, pd.DataFrame)
    assert "RISK_SCORE" in result.columns


def test_vulnerable_user_risk_empty():
    df = pd.DataFrame()
    result = vulnerable_user_risk(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_vulnerable_user_risk_combined_count():
    result = vulnerable_user_risk(make_df())
    assert result["PEDESTRIAN_COUNT"].values[0] == 1
    assert result["CYCLIST_COUNT"].values[0] == 1
    assert result["COMBINED_COUNT"].values[0] == 2


def test_yoy_risk_trend_returns_dataframe():
    result = yoy_risk_trend(make_df())
    assert isinstance(result, pd.DataFrame)


def test_yoy_risk_trend_missing_year_column():
    df = pd.DataFrame({"PEDESTRIAN": ["YES", "NO"]})
    result = yoy_risk_trend(df)
    assert isinstance(result, str)


def test_yoy_risk_trend_columns():
    result = yoy_risk_trend(make_df())
    assert "YEAR" in result.columns
    assert "USER_TYPE" in result.columns
    assert "RISK_SCORE" in result.columns


def test_worst_best_year_returns_string():
    trend = yoy_risk_trend(make_df())
    result = worst_best_year(trend, "PEDESTRIAN")
    assert isinstance(result, str)
    assert "Worst year" in result


def test_worst_best_year_missing_user_type():
    trend = yoy_risk_trend(make_df())
    result = worst_best_year(trend, "UNICYCLE")
    assert "No data found" in result


def test_top_3_vulnerable_years_length():
    trend = yoy_risk_trend(make_df())
    result = top_3_vulnerable_years(trend)
    assert len(result) <= 3


def test_top_3_vulnerable_years_columns():
    trend = yoy_risk_trend(make_df())
    result = top_3_vulnerable_years(trend)
    assert "YEAR" in result.columns
    assert "COMBINED_COUNT" in result.columns