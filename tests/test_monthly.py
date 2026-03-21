import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.monthly_trends import monthly_trends


def make_sample_data():
    '''Creates a sample DataFrame with OCC_DATE for testing monthly trends.'''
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
    '''Tests that the function returns a DataFrame.'''
    df = make_sample_data()
    result = monthly_trends(df)
    assert isinstance(result, pd.DataFrame)


def test_monthly_trends_has_required_columns():
    '''Tests that the result has the expected columns.'''

    df = make_sample_data()
    result = monthly_trends(df)
    assert 'year' in result.columns
    assert 'month' in result.columns
    assert 'collision_count' in result.columns
    assert 'yoy_change_pct' in result.columns


def test_monthly_trends_sorted_chronologically():
    '''Tests that the result is sorted by year and month.'''

    df = make_sample_data()
    result = monthly_trends(df)
    year_month_values = result['year'] * 100 + result['month']
    assert list(year_month_values) == sorted(year_month_values.tolist())


def test_monthly_trends_correct_counts():
    '''Tests that the monthly collision counts are correct.'''

    df = make_sample_data()
    result = monthly_trends(df)
    jan_2021 = result[(result['year'] == 2021) & (result['month'] == 1)]
    assert jan_2021['collision_count'].values[0] == 2
    feb_2021 = result[(result['year'] == 2021) & (result['month'] == 2)]
    assert feb_2021['collision_count'].values[0] == 1


def test_monthly_trends_yoy_is_none_for_first_year():
    '''Tests that the year-over-year change is NaN for the first year of data.'''
    df = make_sample_data()
    result = monthly_trends(df)
    first_year_rows = result[result['year'] == result['year'].min()]
    assert first_year_rows['yoy_change_pct'].isna().all()


def test_monthly_trends_empty_dataframe():
    '''Tests that the function handles an empty DataFrame without errors.'''

    df = pd.DataFrame(columns=['OCC_DATE'])
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_monthly_trends_missing_date_column():
    '''Tests that the function raises an error if OCC_DATE column is missing.'''
    df = pd.DataFrame({'some_other_col': [1, 2, 3]})
    with pytest.raises(KeyError):
        monthly_trends(df)


#edge cases

def test_monthly_trends_single_row():
    data = {'OCC_DATE': ['2021-06-01']}
    df = pd.DataFrame(data)
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    assert len(result) == 1
    assert pd.isna(result['yoy_change_pct'].values[0])

def test_monthly_trends_yoy_positive_growth():
    data = {
        'OCC_DATE': [
            '2021-01-01', '2021-01-15', '2022-01-01', '2022-01-15', '2022-01-20'
        ]
    }
    df = pd.DataFrame(data)
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    jan_2022 = result[(result['year'] == 2022) & (result['month'] == 1)]
    assert jan_2022['yoy_change_pct'].values[0] == 50.0 

def test_monthly_trends_yoy_negative_growth():
    data = {
        'OCC_DATE': [
            '2021-01-01', '2021-01-15', '2021-01-20', '2022-01-01'
        ]
    }
    df = pd.DataFrame(data)
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    jan_2022 = result[(result['year'] == 2022) & (result['month'] == 1)]
    assert jan_2022['yoy_change_pct'].values[0] == -66.67

def test_all_monthly_trends_yoy_zero_previous():
    df = pd.DataFrame({'OCC_DATE': [None, None, None]})
    df['OCC_DATE'] = pd.to_datetime(df['OCC_DATE'])
    result = monthly_trends(df)
    assert len(result) == 0