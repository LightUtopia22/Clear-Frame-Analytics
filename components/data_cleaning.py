"""
Data Cleaning Component

Handles missing-value standardization,
numeric standardization, and date standardization.
"""

import re
from datetime import datetime

import pandas as pd


# Text values that should be treated as missing data
MISSING_VALUE_MARKERS = {
    "",
    "n/a",
    "na",
    "n.a.",
    "null",
    "none",
    "nil",
    "missing",
    "-"
}


# Date formats containing a year
DATE_FORMATS_WITH_YEAR = [
    "%m/%d/%Y",
    "%m/%d/%y",
    "%m-%d-%Y",
    "%m-%d-%y",
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%B %d, %Y",
    "%b %d, %Y",
    "%B %d %Y",
    "%b %d %Y"
]


# Date formats without a year
DATE_FORMATS_WITHOUT_YEAR = [
    "%m/%d",
    "%m-%d",
    "%B %d",
    "%b %d"
]


def standardize_missing_values(df):
    """
    Convert common missing-value markers into
    actual Pandas missing values.
    """

    result = df.copy()

    for column in result.columns:

        result[column] = result[column].apply(
            _standardize_missing_value
        )

    return result


def _standardize_missing_value(value):
    """
    Convert one recognized missing-value marker
    into pd.NA.
    """

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        cleaned_value = value.strip()

        if cleaned_value.lower() in MISSING_VALUE_MARKERS:
            return pd.NA

        return cleaned_value

    return value


def standardize_numeric_columns(
    df,
    confirmed_data_types
):
    """
    Standardize columns confirmed as Integer,
    Decimal, Currency, or Percentage.
    """

    result = df.copy()

    for column, data_type in confirmed_data_types.items():

        if column not in result.columns:
            continue

        if data_type == "Integer":

            result[column] = result[column].apply(
                _clean_integer
            )

            result[column] = pd.array(
                result[column],
                dtype="Int64"
            )

        elif data_type == "Decimal":

            result[column] = result[column].apply(
                _clean_decimal
            )

            result[column] = pd.to_numeric(
                result[column],
                errors="coerce"
            )

        elif data_type == "Currency":

            result[column] = result[column].apply(
                _clean_currency
            )

            result[column] = pd.to_numeric(
                result[column],
                errors="coerce"
            )

        elif data_type == "Percentage":

            result[column] = result[column].apply(
                _clean_percentage
            )

            result[column] = pd.to_numeric(
                result[column],
                errors="coerce"
            )

    return result


def _clean_integer(value):
    """Clean one integer value."""

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        value = (
            value.strip()
            .replace(",", "")
        )

    try:
        numeric_value = float(value)

        if not numeric_value.is_integer():
            return pd.NA

        return int(numeric_value)

    except (ValueError, TypeError):
        return pd.NA


def _clean_decimal(value):
    """Clean one decimal value."""

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        value = (
            value.strip()
            .replace(",", "")
        )

    try:
        return float(value)

    except (ValueError, TypeError):
        return pd.NA


def _clean_currency(value):
    """
    Remove U.S. currency formatting and return
    the underlying numeric value.
    """

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        value = value.strip()

        # Handle values such as ($1,250.50)
        negative = (
            value.startswith("(")
            and value.endswith(")")
        )

        value = (
            value
            .replace("$", "")
            .replace(",", "")
            .replace("(", "")
            .replace(")", "")
            .strip()
        )

        try:
            numeric_value = float(value)

            if negative:
                numeric_value *= -1

            return numeric_value

        except (ValueError, TypeError):
            return pd.NA

    try:
        return float(value)

    except (ValueError, TypeError):
        return pd.NA


def _clean_percentage(value):
    """
    Remove percentage formatting while keeping
    the human-readable percentage value.

    Example:
    87% becomes 87.0 rather than 0.87.
    """

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        value = (
            value.strip()
            .replace("%", "")
            .replace(",", "")
        )

    try:
        return float(value)

    except (ValueError, TypeError):
        return pd.NA


def standardize_date_columns(
    df,
    confirmed_data_types
):
    """
    Standardize confirmed Date/Time columns.

    Dates with a year:
    YYYY-MM-DD

    Dates without a year:
    MM-DD

    Ambiguous numeric input dates are interpreted
    using U.S. month/day ordering.
    """

    result = df.copy()

    for column, data_type in confirmed_data_types.items():

        if column not in result.columns:
            continue

        if data_type != "Date/Time":
            continue

        result[column] = result[column].apply(
            _standardize_date
        )

    return result


def _standardize_date(value):
    """
    Standardize one date value.

    Dates containing a year are returned as
    YYYY-MM-DD.

    Dates without a year are returned as MM-DD.
    """

    if pd.isna(value):
        return pd.NA

    # Handle Pandas Timestamp and Python datetime values
    if isinstance(value, (pd.Timestamp, datetime)):

        return value.strftime(
            "%Y-%m-%d"
        )

    value = str(value).strip()

    if not value:
        return pd.NA

    # Try formats that contain a year
    for date_format in DATE_FORMATS_WITH_YEAR:

        try:
            parsed_date = datetime.strptime(
                value,
                date_format
            )

            return parsed_date.strftime(
                "%Y-%m-%d"
            )

        except ValueError:
            continue

    # Try formats that do not contain a year
    for date_format in DATE_FORMATS_WITHOUT_YEAR:

        try:
            parsed_date = datetime.strptime(
                value,
                date_format
            )

            return parsed_date.strftime(
                "%m-%d"
            )

        except ValueError:
            continue

    # Try a final U.S.-style Pandas parse
    try:
        parsed_date = pd.to_datetime(
            value,
            errors="raise",
            dayfirst=False
        )

        if _contains_year(value):

            return parsed_date.strftime(
                "%Y-%m-%d"
            )

        return parsed_date.strftime(
            "%m-%d"
        )

    except (ValueError, TypeError):
        return pd.NA


def _contains_year(value):
    """
    Determine whether the original date text
    contains a year.
    """

    value = str(value)

    # Four-digit year
    if re.search(
        r"\b\d{4}\b",
        value
    ):
        return True

    # Numeric date containing three sections,
    # such as 07/29/26
    if re.fullmatch(
        r"\s*\d{1,4}[/-]\d{1,2}[/-]\d{1,4}\s*",
        value
    ):
        return True

    return False


def clean_dataset(
    df,
    confirmed_data_types
):
    """
    Run the automatic Clear Frame Analytics
    cleaning process.
    """

    result = df.copy()

    # Standardize missing values first
    result = standardize_missing_values(
        result
    )

    # Standardize numeric values
    result = standardize_numeric_columns(
        result,
        confirmed_data_types
    )

    # Standardize dates
    result = standardize_date_columns(
        result,
        confirmed_data_types
    )

    return result