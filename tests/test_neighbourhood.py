import pandas as pd
import pytest
from src.neighbourhood import collisions_by_neighbourhood, top_10_neighbourhoods
 
#firstly sample data based testing
def sample_data() -> pd.DataFrame:
    """Minimal DataFrame that mimics the Toronto collisions dataset."""
    return pd.DataFrame({
        "NEIGHBOURHOOD_158": [
            "Waterfront Communities",
            "Waterfront Communities",
            "Waterfront Communities",
            "Kensington-Chinatown",
            "Kensington-Chinatown",
            "Bay-Cloverhill",
            "Bay-Cloverhill",
            "Bay-Cloverhill",
            "Bay-Cloverhill",
            "Annex",
        ],
        "ACCLASS": ["P", "P", "F", "P", "P", "P", "P", "P", "F", "P"],
    })

#now with missing and empty data 
def sample_data_with_missing() -> pd.DataFrame:
    """DataFrame with null, empty string, and NSA placeholder values."""
    return pd.DataFrame({
        "NEIGHBOURHOOD_158": [
            "Waterfront Communities",
            None,
            "Kensington-Chinatown",
            "NSA",
            "Bay-Cloverhill",
            "",
            "Annex",
            "Waterfront Communities",
        ],
        "ACCLASS": ["P", "P", "P", "P", "P", "P", "P", "F"],
    })


def empty_data() -> pd.DataFrame:
    return pd.DataFrame(columns=["NEIGHBOURHOOD_158", "ACCLASS"])

#checking for shape and columns
def test_returns_dataframe():
    """Result has to be a pandas DataFrame."""
    result = collisions_by_neighbourhood(sample_data())
    assert isinstance(result, pd.DataFrame)
 
 
def test_output_has_required_columns():
    """Result must have neighbourhood, count, percentage, and rank."""
    result = collisions_by_neighbourhood(sample_data())
    required = {"neighbourhood", "count", "percentage", "rank"}
    assert required.issubset(set(result.columns))
 
 
def test_count_values_are_correct():
    """Waterfront Communities appears 3 times — so must count 3."""
    result = collisions_by_neighbourhood(sample_data())
    row = result[result["neighbourhood"] == "Waterfront Communities"]
    assert not row.empty
    assert row["count"].values[0] == 3

def test_percentage_sums_to_100():
    """Sum of all percentages must equal 100.0."""
    result = collisions_by_neighbourhood(sample_data())
    assert abs(result["percentage"].sum() - 100.0) < 0.01
 
 
def test_percentage_value_is_correct():
    """Waterfront Communities is 3 rows out of 10, so percentage must be 30.0."""
    result = collisions_by_neighbourhood(sample_data())
    row = result[result["neighbourhood"] == "Waterfront Communities"]
    assert abs(row["percentage"].values[0] - 30.0) < 0.01
 
 
def test_result_sorted_descending_by_count():
    """Rows must be ordered in an descending order by collision count."""
    result = collisions_by_neighbourhood(sample_data())
    counts = result["count"].tolist()
    assert counts == sorted(counts, reverse=True)
 
 
def test_rank_starts_at_one():
    """The neighbourhood with the highest count must be ranked 1."""
    result = collisions_by_neighbourhood(sample_data())
    assert result["rank"].min() == 1
 
 
def test_rank_one_has_highest_count():
    """Rank 1st row must have the maximum collision count logcailly."""
    result = collisions_by_neighbourhood(sample_data())
    top = result[result["rank"] == 1]
    assert top["count"].values[0] == result["count"].max()


#handeling missing neighbour hood values

def test_none_values_excluded():
    """Rows where NEIGHBOURHOOD_158 is None must be dropped."""
    result = collisions_by_neighbourhood(sample_data_with_missing())
    assert None not in result["neighbourhood"].values
 
 
def test_empty_string_excluded():
    """Rows where NEIGHBOURHOOD_158 is an empty string must be dropped."""
    result = collisions_by_neighbourhood(sample_data_with_missing())
    assert "" not in result["neighbourhood"].values
 
 
def test_nsa_placeholder_excluded():
    """Rows where NEIGHBOURHOOD_158 is 'NSA' must be dropped."""
    result = collisions_by_neighbourhood(sample_data_with_missing())
    assert "NSA" not in result["neighbourhood"].values
 
 
def test_percentage_still_sums_to_100_after_filtering():
    """Percentages equal to 100 even after invalid rows are removed."""
    result = collisions_by_neighbourhood(sample_data_with_missing())
    assert abs(result["percentage"].sum() - 100.0) < 0.01
 
#edge cases
def test_empty_dataframe_returns_empty_result():
    """Empty input must return an empty DataFrame, not raise an error."""
    result = collisions_by_neighbourhood(empty_data())
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0
 
 
def test_missing_column_returns_empty_result():
    """DataFrame without NEIGHBOURHOOD_158 column must return empty result."""
    df = pd.DataFrame({"OTHER_COL": [1, 2, 3]})
    result = collisions_by_neighbourhood(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0

#top_10_neighbourhoods

def test_top_10_returns_dataframe():
    """top_10_neighbourhoods must return a DataFrame."""
    result = top_10_neighbourhoods(sample_data())
    assert isinstance(result, pd.DataFrame)
 
 
def test_top_10_caps_at_10_rows():
    """Result must have at most 10 rows regardless of dataset size."""
    large = pd.DataFrame({
        "NEIGHBOURHOOD_158": [f"Area-{i}" for i in range(50)],
        "ACCLASS": ["P"] * 50,
    })
    result = top_10_neighbourhoods(large)
    assert len(result) <= 10
 
 
def test_top_10_returns_highest_count_neighbourhoods():
    """top_10 must return the same top rows as the full ranked result."""
    full = collisions_by_neighbourhood(sample_data())
    top = top_10_neighbourhoods(sample_data())
    expected = full.nlargest(min(10, len(full)), "count")["neighbourhood"].tolist()
    assert top["neighbourhood"].tolist() == expected

