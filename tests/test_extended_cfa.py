"""Cross-component workflows and review/confirmation state tests."""
import pandas as pd
import streamlit as st
from components import data_detection, data_cleaning, data_review, data_type_confirmation
from components import ai_analysis


def test_upload_to_detection_to_cleaning():
    from components.file_processing import process_uploaded_file
    class Upload:
        name = 'sample.csv'
        def getvalue(self):
            return b'Name,Amount\nAmy,"1,200"\nBen,"2,500"\n'
    original = process_uploaded_file(Upload())
    detected = data_detection.detect_dataset_types(original)
    assert len(detected) == 2
    cleaned = data_cleaning.clean_dataset(original, {'Name': 'Text', 'Amount': 'Integer'})
    assert cleaned['Amount'].tolist() == [1200, 2500]


def test_review_detects_missing_and_invalid_values():
    original = pd.DataFrame({'Age': ['22', 'invalid', None]})
    issues = data_review.find_review_issues(original, {'Age': 'Integer'})
    assert [(item['row'], item['kind']) for item in issues] == [
        (1, 'Unrecognized value'), (2, 'Missing value')]


def test_replacement_validation():
    assert data_review._valid_replacement('42', 'Integer')
    assert not data_review._valid_replacement('unknown', 'Integer')


def test_confirmation_state_tracks_manual_columns(monkeypatch):
    monkeypatch.setattr(st, 'session_state', {})
    detected = [
        {'column': 'Age', 'detected_type': 'Integer', 'auto_accepted': True},
        {'column': 'Code', 'detected_type': 'Identifier', 'auto_accepted': False},
    ]
    data_type_confirmation.initialize_type_confirmation(detected)
    assert st.session_state['confirmed_data_types']['Age'] == 'Integer'
    assert [r['column'] for r in data_type_confirmation.get_unresolved_columns(detected)] == ['Code']
    assert not data_type_confirmation.all_data_types_confirmed(detected)
    st.session_state['confirmed_data_types']['Code'] = 'Identifier'
    assert data_type_confirmation.all_data_types_confirmed(detected)


def test_cleaned_data_can_be_analyzed_without_api():
    df = data_cleaning.clean_dataset(pd.DataFrame({'Salary': ['10', '20']}),
                                     {'Salary': 'Integer'})
    plan = ai_analysis.AnalysisPlan(
        operations=[ai_analysis.AnalysisOperation(operation='aggregate',
                   target_column='Salary', aggregation='sum')],
        missing_columns=[], unsupported_operations=[])
    result = ai_analysis.execute_analysis_plan(df, plan)
    assert result['Sum of Salary'].iloc[0] == 30
