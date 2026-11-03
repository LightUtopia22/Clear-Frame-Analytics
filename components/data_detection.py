
'''
Columnn Type Detection
Confidence Scores
'''
"""
Data Detection Component

Detects the likely data type of each dataset column
and determines whether user confirmation is needed.
"""

import re
from datetime import datetime

import pandas as pd


AUTO_ACCEPT_THRESHOLD = 0.95


DATA_TYPES = [
    "Integer",
    "Decimal",
    "Date/Time",
    "Boolean",
    "Currency",
    "Percentage",
    "Email",
    "Identifier",
    "Categorical",
    "Text"
]


BOOLEAN_VALUES = {
    "true",
    "false",
    "yes",
    "no",
    "y",
    "n",
    "t",
    "f"
}


PERSON_NAME_HINTS = {
    "name",
    "fullname",
    "firstname",
    "lastname",
    "middlename",
    "employeename",
    "customername",
    "studentname",
    "patientname",
    "personname"
}


CATEGORICAL_NAME_HINTS = {
    "department",
    "division",
    "category",
    "status",
    "type",
    "group",
    "team",
    "region",
    "location",
    "role"
}


IDENTIFIER_NAME_HINTS = {
    "id",
    "identifier",
    "code",
    "accountnumber",
    "accountno",
    "employeenumber",
    "employeeno",
    "employeeid",
    "customerid",
    "productid",
    "orderid",
    "transactionid",
    "recordid"
}


DATE_NAME_HINTS = {
    "date",
    "datetime",
    "timestamp",
    "dob",
    "birthdate",
    "birthday",
    "createdat",
    "updatedat",
    "startdate",
    "enddate"
}


EMAIL_NAME_HINTS = {
    "email",
    "emailaddress",
    "emailaddr"
}


CURRENCY_NAME_HINTS = {
    "price",
    "cost",
    "salary",
    "revenue",
    "income",
    "amount",
    "total",
    "balance",
    "payment",
    "expense"
}


PERCENTAGE_NAME_HINTS = {
    "percentage",
    "percent",
    "pct",
    "rate"
}


BOOLEAN_NAME_HINTS = {
    "active",
    "enabled",
    "disabled",
    "valid",
    "approved",
    "complete",
    "completed",
    "available",
    "verified"
}


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)


CURRENCY_PATTERN = re.compile(
    r"^\s*\$\s*-?\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*$"
    r"|^\s*\$\s*-?\d+(?:\.\d+)?\s*$"
)


PERCENTAGE_PATTERN = re.compile(
    r"^\s*-?\d+(?:\.\d+)?\s*%\s*$"
)


INTEGER_PATTERN = re.compile(
    r"^[+-]?\d+$"
)


DECIMAL_PATTERN = re.compile(
    r"^[+-]?(?:\d+\.\d+|\d*\.\d+)$"
)


def normalize_column_name(column_name):
    """
    Normalize a column name so semantic hints
    can be compared consistently.
    """

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(column_name).lower()
    )


def get_non_missing_values(series):
    """
    Return usable non-missing values from a column.
    """

    values = series.dropna()

    if values.empty:
        return values

    if pd.api.types.is_object_dtype(values) or pd.api.types.is_string_dtype(values):

        values = values[
            values.astype(str).str.strip() != ""
        ]

    return values


def calculate_match_ratio(values, matcher):
    """
    Calculate the percentage of usable values
    that match a detection rule.
    """

    if len(values) == 0:
        return 0.0

    matches = 0

    for value in values:

        if matcher(value):
            matches += 1

    return matches / len(values)


def matches_email(value):
    """Check whether a value looks like an email address."""

    return bool(
        EMAIL_PATTERN.fullmatch(
            str(value).strip()
        )
    )


def matches_currency(value):
    """Check whether a value contains currency formatting."""

    return bool(
        CURRENCY_PATTERN.fullmatch(
            str(value).strip()
        )
    )


def matches_percentage(value):
    """Check whether a value contains percentage formatting."""

    return bool(
        PERCENTAGE_PATTERN.fullmatch(
            str(value).strip()
        )
    )


def matches_boolean(value):
    """Check whether a value looks like a Boolean."""

    if isinstance(value, bool):
        return True

    normalized_value = str(value).strip().lower()

    return normalized_value in BOOLEAN_VALUES


def matches_integer(value):
    """Check whether a value represents an integer."""

    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return True

    if isinstance(value, float):
        return value.is_integer()

    return bool(
        INTEGER_PATTERN.fullmatch(
            str(value).strip()
        )
    )


def matches_decimal(value):
    """Check whether a value represents a decimal number."""

    if isinstance(value, bool):
        return False

    if isinstance(value, float):
        return not value.is_integer()

    return bool(
        DECIMAL_PATTERN.fullmatch(
            str(value).strip()
        )
    )


def matches_date(value):
    """
    Check whether a value can reasonably be
    interpreted as a date or date/time.
    """

    if isinstance(value, (pd.Timestamp, datetime)):
        return True

    if isinstance(value, bool):
        return False

    if isinstance(value, (int, float)):
        return False

    text = str(value).strip()

    if not text:
        return False

    date_indicators = (
        "-",
        "/",
        ":"
    )

    month_names = (
        "jan",
        "feb",
        "mar",
        "apr",
        "may",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec"
    )

    has_date_indicator = any(
        indicator in text
        for indicator in date_indicators
    )

    has_month_name = any(
        month in text.lower()
        for month in month_names
    )

    if not has_date_indicator and not has_month_name:
        return False

    try:
        pd.to_datetime(
            text,
            errors="raise"
        )

        return True

    except (ValueError, TypeError, OverflowError):
        return False


def calculate_uniqueness(values):
    """
    Calculate the proportion of unique values
    in a column.
    """

    if len(values) == 0:
        return 0.0

    return values.astype(str).nunique() / len(values)


def calculate_cardinality(values):
    """Return the number of unique values."""

    if len(values) == 0:
        return 0

    return values.astype(str).nunique()


def has_name_hint(normalized_name, hints):
    """
    Check whether a normalized column name
    contains a semantic type hint.
    """

    if normalized_name in hints:
        return True

    return any(
        hint in normalized_name
        for hint in hints
        if len(hint) >= 3
    )


def detect_identifier(
    series,
    values,
    normalized_name
):
    """
    Evaluate whether a column contains identifiers.
    Person-name columns are candidates, not guaranteed keys.
    """

    if len(values) == 0:
        return 0.0, []

    uniqueness = calculate_uniqueness(values)
    reasons = []
    name_match = has_name_hint(
        normalized_name,
        IDENTIFIER_NAME_HINTS
    )
    person_name_match = normalized_name in PERSON_NAME_HINTS

    if name_match:
        confidence = 0.65
        reasons.append("Column name suggests identifier data.")
        if uniqueness >= 0.95:
            confidence += 0.30
            reasons.append("Most values are unique.")
    elif person_name_match:
        # A person's name is a plausible row identifier, but
        # not a guaranteed unique or stable primary key.
        confidence = 0.55
        reasons.append("Column name suggests a person name.")
        if uniqueness >= 0.95:
            confidence = 0.92
            reasons.append("Most names are unique.")
        elif uniqueness >= 0.70:
            confidence = 0.78
            reasons.append("Many names are unique.")
        else:
            confidence = 0.55
            reasons.append("Some names repeat.")
    else:
        confidence = 0.0
        if uniqueness >= 0.95:
            confidence = 0.30
            reasons.append("Most values are unique.")

    string_values = values.astype(str).str.strip()
    leading_zero_ratio = string_values.str.match(r"^0\d+$").mean()
    if leading_zero_ratio >= 0.50 and (name_match or not person_name_match):
        confidence += 0.10
        reasons.append("Values commonly contain leading zeros.")

    if not name_match and not person_name_match:
        confidence = min(confidence, 0.80)

    return min(confidence, 1.0), reasons


def detect_boolean(
    values,
    normalized_name
):
    """Evaluate whether a column contains Boolean data."""

    ratio = calculate_match_ratio(
        values,
        matches_boolean
    )

    confidence = ratio
    reasons = []

    if ratio > 0:
        reasons.append(
            f"{ratio:.0%} of values match Boolean values."
        )

    if has_name_hint(
        normalized_name,
        BOOLEAN_NAME_HINTS
    ):
        confidence += 0.05
        reasons.append(
            "Column name suggests Boolean data."
        )

    return min(confidence, 1.0), reasons


def detect_email(
    values,
    normalized_name
):
    """Evaluate whether a column contains email addresses."""

    ratio = calculate_match_ratio(
        values,
        matches_email
    )

    confidence = ratio
    reasons = []

    if ratio > 0:
        reasons.append(
            f"{ratio:.0%} of values match email formatting."
        )

    if has_name_hint(
        normalized_name,
        EMAIL_NAME_HINTS
    ):
        confidence += 0.05
        reasons.append(
            "Column name suggests email data."
        )

    return min(confidence, 1.0), reasons


def detect_currency(
    values,
    normalized_name
):
    """Evaluate whether a column contains currency data."""

    format_ratio = calculate_match_ratio(
        values,
        matches_currency
    )

    numeric_ratio = calculate_match_ratio(
        values,
        lambda value: matches_integer(value)
        or matches_decimal(value)
    )

    confidence = format_ratio
    reasons = []

    if format_ratio > 0:
        reasons.append(
            f"{format_ratio:.0%} of values use currency formatting."
        )

    if has_name_hint(
        normalized_name,
        CURRENCY_NAME_HINTS
    ):

        reasons.append(
            "Column name suggests currency data."
        )

        if numeric_ratio >= 0.95:
            confidence = max(
                confidence,
                0.97
            )

        else:
            confidence += 0.05

    return min(confidence, 1.0), reasons


def detect_percentage(
    values,
    normalized_name
):
    """Evaluate whether a column contains percentages."""

    format_ratio = calculate_match_ratio(
        values,
        matches_percentage
    )

    numeric_ratio = calculate_match_ratio(
        values,
        lambda value: matches_integer(value)
        or matches_decimal(value)
    )

    confidence = format_ratio
    reasons = []

    if format_ratio > 0:
        reasons.append(
            f"{format_ratio:.0%} of values use percentage formatting."
        )

    if has_name_hint(
        normalized_name,
        PERCENTAGE_NAME_HINTS
    ):

        reasons.append(
            "Column name suggests percentage data."
        )

        if numeric_ratio >= 0.95:
            confidence = max(
                confidence,
                0.97
            )

        else:
            confidence += 0.05

    return min(confidence, 1.0), reasons


def detect_date(
    values,
    normalized_name
):
    """Evaluate whether a column contains dates."""

    ratio = calculate_match_ratio(
        values,
        matches_date
    )

    confidence = ratio
    reasons = []

    if ratio > 0:
        reasons.append(
            f"{ratio:.0%} of values match date/time formatting."
        )

    if has_name_hint(
        normalized_name,
        DATE_NAME_HINTS
    ):
        confidence += 0.05
        reasons.append(
            "Column name suggests date/time data."
        )

    return min(confidence, 1.0), reasons


def detect_integer(values):
    """Evaluate whether a column contains integers."""

    ratio = calculate_match_ratio(
        values,
        matches_integer
    )

    reasons = []

    if ratio > 0:
        reasons.append(
            f"{ratio:.0%} of values are integers."
        )

    return ratio, reasons


def detect_decimal(values):
    """
    Evaluate whether a column contains numeric
    values that include decimal values.
    """

    numeric_ratio = calculate_match_ratio(
        values,
        lambda value: matches_integer(value)
        or matches_decimal(value)
    )

    decimal_ratio = calculate_match_ratio(
        values,
        matches_decimal
    )

    confidence = numeric_ratio
    reasons = []

    if numeric_ratio > 0:
        reasons.append(
            f"{numeric_ratio:.0%} of values are numeric."
        )

    if decimal_ratio > 0:
        reasons.append(
            "The column contains decimal values."
        )

    if decimal_ratio == 0:
        confidence = 0.0

    return confidence, reasons


def detect_categorical(values, normalized_name=""):
    """Evaluate whether a column contains categorical data."""

    if len(values) == 0:
        return 0.0, []

    # Repeated numbers, dates, and emails should not be
    # interpreted as categories solely due to repetition.
    non_text_ratio = calculate_match_ratio(
        values,
        lambda value: (
            matches_integer(value)
            or matches_decimal(value)
            or matches_currency(value)
            or matches_percentage(value)
            or matches_date(value)
            or matches_email(value)
        )
    )
    if non_text_ratio >= 0.80:
        return 0.0, []

    unique_count = calculate_cardinality(values)
    uniqueness = calculate_uniqueness(values)
    reasons = []

    if unique_count <= 20 and uniqueness <= 0.50:
        confidence = 0.95
        reasons.append("The column contains a small set of repeating values.")
    elif uniqueness <= 0.20:
        confidence = 0.97
        reasons.append("Values repeat frequently, suggesting categories.")
    elif uniqueness <= 0.50:
        confidence = 0.85
        reasons.append("The column contains repeated values.")
    else:
        confidence = 0.0

    if has_name_hint(normalized_name, CATEGORICAL_NAME_HINTS):
        confidence = max(confidence, 0.92 if uniqueness < 0.95 else 0.78)
        reasons.append("Column name suggests categorical data.")

    return confidence, reasons


def detect_text(values):
    """Evaluate whether a column contains general text."""

    if len(values) == 0:
        return 0.0, []

    string_values = values.astype(str)

    average_length = (
        string_values.str.len().mean()
    )

    uniqueness = calculate_uniqueness(values)

    confidence = 0.70
    reasons = [
        "Values are best represented as general text."
    ]

    if average_length >= 20:
        confidence = 0.95
        reasons.append(
            "Values contain longer text."
        )

    elif uniqueness >= 0.80:
        confidence = 0.90
        reasons.append(
            "Most text values are unique."
        )

    return confidence, reasons


def detect_column_type(series):
    """
    Detect the most likely semantic data type
    for one dataset column.
    """

    values = get_non_missing_values(series)

    column_name = str(series.name)

    normalized_name = normalize_column_name(
        column_name
    )

    if len(values) == 0:

        return {
            "column": column_name,
            "detected_type": "Text",
            "confidence": 0.0,
            "confidence_percent": 0,
            "auto_accepted": False,
            "requires_confirmation": True,
            "reasons": [
                "The column contains no usable values."
            ]
        }

    candidates = {}

    identifier_score, identifier_reasons = (
        detect_identifier(
            series,
            values,
            normalized_name
        )
    )

    candidates["Identifier"] = {
        "score": identifier_score,
        "reasons": identifier_reasons
    }

    boolean_score, boolean_reasons = (
        detect_boolean(
            values,
            normalized_name
        )
    )

    candidates["Boolean"] = {
        "score": boolean_score,
        "reasons": boolean_reasons
    }

    email_score, email_reasons = (
        detect_email(
            values,
            normalized_name
        )
    )

    candidates["Email"] = {
        "score": email_score,
        "reasons": email_reasons
    }

    currency_score, currency_reasons = (
        detect_currency(
            values,
            normalized_name
        )
    )

    candidates["Currency"] = {
        "score": currency_score,
        "reasons": currency_reasons
    }

    percentage_score, percentage_reasons = (
        detect_percentage(
            values,
            normalized_name
        )
    )

    candidates["Percentage"] = {
        "score": percentage_score,
        "reasons": percentage_reasons
    }

    date_score, date_reasons = detect_date(
        values,
        normalized_name
    )

    candidates["Date/Time"] = {
        "score": date_score,
        "reasons": date_reasons
    }

    integer_score, integer_reasons = (
        detect_integer(values)
    )

    candidates["Integer"] = {
        "score": integer_score,
        "reasons": integer_reasons
    }

    decimal_score, decimal_reasons = (
        detect_decimal(values)
    )

    candidates["Decimal"] = {
        "score": decimal_score,
        "reasons": decimal_reasons
    }

    categorical_score, categorical_reasons = (
        detect_categorical(values, normalized_name)
    )

    # A person-name column should not become Categorical
    # merely because some people share the same name.
    if normalized_name in PERSON_NAME_HINTS:
        categorical_score = 0.0
        categorical_reasons = []

    candidates["Categorical"] = {
        "score": categorical_score,
        "reasons": categorical_reasons
    }

    text_score, text_reasons = detect_text(
        values
    )

    candidates["Text"] = {
        "score": text_score,
        "reasons": text_reasons
    }

    type_priority = [
        "Email",
        "Currency",
        "Percentage",
        "Boolean",
        "Identifier",
        "Date/Time",
        "Decimal",
        "Integer",
        "Categorical",
        "Text"
    ]

    detected_type = max(
        type_priority,
        key=lambda data_type: (
            candidates[data_type]["score"],
            -type_priority.index(data_type)
        )
    )

    confidence = candidates[
        detected_type
    ]["score"]

    reasons = candidates[
        detected_type
    ]["reasons"]

    auto_accepted = (
        confidence >= AUTO_ACCEPT_THRESHOLD
    )

    return {
        "column": column_name,
        "detected_type": detected_type,
        "confidence": round(
            confidence,
            4
        ),
        "confidence_percent": round(
            confidence * 100,
            1
        ),
        "auto_accepted": auto_accepted,
        "requires_confirmation": not auto_accepted,
        "reasons": reasons
    }


def detect_dataset_types(df):
    """
    Detect the likely data type of every
    column in a dataset.
    """

    detection_results = []

    for column in df.columns:

        result = detect_column_type(
            df[column]
        )

        detection_results.append(
            result
        )

    return detection_results


def get_columns_requiring_confirmation(
    detection_results
):
    """
    Return only columns whose confidence is
    below the automatic acceptance threshold.
    """

    return [
        result
        for result in detection_results
        if result["requires_confirmation"]
    ]


def get_auto_accepted_columns(
    detection_results
):
    """
    Return columns automatically accepted
    by the detection system.
    """

    return [
        result
        for result in detection_results
        if result["auto_accepted"]
    ]
