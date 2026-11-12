"""CSV/XLSX upload validation, parsing, and error-path tests."""
from io import BytesIO
import pandas as pd
import pytest
from components.file_processing import process_uploaded_file, FileProcessingError


class UploadedFile:
    def __init__(self, name, content):
        self.name = name
        self.content = content
    def getvalue(self):
        return self.content


def test_valid_csv():
    df = process_uploaded_file(UploadedFile('people.csv', b'Name,Age\nAmy,22\nBen,30\n'))
    assert df['Name'].tolist() == ['Amy', 'Ben']
    assert df['Age'].tolist() == [22, 30]


def test_valid_excel():
    buffer = BytesIO()
    pd.DataFrame({'A': [1, 2]}).to_excel(buffer, index=False)
    df = process_uploaded_file(UploadedFile('data.xlsx', buffer.getvalue()))
    assert df['A'].tolist() == [1, 2]


@pytest.mark.parametrize('uploaded,pattern', [
    (None, 'select a file'),
    (UploadedFile('bad.txt', b'hello'), 'Unsupported file type'),
    (UploadedFile('empty.csv', b''), 'empty'),
    (UploadedFile('headers.csv', b'A,B\n'), 'empty'),
    (UploadedFile('broken.xlsx', b'not a zip'), 'Unable to read'),
])
def test_invalid_uploads_raise_clear_errors(uploaded, pattern):
    with pytest.raises(FileProcessingError, match=pattern):
        process_uploaded_file(uploaded)
