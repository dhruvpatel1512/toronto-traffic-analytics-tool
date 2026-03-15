# tests for severity analysis
import pytest
import pandas as pd
from src.severity_analysis import collision_severity, fatal_collisions

#Sample test data representing real dataset column structure
@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'FATALITIES':        [1, 0, 0, 0, 0],        # 1 fatal collision
        'INJURY_COLLISIONS': ['NO', 'YES', 'NO', 'NO', None],  # 1 injury collision
        'FTR_COLLISIONS':    ['NO', 'NO', 'YES', 'NO', None],  # 1 fail to remain
        'PD_COLLISIONS':     ['NO', 'NO', 'NO', 'YES', None]   # 1 property damage
    })

#Test 1: output has correct columns
def test_collision_severity_columns(sample_df):
    result = collision_severity(sample_df)
    assert 'severity' in result.columns
    assert 'count' in result.columns
    assert 'percentage' in result.columns

#Test 2: fatal count is correctly identified 
def test_fatal_count(sample_df):
    result = collision_severity(sample_df)
    fatal_row = result[result['severity'] == 'Fatal']
    assert fatal_row['count'].values[0] == 1

#Test 3: missing/null values are excluded from results
def test_handles_missing_severity(sample_df):
    result = collision_severity(sample_df)
    assert result['count'].sum() == 4

#Edge Case 1: empty DataFrame returns empty result
def test_empty_dataframe():
    empty_df = pd.DataFrame({
        'FATALITIES': [],
        'INJURY_COLLISIONS': [],
        'FTR_COLLISIONS': [],
        'PD_COLLISIONS': []
    })
    result = collision_severity(empty_df)
    assert len(result) == 0

#Edge Case 2: percentages should sum to 100
def test_percentage_sums_to_100(sample_df):
    result = collision_severity(sample_df)
    assert abs(result['percentage'].sum() - 100.0) < 0.01