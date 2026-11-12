"""Tests for PNG/PDF chart export and error handling."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pytest
from components.export import export_chart, ExportError


@pytest.fixture
def figure():
    fig, ax = plt.subplots()
    ax.plot([1, 2], [3, 4])
    yield fig
    plt.close(fig)


@pytest.mark.parametrize('fmt,signature', [('png', b'\x89PNG'), ('pdf', b'%PDF')])
def test_export_has_correct_file_signature(figure, fmt, signature):
    data = export_chart(figure, fmt)
    assert isinstance(data, bytes)
    assert data.startswith(signature)
    assert len(data) > 100


def test_uppercase_format_is_accepted(figure):
    assert export_chart(figure, 'PNG').startswith(b'\x89PNG')


def test_rejects_missing_chart():
    with pytest.raises(ExportError, match='no chart'):
        export_chart(None, 'png')


def test_rejects_unsupported_format(figure):
    with pytest.raises(ExportError, match='Unsupported'):
        export_chart(figure, 'svg')
