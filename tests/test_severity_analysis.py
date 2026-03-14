# test for collision severity analysis
import pytest
import pandas as pd
from src.severity_analysis import collision_severity

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'ACCLASS': ['Fatal', 'Non-Fatal Injury', 'Fatal', 'Property Damage Only', None]
    })

def test_collision_severity_columns(sample_df):
    result = collision_severity(sample_df)
    assert 'severity' in result.columns
    assert 'count' in result.columns
    assert 'percentage' in result.columns

def test_fatal_count(sample_df):
    result = collision_severity(sample_df)
    fatal_row = result[result['severity'] == 'Fatal']
    assert fatal_row['count'].values[0] == 2

def test_handles_missing_severity(sample_df):
    result = collision_severity(sample_df)
    assert result['count'].sum() == 4

# Tests for edge cases
def test_empty_dataframe():
    empty_df = pd.DataFrame({'ACCLASS': []})
    result = collision_severity(empty_df)
    assert len(result) == 0

def test_percentage_sums_to_100(sample_df):
    result = collision_severity(sample_df)
    assert abs(result['percentage'].sum() - 100.0) < 0.01    