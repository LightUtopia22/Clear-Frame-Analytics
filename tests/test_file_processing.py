"""
Tests for CSV and Excel File Processing
"""

from io import BytesIO
import pandas as pd
import pytest

from components.file_processing import (
    process_uploaded_file,
    FileProcessingError
)


# Create a sample uploaded file
def make_upload(filename, contents):

    file = BytesIO(contents)
    file.name = filename

    return file


# T-06: Test valid CSV upload
def test_valid_csv():

    csv_data = b"Name,Sales\nLego,100\nBooks,200"

    file = make_upload("sales.csv", csv_data)

    df = process_uploaded_file(file)

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2, 2)
    assert df["Sales"].tolist() == [100, 200]


# T-12: Test valid Excel upload
def test_valid_excel():

    original_df = pd.DataFrame({
        "Name": ["Lego", "Books"],
        "Sales": [100, 200]
    })

    buffer = BytesIO()
    original_df.to_excel(buffer, index=False, engine="openpyxl")

    file = make_upload("sales.xlsx", buffer.getvalue())

    df = process_uploaded_file(file)

    pd.testing.assert_frame_equal(df, original_df)


# Test unsupported extension
def test_unsupported_file():

    file = make_upload("sales.txt", b"Invalid file")

    with pytest.raises(FileProcessingError):
        process_uploaded_file(file)


# Test empty CSV file
def test_empty_csv():

    file = make_upload("empty.csv", b"")

    with pytest.raises(FileProcessingError):
        process_uploaded_file(file)


# Test invalid Excel file
def test_invalid_excel():

    file = make_upload("invalid.xlsx", b"Not a real Excel file")

    with pytest.raises(FileProcessingError):
        process_uploaded_file(file)


# Test malformed CSV encoding
def test_invalid_csv_encoding():

    file = make_upload("invalid.csv", b"\xff\xfe\xff")

    with pytest.raises(FileProcessingError):
        process_uploaded_file(file)