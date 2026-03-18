import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.danger_zones import top_danger_zones


def make_sample_data():
    """Creating a sample DataFrame with coordinates and severity for testing."""
    data = {
        'LATITUDE':  [43.6500, 43.6500, 43.6500, 43.7000, 43.7000, 43.7500, 0.0000, None],
        'LONGITUDE': [-79.3800, -79.3800, -79.3800, -79.4000, -79.4000, -79.4500, 0.0000, None],
        'ACCLASS':   ['Property Damage Only', 'Fatal', 'Non-Fatal Injury',
                      'Property Damage Only', 'Non-Fatal Injury',
                      'Property Damage Only', 'Fatal', 'Non-Fatal Injury'],
    }
    return pd.DataFrame(data)


#Core output tests

def test_top_danger_zones_returns_dataframe():
    """Testing if the function returns a DataFrame."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert isinstance(result, pd.DataFrame)


def test_top_danger_zones_has_required_columns():
    """Testing if the output contains lat, lon, and collision_count columns."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert 'lat' in result.columns
    assert 'lon' in result.columns
    assert 'collision_count' in result.columns


def test_top_danger_zones_sorted_by_count_descending():
    """Testing that results are sorted highest collision count first."""
    df = make_sample_data()
    result = top_danger_zones(df)
    counts = result['collision_count'].tolist()
    assert counts == sorted(counts, reverse=True)


def test_top_danger_zones_correct_top_count():
    """Testing that the top location has the correct collision count."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert result.iloc[0]['collision_count'] == 3


def test_top_danger_zones_respects_top_n():
    """Testing that top_n parameter limits the number of rows returned."""
    df = make_sample_data()
    result = top_danger_zones(df, top_n=2)
    assert len(result) == 2


def test_top_danger_zones_top_n_larger_than_data():
    """Testing that top_n larger than available locations returns all locations."""
    df = make_sample_data()
    result = top_danger_zones(df, top_n=100)
    assert len(result) <= 100


def test_top_danger_zones_excludes_zero_coords():
    """Testing if the rows with zero latitude/longitude are excluded."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert (result['lat'] != 0).all()
    assert (result['lon'] != 0).all()


def test_top_danger_zones_excludes_null_coords():
    """Testing if the rows with null coordinates are excluded."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert result['lat'].notna().all()
    assert result['lon'].notna().all()


def test_top_danger_zones_streamlit_map_compatible():
    """Testing if the output columns are named lat and lon for st.map() compatibility."""
    df = make_sample_data()
    result = top_danger_zones(df)
    assert 'lat' in result.columns
    assert 'lon' in result.columns


def test_top_danger_zones_includes_severity_breakdown():
    """Testing that severity columns are included when ACCLASS is present."""
    df = make_sample_data()
    result = top_danger_zones(df)
    severity_cols = [c for c in result.columns if c not in ['lat', 'lon', 'collision_count']]
    assert len(severity_cols) > 0


# --- Edge cases ---

def test_top_danger_zones_empty_dataframe():
    """Testing if an empty DataFrame returns an empty result without errors."""
    df = pd.DataFrame(columns=['LATITUDE', 'LONGITUDE', 'ACCLASS'])
    result = top_danger_zones(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_top_danger_zones_all_zero_coords():
    """Testing if a DataFrame with only zero coordinates returns empty result."""
    df = pd.DataFrame({
        'LATITUDE': [0.0, 0.0],
        'LONGITUDE': [0.0, 0.0],
        'ACCLASS': ['Fatal', 'Fatal'],
    })
    result = top_danger_zones(df)
    assert len(result) == 0


def test_top_danger_zones_missing_coordinate_columns():
    """Testing if the missing LATITUDE or LONGITUDE raises a KeyError."""
    df = pd.DataFrame({'some_col': [1, 2, 3]})
    with pytest.raises(KeyError):
        top_danger_zones(df)


def test_top_danger_zones_no_acclass_column():
    """Testing if the function works correctly even without ACCLASS column."""
    df = pd.DataFrame({
        'LATITUDE': [43.65, 43.65, 43.70],
        'LONGITUDE': [-79.38, -79.38, -79.40],
    })
    result = top_danger_zones(df)
    assert isinstance(result, pd.DataFrame)
    assert 'collision_count' in result.columns