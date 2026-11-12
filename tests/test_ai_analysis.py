"""Functional analysis tests. Prompt-injection checks live in the separate security suite."""
import pandas as pd
import pytest
from components import ai_analysis as ai


def make_plan(*operations, visualization=None):
    return ai.AnalysisPlan(operations=list(operations), missing_columns=[],
                           unsupported_operations=[], visualization=visualization)


def op(kind, **kwargs):
    return ai.AnalysisOperation(operation=kind, **kwargs)


def test_filter_then_select_columns():
    df = pd.DataFrame({'Name': ['Amy', 'Ben', 'Cara'],
                       'Department': ['Sales', 'IT', 'Sales'], 'Salary': [50, 60, 70]})
    plan = make_plan(op('filter', column='Department', filter_operator='equal', value='sales'),
                     op('select_columns', columns=['Name', 'Salary']))
    result = ai.execute_analysis_plan(df, plan)
    assert result.to_dict('records') == [{'Name': 'Amy', 'Salary': 50},
                                         {'Name': 'Cara', 'Salary': 70}]
    assert len(df) == 3  # input is unchanged


def test_sort_then_limit_rows():
    df = pd.DataFrame({'Salary': [10, 30, 20]})
    result = ai.execute_analysis_plan(df, make_plan(
        op('sort', column='Salary', ascending=False), op('limit_rows', row_count=2)))
    assert result['Salary'].tolist() == [30, 20]


def test_group_aggregate_sum():
    df = pd.DataFrame({'Department': ['IT', 'IT', 'Sales'], 'Salary': [10, 20, 5]})
    result = ai.execute_analysis_plan(df, make_plan(op(
        'group_aggregate', group_columns=['Department'], target_column='Salary', aggregation='sum')))
    assert dict(zip(result['Department'], result['Sum of Salary'])) == {'IT': 30, 'Sales': 5}


def test_calculated_column_and_division_by_zero():
    df = pd.DataFrame({'Price': [10, 20]})
    result = ai.execute_analysis_plan(df, make_plan(op(
        'calculated_column', new_column='Double', left_column='Price',
        calculation_operator='multiply', number=2)))
    assert result['Double'].tolist() == [20, 40]
    with pytest.raises(ai.AnalysisError, match='Division by zero'):
        ai.execute_analysis_plan(df, make_plan(op(
            'calculated_column', new_column='Bad', left_column='Price',
            calculation_operator='divide', number=0)))


def test_missing_column_error():
    with pytest.raises(ai.ColumnNotFoundError, match='Missing'):
        ai.execute_analysis_plan(pd.DataFrame({'A': [1]}),
                                 make_plan(op('select_columns', columns=['Missing'])))


def test_show_all_request_skips_api(monkeypatch):
    monkeypatch.setattr(ai, 'interpret_analysis_request', lambda *_: pytest.fail('API should not run'))
    df = pd.DataFrame({'A': [1, 2]})
    result, plan = ai.analyze_dataset('show all data', df)
    pd.testing.assert_frame_equal(result, df)
    assert plan.operations[0].operation == ai.OperationType.show_all


def test_visualization_rejects_missing_axis():
    plan = make_plan(op('show_all'), visualization=ai.VisualizationRequest(
        requested=True, chart_type='Bar Chart', x_column='Absent', y_column='Salary'))
    with pytest.raises(ai.AnalysisError, match='Absent'):
        ai.validate_visualization_request(plan, pd.DataFrame({'Salary': [1]}))
