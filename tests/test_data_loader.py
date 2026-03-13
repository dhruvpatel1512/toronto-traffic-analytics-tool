import pytest
import pandas as pd
from src.data_loader import load_data
# Test 1: Invalid file path
def test_load_data_invalid_path_returns_none():
    result = load_data("non_existent_file.csv")
    assert result is None

# Test 2: Valid file returns a DataFrame 
def test_load_data_returns_dataframe(tmp_path):
    fake_csv = tmp_path / "test.csv"
    fake_csv.write_text("LATITUDE,LONGITUDE,NEIGHBOURHOOD\n43.6,-79.3,Downtown\n")
    result = load_data(str(fake_csv))
    assert isinstance(result, pd.DataFrame)
 
 
# Test 3: Missing values are detected
def test_load_data_handles_missing_values(tmp_path):
    fake_csv = tmp_path / "test.csv"
    fake_csv.write_text("LATITUDE,LONGITUDE,NEIGHBOURHOOD\n43.6,-79.3,\n")
    result = load_data(str(fake_csv))
    assert result is not None
 
 
# Test 4: Zero coordinates are removed
def test_load_data_removes_zero_coordinates(tmp_path):
    fake_csv = tmp_path / "test.csv"
    fake_csv.write_text(
        "LATITUDE,LONGITUDE,NEIGHBOURHOOD\n"
        "43.6,-79.3,Downtown\n"    
        "0,0,Unknown\n"           
    )
    result = load_data(str(fake_csv))
    assert len(result) == 1       # only the valid row remains
 
 
# Edge case: empty CSV 
def test_load_data_empty_file_returns_empty_dataframe(tmp_path):
    fake_csv = tmp_path / "empty.csv"
    fake_csv.write_text("LATITUDE,LONGITUDE,NEIGHBOURHOOD\n")
    result = load_data(str(fake_csv))
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0
 
 
# Edge case: all rows have zero coordinates
def test_load_data_all_zero_coords_returns_empty(tmp_path):
    fake_csv = tmp_path / "zeros.csv"
    fake_csv.write_text("LATITUDE,LONGITUDE\n0,0\n0,0\n")
    result = load_data(str(fake_csv))
    assert len(result) == 0