"""Chart recommendation, column selection, customization and rendering."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from components import visualization as viz


def sample_df():
    return pd.DataFrame({'EmployeeID': [101, 102, 103],
                         'Department': ['IT', 'Sales', 'IT'],
                         'Salary': [50, 60, 70]})


def test_chart_types_and_colors_available():
    assert 'Bar Chart' in viz.get_chart_types()
    assert 'Scatter Plot' in viz.get_chart_types()
    assert 'Blue' in viz.get_color_names()


def test_identifier_is_not_numeric_measurement():
    assert viz.is_identifier_column('EmployeeID')
    assert viz.get_numeric_columns(sample_df()) == ['Salary']


def test_column_name_formatting():
    assert viz.format_column_name('Total_Sales') == 'Total Sales'


def test_explicit_chart_validation():
    df = sample_df()
    good = {'visualization': {'requested': True, 'chart_type': 'Bar Chart',
                              'x_column': 'Department', 'y_column': 'Salary'}}
    assert viz.get_explicit_visualization(df, good)['chart_type'] == 'Bar Chart'
    bad = {'visualization': {'requested': True, 'chart_type': 'Bar Chart',
                             'x_column': 'Missing', 'y_column': 'Salary'}}
    assert viz.get_explicit_visualization(df, bad) is None


def test_recommendation_is_supported_chart_type():
    assert viz.recommend_chart_type(sample_df()) in viz.CHART_TYPES


def test_default_colors_can_be_changed():
    elements = ['IT', 'Sales']
    colors = viz.create_default_color_map(elements, 'Bar Chart')
    assert set(colors) == set(elements)
    updated = viz.update_element_color(colors, 'IT', 'Red')
    assert updated['IT'] == viz.CHART_COLORS['Red']


def test_generate_bar_chart_returns_figure():
    df = sample_df()
    colors = viz.create_default_color_map(['IT', 'Sales'], 'Bar Chart')
    figure = viz.generate_chart(df, 'Bar Chart', colors, 'Salary by Department',
                                'Department', 'Salary')
    try:
        assert isinstance(figure, plt.Figure)
        assert len(figure.axes) >= 1
    finally:
        plt.close(figure)
