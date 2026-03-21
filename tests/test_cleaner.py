import pytest
import pandas as pd
from src.data_cleaner import (
    fix_column_name, remove_zero_coordinates, remove_missing_coordinates,
    strip_string_whitespace, replace_placeholders_strings,
    fix_hour_colomn, remove_duplicates, clean_data
)


def make_df():
    return pd.DataFrame({
        "LATITUDE":  [43.6, 43.7, 0.0, None],
        "LONGITUDE": [-79.3, -79.4, 0.0, None],
        "NEIGHBOURHOOD": ["  Downtown  ", "N/A", "Unknown", "Annex"],
        "HOUR": [8, 25, 14, None],
    })


def test_fix_column_name_uppercases():
    df = pd.DataFrame({"  latitude  ": [1], "long name col": [2]})
    result = fix_column_name(df)
    assert "LATITUDE" in result.columns
    assert "LONG_NAME_COL" in result.columns


def test_fix_column_name_replaces_spaces():
    df = pd.DataFrame({"col one": [1], "col two": [2]})
    result = fix_column_name(df)
    assert "COL_ONE" in result.columns


def test_remove_zero_coordinates_removes_zeros():
    df = pd.DataFrame({
        "LATITUDE":  [43.6, 0.0, 43.7],
        "LONGITUDE": [-79.3, 0.0, -79.4],
    })
    result = remove_zero_coordinates(df)
    assert len(result) == 2
    assert (result["LATITUDE"] != 0).all()


def test_remove_zero_coordinates_no_columns():
    df = pd.DataFrame({"OTHER": [1, 2, 3]})
    result = remove_zero_coordinates(df)
    assert len(result) == 3


def test_remove_missing_coordinates_removes_nulls():
    df = pd.DataFrame({
        "LATITUDE":  [43.6, None, 43.7],
        "LONGITUDE": [-79.3, None, -79.4],
    })
    result = remove_missing_coordinates(df)
    assert len(result) == 2
    assert result["LATITUDE"].notna().all()


def test_remove_missing_coordinates_no_columns():
    df = pd.DataFrame({"OTHER": [1, 2, 3]})
    result = remove_missing_coordinates(df)
    assert len(result) == 3


def test_strip_string_whitespace():
    df = pd.DataFrame({"NAME": ["  Downtown  ", "  Annex"]})
    result = strip_string_whitespace(df)
    assert result["NAME"].tolist() == ["Downtown", "Annex"]


def test_replace_placeholders_strings_replaces_na():
    df = pd.DataFrame({"NEIGHBOURHOOD": ["N/A", "Unknown", "Downtown"]})
    result = replace_placeholders_strings(df)
    assert pd.isna(result["NEIGHBOURHOOD"].iloc[0])
    assert pd.isna(result["NEIGHBOURHOOD"].iloc[1])
    assert result["NEIGHBOURHOOD"].iloc[2] == "Downtown"


def test_replace_placeholders_strings_empty_string():
    df = pd.DataFrame({"NEIGHBOURHOOD": ["", "Annex"]})
    result = replace_placeholders_strings(df)
    assert pd.isna(result["NEIGHBOURHOOD"].iloc[0])


def test_fix_hour_colomn_drops_invalid():
    df = pd.DataFrame({"HOUR": [0, 8, 25, -1, 23]})
    result = fix_hour_colomn(df)
    assert 25 not in result["HOUR"].values
    assert -1 not in result["HOUR"].values


def test_fix_hour_colomn_converts_strings():
    df = pd.DataFrame({"HOUR": ["8", "14", "abc"]})
    result = fix_hour_colomn(df)
    assert 8 in result["HOUR"].values
    assert "abc" not in result["HOUR"].values


def test_fix_hour_colomn_no_column():
    df = pd.DataFrame({"OTHER": [1, 2, 3]})
    result = fix_hour_colomn(df)
    assert len(result) == 3


def test_remove_duplicates():
    df = pd.DataFrame({
        "LATITUDE":  [43.6, 43.6, 43.7],
        "LONGITUDE": [-79.3, -79.3, -79.4],
    })
    result = remove_duplicates(df)
    assert len(result) == 2


def test_clean_data_returns_dataframe():
    df = pd.DataFrame({
        "LATITUDE":  [43.6, 43.7, 0.0],
        "LONGITUDE": [-79.3, -79.4, 0.0],
        "NEIGHBOURHOOD": ["  Downtown  ", "N/A", "Annex"],
        "HOUR": [8, 14, 25],
    })
    result = clean_data(df)
    assert isinstance(result, pd.DataFrame)


def test_clean_data_removes_zero_coords():
    df = pd.DataFrame({
        "LATITUDE":  [43.6, 0.0],
        "LONGITUDE": [-79.3, 0.0],
    })
    result = clean_data(df)
    assert (result["LATITUDE"] != 0).all()