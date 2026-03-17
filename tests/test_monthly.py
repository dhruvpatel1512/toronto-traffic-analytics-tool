# [US-08] Red: failing test for monthly_trends()
# monthly_trends does not exist yet in time_trends.py
# all tests below will FAIL at import

import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.time_trends import monthly_trends


def make_sample_data():
    data = {
        'OCC_DATE': [
            '2021-01-15', '2021-01-20', '2021-02-10',
            '2021-03-05', '2022-01-08', '2022-01-22',
            '2022-03-15', '2022-03-18', '2022-03-30',
        ]
    }
    df = pd.DataFrame(data)
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    return df


def test_monthly_trends_returns_dataframe():
    df = make_sample_data()
    result = monthly_trends(df)
    assert isinstance(result, pd.DataFrame)


def test_monthly_trends_has_required_columns():
    df = make_sample_data()
    result = monthly_trends(df)
    assert 'year' in result.columns
    assert 'month' in result.columns
    assert 'collision_count' in result.columns
    assert 'yoy_change_pct' in result.columns


def test_monthly_trends_sorted_chronologically():
    df = make_sample_data()
    result = monthly_trends(df)
    year_month_values = result['year'] * 100 + result['month']
    assert list(year_month_values) == sorted(year_month_values.tolist())


def test_monthly_trends_correct_counts():
    df = make_sample_data()
    result = monthly_trends(df)
    jan_2021 = result[(result['year'] == 2021) & (result['month'] == 1)]
    assert jan_2021['collision_count'].values[0] == 2
    feb_2021 = result[(result['year'] == 2021) & (result['month'] == 2)]
    assert feb_2021['collision_count'].values[0] == 1


def test_monthly_trends_yoy_is_none_for_first_year():
    df = make_sample_data()
    result = monthly_trends(df)
    first_year_rows = result[result['year'] == result['year'].min()]
    assert first_year_rows['yoy_change_pct'].isna().all()


def test_monthly_trends_empty_dataframe():
    df = pd.DataFrame(columns=['OCC_DATE'])
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_monthly_trends_missing_date_column():
    df = pd.DataFrame({'some_other_col': [1, 2, 3]})
    with pytest.raises(KeyError):
        monthly_trends(df)