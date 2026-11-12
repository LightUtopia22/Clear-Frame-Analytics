"""Tests for data-type pattern recognition and confidence bookkeeping."""
import pandas as pd
from components import data_detection as detection


def test_normalize_column_name():
    assert detection.normalize_column_name('Employee_ID') == 'employeeid'


def test_numeric_currency_percentage_patterns():
    assert detection.matches_integer('123')
    assert detection.matches_decimal('12.5')
    assert detection.matches_currency('$1,250.00')
    assert detection.matches_percentage('15%')
    assert not detection.matches_integer('12.5')


def test_email_and_missing_markers():
    assert detection.matches_email('person@example.com')
    assert not detection.matches_email('not-an-email')
    assert detection.is_missing_value(' N/A ')
    assert detection.is_missing_value(None)


def test_dataset_detection_preserves_columns_and_confidence_range():
    df = pd.DataFrame({'Email': ['a@example.com', 'b@example.com'],
                       'EmployeeID': ['001', '002'], 'Amount': ['$12', '$34']})
    results = detection.detect_dataset_types(df)
    assert [item['column'] for item in results] == df.columns.tolist()
    for item in results:
        assert item['detected_type'] in detection.DATA_TYPES
        assert 0 <= item['confidence'] <= 1
        assert item['auto_accepted'] == (item['confidence'] >= detection.AUTO_ACCEPT_THRESHOLD)
        assert item['requires_confirmation'] != item['auto_accepted']


def test_confirmation_helpers_partition_results():
    results = [
        {'column': 'A', 'auto_accepted': True, 'requires_confirmation': False},
        {'column': 'B', 'auto_accepted': False, 'requires_confirmation': True},
    ]
    assert [x['column'] for x in detection.get_auto_accepted_columns(results)] == ['A']
    assert [x['column'] for x in detection.get_columns_requiring_confirmation(results)] == ['B']
