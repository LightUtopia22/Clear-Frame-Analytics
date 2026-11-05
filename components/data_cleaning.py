"""Data cleaning: missing markers, numeric values, dates, and safe word-number conversions."""

import math
import re
from datetime import datetime

import pandas as pd

MISSING_VALUE_MARKERS = {
    "", "n/a", "na", "n.a.", "null", "none", "nil", "missing", "-"
}

DATE_FORMATS_WITH_YEAR = [
    "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%m-%d-%y",
    "%Y-%m-%d", "%Y/%m/%d", "%B %d, %Y", "%b %d, %Y",
    "%B %d %Y", "%b %d %Y"
]

DATE_FORMATS_WITHOUT_YEAR = [
    "%m/%d", "%m-%d", "%B %d", "%b %d"
]

ONES = {
    "zero": 0, "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19
}

TENS = {
    "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90
}


def _is_missing(value):
    if value is None:
        return True

    try:
        missing = pd.isna(value)

        if isinstance(missing, (bool, type(pd.NA))):
            return missing is True or missing is pd.NA

        return bool(missing)

    except (TypeError, ValueError):
        return False


def _standardize_missing_value(value):
    if _is_missing(value):
        return pd.NA

    if isinstance(value, str):
        value = value.strip()

        if value.lower() in MISSING_VALUE_MARKERS:
            return pd.NA

    return value


def standardize_missing_values(df):
    result = df.copy()

    for column in result.columns:
        result[column] = result[column].map(
            _standardize_missing_value
        )

    return result


def _number_from_words(value):
    """
    Parse unambiguous English integer words.

    Examples:
        forty -> 40
        forty-two -> 42
        one hundred -> 100
    """
    if not isinstance(value, str):
        return None

    text = value.strip().lower().replace("-", " ")

    if not text:
        return None

    words = text.split()
    negative = False

    if words and words[0] in ("minus", "negative"):
        negative = True
        words = words[1:]

    if not words:
        return None

    total = 0
    current = 0
    seen_number = False
    previous = None

    for i, word in enumerate(words):
        if word == "and":
            if (
                i == 0
                or i == len(words) - 1
                or previous != "hundred"
            ):
                return None

        elif word in ONES:
            if (
                previous in ONES
                or (
                    previous in TENS
                    and ONES[word] >= 10
                )
            ):
                return None

            current += ONES[word]
            seen_number = True

        elif word in TENS:
            if previous in ONES or previous in TENS:
                return None

            current += TENS[word]
            seen_number = True

        elif word == "hundred":
            if (
                previous not in ONES
                or not 1 <= ONES[previous] <= 9
            ):
                return None

            current *= 100

        elif word == "thousand":
            if (
                not seen_number
                or current == 0
                or total != 0
            ):
                return None

            total += current * 1000
            current = 0
            seen_number = False

        else:
            return None

        previous = word

    if (
        previous in ("and", "thousand")
        or not (seen_number or total)
    ):
        return None

    result = total + current

    return -result if negative else result


def _clean_integer(value):
    if _is_missing(value) or isinstance(value, bool):
        return pd.NA

    if isinstance(value, str):
        text = value.strip()

        word_number = _number_from_words(text)

        if word_number is not None:
            return word_number

        value = text.replace(",", "")

    try:
        number = float(value)

        if math.isfinite(number) and number.is_integer():
            return int(number)

        return pd.NA

    except (ValueError, TypeError, OverflowError):
        return pd.NA


def _clean_decimal(value):
    if _is_missing(value) or isinstance(value, bool):
        return pd.NA

    if isinstance(value, str):
        words = _number_from_words(value)

        if words is not None:
            return float(words)

        value = value.strip().replace(",", "")

    try:
        number = float(value)

        return number if math.isfinite(number) else pd.NA

    except (ValueError, TypeError, OverflowError):
        return pd.NA


def _clean_currency(value):
    if _is_missing(value) or isinstance(value, bool):
        return pd.NA

    if isinstance(value, str):
        value = value.strip()

        negative = (
            value.startswith("(")
            and value.endswith(")")
        )

        if negative:
            value = value[1:-1]

        value = (
            value.replace("$", "")
            .replace(",", "")
            .strip()
        )

        words = _number_from_words(value)

        if words is not None:
            return float(
                -words if negative else words
            )

        try:
            number = float(value)

            if not math.isfinite(number):
                return pd.NA

            return -number if negative else number

        except (ValueError, TypeError, OverflowError):
            return pd.NA

    return _clean_decimal(value)


def _clean_percentage(value):
    if _is_missing(value) or isinstance(value, bool):
        return pd.NA

    if isinstance(value, str):
        value = (
            value.strip()
            .replace("%", "")
            .replace(",", "")
        )

    return _clean_decimal(value)


def standardize_numeric_columns(
    df,
    confirmed_data_types
):
    result = df.copy()

    for column, data_type in confirmed_data_types.items():
        if column not in result.columns:
            continue

        if data_type == "Integer":
            result[column] = pd.array(
                result[column].map(_clean_integer),
                dtype="Int64"
            )

        elif data_type in (
            "Decimal",
            "Currency",
            "Percentage"
        ):
            cleaner = {
                "Decimal": _clean_decimal,
                "Currency": _clean_currency,
                "Percentage": _clean_percentage
            }[data_type]

            result[column] = pd.to_numeric(
                result[column].map(cleaner),
                errors="coerce"
            )

    return result


def _contains_year(value):
    value = str(value)

    if re.search(r"\b\d{4}\b", value):
        return True

    return bool(
        re.fullmatch(
            r"\s*\d{1,4}[/-]\d{1,2}[/-]\d{1,4}\s*",
            value
        )
    )


def _standardize_date(value):
    if _is_missing(value):
        return pd.NA

    if isinstance(value, (pd.Timestamp, datetime)):
        return value.strftime("%Y-%m-%d")

    value = str(value).strip()

    if not value:
        return pd.NA

    for date_format in DATE_FORMATS_WITH_YEAR:
        try:
            return datetime.strptime(
                value,
                date_format
            ).strftime("%Y-%m-%d")

        except ValueError:
            pass

    for date_format in DATE_FORMATS_WITHOUT_YEAR:
        try:
            return datetime.strptime(
                value,
                date_format
            ).strftime("%m-%d")

        except ValueError:
            pass

    try:
        parsed = pd.to_datetime(
            value,
            errors="raise",
            dayfirst=False
        )

        return parsed.strftime(
            "%Y-%m-%d"
            if _contains_year(value)
            else "%m-%d"
        )

    except (ValueError, TypeError, OverflowError):
        return pd.NA


def standardize_date_columns(
    df,
    confirmed_data_types
):
    result = df.copy()

    for column, data_type in confirmed_data_types.items():
        if (
            column in result.columns
            and data_type == "Date/Time"
        ):
            result[column] = result[column].map(
                _standardize_date
            )

    return result


def clean_dataset(
    df,
    confirmed_data_types
):
    """
    Clean a copy of the dataset.

    Callers should review unresolved cells before
    finalizing the formatted dataset.
    """
    result = standardize_missing_values(df)

    result = standardize_numeric_columns(
        result,
        confirmed_data_types
    )

    result = standardize_date_columns(
        result,
        confirmed_data_types
    )

    return result