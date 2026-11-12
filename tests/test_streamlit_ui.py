"""Streamlit page-interaction tests using an isolated UI double (no browser)."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from components import ai_analysis as ai

ROOT = Path(__file__).resolve().parents[1]


class Session(dict):
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name, value):
        self[name] = value


class UI:
    def __init__(self, state=None, buttons=None, request=''):
        self.session_state = Session(state or {})
        self.buttons = set(buttons or [])
        self.request = request
        self.messages = []
        self.reruns = 0

    def __getattr__(self, name):
        if name in {'markdown', 'subheader', 'write', 'caption', 'divider',
                    'dataframe', 'title', 'header'}:
            return lambda *a, **kw: None
        if name in {'warning', 'error', 'success', 'info'}:
            return lambda message, **kw: self.messages.append((name, str(message)))
        raise AttributeError(name)

    def button(self, label, key=None, **kwargs):
        return (key or label) in self.buttons

    def text_area(self, label, key=None, on_change=None, **kwargs):
        self.session_state[key] = self.request
        return self.request

    def columns(self, spec, **kwargs):
        return [self] * (spec if isinstance(spec, int) else len(spec))

    def spinner(self, *args, **kwargs):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def rerun(self):
        self.reruns += 1


def load_page(name):
    path = ROOT / 'pages' / (name + '.py')
    if not path.exists():
        pytest.skip(f'{path} missing: put this test in CFA project root/tests')
    spec = importlib.util.spec_from_file_location('cfa_ui_test_' + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def analysis_page(monkeypatch):
    page = load_page('analysis')
    monkeypatch.setattr(page, 'show_logo', lambda: None)
    monkeypatch.setattr(page, 'help_button', lambda *args: None)
    return page


def sample():
    return pd.DataFrame({'Department': ['IT', 'Sales'], 'Salary': [20, 10]})


def test_analysis_page_warns_without_uploaded_dataset(analysis_page, monkeypatch):
    ui = UI()
    monkeypatch.setattr(analysis_page, 'st', ui)
    analysis_page.show_analysis_page()
    assert any('upload and format' in msg for kind, msg in ui.messages)


def test_analysis_page_requires_request(analysis_page, monkeypatch):
    ui = UI({'formatted_dataset': sample()}, {'analyze_button'}, request='')
    monkeypatch.setattr(analysis_page, 'st', ui)
    monkeypatch.setattr(analysis_page, 'analyze_dataset',
                        lambda *_: pytest.fail('Blank request must not call API'))
    analysis_page.show_analysis_page()
    assert any('enter an analysis request' in msg.lower() for _, msg in ui.messages)
    assert ui.session_state['analysis_complete'] is False


def test_analysis_success_saves_result_and_plan(analysis_page, monkeypatch):
    df = sample()
    ui = UI({'formatted_dataset': df}, {'analyze_button'}, request='Sort Salary')
    monkeypatch.setattr(analysis_page, 'st', ui)
    p = ai.AnalysisPlan(operations=[ai.AnalysisOperation(operation='show_all')],
                        missing_columns=[], unsupported_operations=[])
    monkeypatch.setattr(analysis_page, 'analyze_dataset', lambda *_: (df.copy(), p))
    analysis_page.show_analysis_page()
    assert ui.session_state['analysis_complete'] is True
    assert ui.session_state['saved_analysis_request'] == 'Sort Salary'
    pd.testing.assert_frame_equal(ui.session_state['analyzed_dataset'], df)
    assert ui.session_state['analysis_plan']['operations'][0]['operation'] == 'show_all'


def test_analysis_api_outage_shows_error_and_clears_old_result(analysis_page, monkeypatch):
    ui = UI({'formatted_dataset': sample(), 'analysis_complete': True,
             'analyzed_dataset': sample(), 'analysis_plan': {'old': True}},
            {'analyze_button'}, request='Sort Salary')
    monkeypatch.setattr(analysis_page, 'st', ui)
    def fail(*_):
        raise ai.AnalysisError('The analysis request could not be interpreted.')
    monkeypatch.setattr(analysis_page, 'analyze_dataset', fail)
    analysis_page.show_analysis_page()
    assert ui.session_state['analysis_complete'] is False
    assert ui.session_state['analyzed_dataset'] is None
    assert ui.session_state['analysis_plan'] is None
    assert any(kind == 'error' for kind, _ in ui.messages)


def test_analysis_navigation_to_home_preserves_dataset(analysis_page, monkeypatch):
    df = sample()
    ui = UI({'formatted_dataset': df}, {'to_home'})
    monkeypatch.setattr(analysis_page, 'st', ui)
    analysis_page.show_analysis_page()
    assert ui.session_state.page == 'home'
    pd.testing.assert_frame_equal(ui.session_state['formatted_dataset'], df)
    assert ui.reruns == 1


def test_analysis_navigation_to_visualization_preserves_results(analysis_page, monkeypatch):
    df = sample()
    ui = UI({'formatted_dataset': df, 'analyzed_dataset': df,
             'analysis_complete': True, 'analysis_plan': {}}, {'to_visualization'})
    monkeypatch.setattr(analysis_page, 'st', ui)
    analysis_page.show_analysis_page()
    assert ui.session_state.page == 'visualization'
    assert ui.session_state['analysis_complete'] is True
    assert ui.reruns == 1


def test_reset_visualization_does_not_erase_analysis(analysis_page, monkeypatch):
    ui = UI({'visualization_chart_type': 'Pie Chart', 'generated_figure': 'old',
             'analyzed_dataset': sample(), 'analysis_complete': True})
    monkeypatch.setattr(analysis_page, 'st', ui)
    analysis_page.reset_visualization_state()
    assert 'visualization_chart_type' not in ui.session_state
    assert 'generated_figure' not in ui.session_state
    assert ui.session_state['analysis_complete'] is True


def test_home_review_reset_clears_only_review_state(monkeypatch):
    page = load_page('home')
    ui = UI({'data_review_complete': True, 'data_review_corrections': {'x': 1},
             'review_answer_0': 'Yes', 'review_value_0': '2',
             'formatted_dataset': sample()})
    monkeypatch.setattr(page, 'st', ui)
    page.reset_review_state()
    assert not any(key.startswith(('review_answer_', 'review_value_'))
                   for key in ui.session_state)
    assert 'data_review_complete' not in ui.session_state
    assert 'data_review_corrections' not in ui.session_state
    assert 'formatted_dataset' in ui.session_state
