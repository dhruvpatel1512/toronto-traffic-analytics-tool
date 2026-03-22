import pytest
import pandas as pd

from src.time_trends import average_per_day_type, top_3_dangerous_days
from src.monthly_trends import get_busiest_month, get_quietest_month, worst_year, best_year, top_3_worst_months, average_collisions_per_month    
from src.severity_analysis import fatal_collisions
 

#neighbourhoods 
def make_neighbourhood_df():
    return pd.DataFrame({
        "NEIGHBOURHOOD_158": [
            "Waterfront Communities", "Waterfront Communities", "Waterfront Communities",
            "Kensington-Chinatown", "Kensington-Chinatown",
            "Bay-Cloverhill",
        ]
    })
 

# time_trends
def make_day_df():
    days = ["Monday", "Monday", "Monday", "Tuesday", "Tuesday",
            "Wednesday", "Saturday", "Sunday"]
    return pd.DataFrame({"OCC_DOW": days})
 
 
def test_average_per_day_type_returns_dict():
    result = average_per_day_type(make_day_df())
    assert "avg_weekday" in result
    assert "avg_weekend_day" in result
 
 
def test_average_per_day_type_values_are_numeric():
    result = average_per_day_type(make_day_df())
    assert isinstance(result["avg_weekday"], float)
    assert isinstance(result["avg_weekend_day"], float)
 
 
def test_top_3_dangerous_days_returns_dataframe():
    result = top_3_dangerous_days(make_day_df())
    assert isinstance(result, pd.DataFrame)
 
 
def test_top_3_dangerous_days_max_3_rows():
    result = top_3_dangerous_days(make_day_df())
    assert len(result) <= 3
 
 
def test_top_3_dangerous_days_sorted_descending():
    result = top_3_dangerous_days(make_day_df())
    counts = result["count"].tolist()
    assert counts == sorted(counts, reverse=True)
 
 
# monthly_trends
 
def make_date_df():
    data = {
        "OCC_DATE": [
            "2020-06-01", "2020-06-15",
            "2021-01-10", "2021-01-20", "2021-01-30", "2021-02-05",
            "2019-03-05",
        ]
    }
    df = pd.DataFrame(data)
    df["OCC_DATE"] = pd.to_datetime(df["OCC_DATE"])
    return df
 
 
def test_get_busiest_month_returns_tuple():
    df = make_date_df()
    month, count = get_busiest_month(df)
    assert isinstance(month, int)
    assert isinstance(count, int)
 
 
def test_get_busiest_month_is_correct():
    df = make_date_df()
    month, count = get_busiest_month(df)
    assert month == 1
    assert count == 3
 
 
def test_get_quietest_month_returns_tuple():
    df = make_date_df()
    month, count = get_quietest_month(df)
    assert isinstance(month, int)
    assert isinstance(count, int)
 
 
def test_get_quietest_month_not_busiest():
    df = make_date_df()
    busy_month, _ = get_busiest_month(df)
    quiet_month, _ = get_quietest_month(df)
    assert busy_month != quiet_month
 
 
def test_worst_year_returns_tuple():
    df = make_date_df()
    year, count = worst_year(df)
    assert isinstance(year, int)
    assert isinstance(count, int)
 
 
def test_worst_year_is_correct():
    df = make_date_df()
    year, count = worst_year(df)
    assert year == 2021
    assert count == 4
 
 
def test_best_year_returns_tuple():
    df = make_date_df()
    year, count = best_year(df)
    assert isinstance(year, int)
    assert isinstance(count, int)
 
 
def test_best_year_is_not_worst():
    df = make_date_df()
    w_year, _ = worst_year(df)
    b_year, _ = best_year(df)
    assert w_year != b_year
 
 
def test_top_3_worst_months_returns_dataframe():
    df = make_date_df()
    result = top_3_worst_months(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) <= 3
 
 
def test_top_3_worst_months_sorted_descending():
    df = make_date_df()
    result = top_3_worst_months(df)
    counts = result["collision_count"].tolist()
    assert counts == sorted(counts, reverse=True)
 
 
def test_average_collisions_per_month_returns_float():
    df = make_date_df()
    result = average_collisions_per_month(df)
    assert isinstance(result, float)
 
 
def test_average_collisions_per_month_is_positive():
    df = make_date_df()
    result = average_collisions_per_month(df)
    assert result > 0

#severity
 
def test_fatal_collisions_returns_dataframe():
    df = pd.DataFrame({
        "FATALITIES": [1, 0, 2, 0],
        "OTHER_COL": ["a", "b", "c", "d"],
    })
    result = fatal_collisions(df)
    assert isinstance(result, pd.DataFrame)
 
 
def test_fatal_collisions_only_fatals():
    df = pd.DataFrame({
        "FATALITIES": [1, 0, 2, 0],
    })
    result = fatal_collisions(df)
    assert len(result) == 2
    assert (result["FATALITIES"] > 0).all()
 
 
def test_fatal_collisions_empty_when_none():
    df = pd.DataFrame({"FATALITIES": [0, 0, 0]})
    result = fatal_collisions(df)
    assert len(result) == 0
 
 
def test_fatal_collisions_handles_string_fatalities():
    df = pd.DataFrame({"FATALITIES": ["1", "0", "abc"]})
    result = fatal_collisions(df)
    assert len(result) == 1