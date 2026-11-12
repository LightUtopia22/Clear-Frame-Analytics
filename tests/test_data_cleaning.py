"""Tests for safe missing-value, numeric and date normalization."""
import pandas as pd
from components import data_cleaning as clean


def test_missing_markers_are_standardized_without_changing_input():
    df = pd.DataFrame({'A': [' N/A ', 'null', '-', 'hello']})
    result = clean.standardize_missing_values(df)
    assert result['A'].isna().tolist() == [True, True, True, False]
    assert df['A'].iloc[0] == ' N/A '


def test_integer_words_and_invalid_fraction():
    assert clean._number_from_words('forty-two') == 42
    assert clean._number_from_words('one hundred') == 100
    assert clean._number_from_words('nonsense') is None
    assert clean._clean_integer('1,200') == 1200
    assert pd.isna(clean._clean_integer('1.5'))


def test_decimal_and_percentage_conversion():
    assert clean._clean_decimal('1,234.50') == 1234.5
    assert clean._clean_percentage('25%') == 25.0


def test_date_normalization_with_and_without_year():
    assert clean._standardize_date('2026-11-12') == '2026-11-12'
    assert clean._standardize_date('11/12') == '11-12'
    assert pd.isna(clean._standardize_date('not a date'))


def test_clean_dataset_only_converts_confirmed_columns():
    df = pd.DataFrame({'Amount': ['1,200', '2,500'], 'Label': ['001', '002']})
    result = clean.clean_dataset(df, {'Amount': 'Integer', 'Label': 'Text'})
    assert result['Amount'].tolist() == [1200, 2500]
    assert result['Label'].tolist() == ['001', '002']
