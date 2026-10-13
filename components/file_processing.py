'''
Upload Validation
CSV/Excel Reading
DataFrame Creation
'''
'''
Upload Validation
CSV/Excel Reading
DataFrame Creation
'''

"""
File Processing Component
Handles CSV and Excel uploads, validation,
and Pandas DataFrame creation.
"""

from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile
import pandas as pd


class FileProcessingError(Exception):
    """Error raised when an uploaded file cannot be processed."""
    pass


# Validate uploaded file
def validate_file(uploaded_file):

    if uploaded_file is None:
        raise FileProcessingError("Please select a file.")

    file_extension = Path(uploaded_file.name).suffix.lower()

    if file_extension not in [".csv", ".xlsx"]:
        raise FileProcessingError(
            "Unsupported file type. Please upload a CSV or XLSX file."
        )

    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise FileProcessingError(
            "The uploaded file is empty."
        )

    return file_extension, file_bytes


# Read CSV file into DataFrame
def read_csv_file(file_bytes):

    try:
        df = pd.read_csv(BytesIO(file_bytes))

    except (UnicodeError, pd.errors.ParserError,
            pd.errors.EmptyDataError, ValueError) as error:
        raise FileProcessingError(
            "Unable to read the CSV file. "
            "Please check its contents and formatting."
        ) from error

    return df


# Read Excel file into DataFrame
def read_excel_file(file_bytes):

    try:
        df = pd.read_excel(
            BytesIO(file_bytes),
            engine="openpyxl"
        )

    except (ValueError, OSError, ImportError, EOFError,
            KeyError, TypeError, BadZipFile) as error:
        raise FileProcessingError(
            "Unable to read the Excel file. "
            "Please make sure it is a valid XLSX spreadsheet."
        ) from error

    return df


# Main file processing function
def process_uploaded_file(uploaded_file):

    # Validate file extension and contents
    file_extension, file_bytes = validate_file(uploaded_file)

    # Read file based on extension
    try:
        if file_extension == ".csv":
            df = read_csv_file(file_bytes)

        elif file_extension == ".xlsx":
            df = read_excel_file(file_bytes)

    except FileProcessingError:
        raise

    except Exception as error:
        raise FileProcessingError(
            "The uploaded file could not be processed."
        ) from error

    # Reject files without usable rows or columns
    if df.empty:
        raise FileProcessingError(
            "The dataset is empty or contains no data rows."
        )

    return df