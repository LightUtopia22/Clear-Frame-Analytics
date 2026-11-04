
"""
Clear Frame Analytics - Data Detection Component

Detects likely column data types using column names,
data patterns, confidence scores, and dataset context.

Columns below the automatic acceptance threshold
require user confirmation.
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
    "true", "false", "yes", "no",
    "y", "n", "t", "f"
}

PERSON_NAME_HINTS = {
    "name", "fullname", "firstname", "lastname",
    "middlename", "employeename", "customername",
    "studentname", "patientname", "personname"
}

CATEGORICAL_NAME_HINTS = {
    "department", "division", "category", "status",
    "type", "group", "team", "region", "location", "role"
}

IDENTIFIER_NAME_HINTS = {
    "id", "identifier", "code", "accountnumber",
    "accountno", "employeenumber", "employeeno",
    "employeeid", "customerid", "productid",
    "orderid", "transactionid", "recordid"
}

DATE_NAME_HINTS = {
    "date", "datetime", "timestamp", "dob",
    "birthdate", "birthday", "createdat",
    "updatedat", "startdate", "enddate"
}

EMAIL_NAME_HINTS = {
    "email", "emailaddress", "emailaddr"
}

CURRENCY_NAME_HINTS = {
    "price", "cost", "salary", "revenue", "income",
    "amount", "total", "balance", "payment", "expense"
}

PERCENTAGE_NAME_HINTS = {
    "percentage", "percent", "pct", "rate",
    "score", "performancescore"
}

BOOLEAN_NAME_HINTS = {
    "active", "enabled", "disabled", "valid",
    "approved", "complete", "completed",
    "available", "verified"
}

MISSING_TEXT_VALUES = {
    "", "-", "--", "null", "none", "nan",
    "n/a", "na", "missing"
}

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

INTEGER_PATTERN = re.compile(
    r"^[+-]?\d+$"
)

DECIMAL_PATTERN = re.compile(
    r"^[+-]?(?:\d+\.\d+|\d*\.\d+)$"
)

NUMERIC_PATTERN = re.compile(
    r"^[+-]?(?:\d+(?:\.\d+)?|\.\d+)$"
)

GROUPED_NUMERIC_PATTERN = re.compile(
    r"^[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?$"
)

CURRENCY_PATTERN = re.compile(
    r"^\s*-?\$\s*(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)\s*$"
    r"|^\s*\$\s*-?(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)\s*$"
)

PERCENTAGE_PATTERN = re.compile(
    r"^\s*[+-]?(?:\d+(?:\.\d+)?|\.\d+)\s*%\s*$"
)


# ============================================================
# General helpers
# ============================================================

def normalize_column_name(column_name):
    """Normalize a column name for semantic comparison."""
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(column_name).lower()
    )


def has_name_hint(normalized_name, hints):
    """Check for an exact or embedded semantic name hint."""
    if normalized_name in hints:
        return True

    return any(
        hint in normalized_name
        for hint in hints
        if len(hint) >= 3
    )


def is_missing_value(value):
    """Recognize empty cells and common missing placeholders."""
    if pd.isna(value):
        return True

    if isinstance(value, str):
        return value.strip().lower() in MISSING_TEXT_VALUES

    return False


def get_non_missing_values(series):
    """Return usable values without missing placeholders."""
    return series[
        ~series.map(is_missing_value)
    ]


def calculate_match_ratio(values, matcher):
    """Calculate the proportion of values matching a rule."""
    if len(values) == 0:
        return 0.0

    matches = sum(
        bool(matcher(value))
        for value in values
    )

    return matches / len(values)


def calculate_uniqueness(values):
    """Calculate the proportion of distinct values."""
    if len(values) == 0:
        return 0.0

    return (
        values.astype(str).nunique(dropna=True)
        / len(values)
    )


def calculate_cardinality(values):
    """Return the number of distinct values."""
    if len(values) == 0:
        return 0

    return values.astype(str).nunique(dropna=True)


def parse_numeric_value(value):
    """
    Parse plain numbers and numbers containing commas.

    Does not automatically treat dollar or percent
    formatting as ordinary numeric values.
    """
    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        if pd.isna(value):
            return None
        return float(value)

    text = str(value).strip()

    if not (
        NUMERIC_PATTERN.fullmatch(text)
        or GROUPED_NUMERIC_PATTERN.fullmatch(text)
    ):
        return None

    try:
        return float(text.replace(",", ""))
    except (TypeError, ValueError, OverflowError):
        return None


def parse_currency_value(value):
    """Parse currency and plain numeric monetary values."""
    if isinstance(value, bool):
        return None

    text = str(value).strip()

    if "$" in text:
        if not CURRENCY_PATTERN.fullmatch(text):
            return None

        text = text.replace("$", "").strip()

    return parse_numeric_value(text)


def parse_percentage_value(value):
    """Parse values such as 92%, 88.5, and 93.5%."""
    if isinstance(value, bool):
        return None

    text = str(value).strip()

    if "%" in text:
        if not PERCENTAGE_PATTERN.fullmatch(text):
            return None

        text = text.replace("%", "").strip()

    return parse_numeric_value(text)


# ============================================================
# Individual value matchers
# ============================================================

def matches_email(value):
    return bool(
        EMAIL_PATTERN.fullmatch(str(value).strip())
    )


def matches_currency(value):
    return bool(
        CURRENCY_PATTERN.fullmatch(str(value).strip())
    )


def matches_percentage(value):
    return bool(
        PERCENTAGE_PATTERN.fullmatch(str(value).strip())
    )


def matches_boolean(value):
    if isinstance(value, bool):
        return True

    return (
        str(value).strip().lower()
        in BOOLEAN_VALUES
    )


def matches_integer(value):
    if isinstance(value, bool):
        return False

    numeric = parse_numeric_value(value)

    return (
        numeric is not None
        and numeric.is_integer()
    )


def matches_decimal(value):
    if isinstance(value, bool):
        return False

    numeric = parse_numeric_value(value)

    return (
        numeric is not None
        and not numeric.is_integer()
    )


def matches_numeric(value):
    return parse_numeric_value(value) is not None


def matches_date(value):
    """Check whether a value resembles a date."""
    if isinstance(value, (pd.Timestamp, datetime)):
        return True

    if isinstance(value, (bool, int, float)):
        return False

    text = str(value).strip()

    if not text:
        return False

    date_indicators = ("-", "/", ":")

    month_names = (
        "jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "oct", "nov", "dec"
    )

    has_indicator = any(
        indicator in text
        for indicator in date_indicators
    )

    has_month = any(
        month in text.lower()
        for month in month_names
    )

    if not has_indicator and not has_month:
        return False

    try:
        pd.to_datetime(
            text,
            errors="raise"
        )
        return True

    except (ValueError, TypeError, OverflowError):
        return False


# ============================================================
# Dataset-level identifier detection
# ============================================================

def is_explicit_identifier_name(column_name):
    """
    Identify column names that explicitly describe keys.

    A person's Name column is not treated as an
    explicit identifier.
    """
    normalized = normalize_column_name(column_name)

    if normalized in PERSON_NAME_HINTS:
        return False

    if normalized in IDENTIFIER_NAME_HINTS:
        return True

    return (
        normalized.endswith("id")
        or normalized.endswith("identifier")
        or normalized.endswith("number")
        or normalized.endswith("no")
    )


def find_explicit_identifier_columns(df):
    """
    Find strong identifier candidates across the dataset.

    A strong identifier has an identifier-like name,
    non-missing values, and high uniqueness.
    """
    identifier_columns = []

    for column in df.columns:
        if not is_explicit_identifier_name(column):
            continue

        values = get_non_missing_values(df[column])

        if len(values) == 0:
            continue

        uniqueness = calculate_uniqueness(values)
        completeness = len(values) / len(df) if len(df) else 0

        if uniqueness >= 0.95 and completeness >= 0.95:
            identifier_columns.append(str(column))

    return identifier_columns


# ============================================================
# Semantic data type detectors
# ============================================================

def detect_identifier(
    series,
    values,
    normalized_name,
    explicit_identifier_exists=False
):
    """
    Detect identifiers using column names and uniqueness.

    Person names are treated as Text when another
    strong identifier already exists.
    """
    if len(values) == 0:
        return 0.0, []

    uniqueness = calculate_uniqueness(values)

    name_match = is_explicit_identifier_name(
        series.name
    )

    person_name_match = (
        normalized_name in PERSON_NAME_HINTS
    )

    reasons = []

    if name_match:
        confidence = 0.65

        reasons.append(
            "Column name suggests identifier data."
        )

        if uniqueness >= 0.95:
            confidence = 0.98
            reasons.append(
                "Values are highly unique."
            )

        elif uniqueness >= 0.80:
            confidence = 0.80
            reasons.append(
                "Most values are unique."
            )

    elif person_name_match:
        if explicit_identifier_exists:
            confidence = 0.10
            reasons.append(
                "Another column is a stronger identifier."
            )

        elif uniqueness >= 0.95:
            confidence = 0.92
            reasons.append(
                "Most names are unique and no explicit "
                "identifier was detected."
            )

        elif uniqueness >= 0.70:
            confidence = 0.78
            reasons.append(
                "Many names are unique."
            )

        else:
            confidence = 0.40
            reasons.append(
                "Person names are not guaranteed identifiers."
            )

    else:
        confidence = 0.0

        if uniqueness >= 0.95:
            confidence = 0.30
            reasons.append(
                "Most values are unique."
            )

    string_values = values.astype(str).str.strip()

    leading_zero_ratio = (
        string_values.str.match(r"^0\d+$").mean()
    )

    if (
        leading_zero_ratio >= 0.50
        and name_match
    ):
        confidence += 0.02
        reasons.append(
            "Values frequently contain leading zeros."
        )

    if not name_match and not person_name_match:
        confidence = min(confidence, 0.80)

    return min(confidence, 1.0), reasons


def detect_boolean(values, normalized_name):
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


def detect_email(values, normalized_name):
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


def detect_currency(values, normalized_name):
    """
    Recognize mixed currency formats.

    Examples:
        $72,500.00
        81000
        65,250.50
        $76,000
    """
    format_ratio = calculate_match_ratio(
        values,
        matches_currency
    )

    valid_ratio = calculate_match_ratio(
        values,
        lambda value: (
            parse_currency_value(value) is not None
        )
    )

    name_hint = has_name_hint(
        normalized_name,
        CURRENCY_NAME_HINTS
    )

    reasons = []

    if format_ratio > 0:
        reasons.append(
            f"{format_ratio:.0%} of values contain "
            "currency symbols."
        )

    if name_hint:
        reasons.append(
            "Column name suggests monetary values."
        )

    if name_hint and valid_ratio >= 0.95:
        confidence = 0.98

    elif name_hint and valid_ratio >= 0.80:
        confidence = 0.90

    elif format_ratio >= 0.95:
        confidence = 0.97

    elif format_ratio >= 0.50 and valid_ratio >= 0.80:
        confidence = 0.90

    else:
        confidence = format_ratio

    return min(confidence, 1.0), reasons


def detect_percentage(values, normalized_name):
    """
    Recognize percentages with mixed formatting.

    Examples:
        92%
        88.5
        95%
        93.5%
    """
    format_ratio = calculate_match_ratio(
        values,
        matches_percentage
    )

    valid_ratio = calculate_match_ratio(
        values,
        lambda value: (
            parse_percentage_value(value) is not None
        )
    )

    name_hint = has_name_hint(
        normalized_name,
        PERCENTAGE_NAME_HINTS
    )

    reasons = []

    if format_ratio > 0:
        reasons.append(
            f"{format_ratio:.0%} of values use "
            "percentage formatting."
        )

    if name_hint:
        reasons.append(
            "Column name suggests percentage or score data."
        )

    if name_hint and valid_ratio >= 0.95:
        confidence = 0.98

    elif name_hint and valid_ratio >= 0.80:
        confidence = 0.90

    elif format_ratio >= 0.95:
        confidence = 0.97

    elif format_ratio >= 0.50 and valid_ratio >= 0.80:
        confidence = 0.90

    else:
        confidence = format_ratio

    return min(confidence, 1.0), reasons


def detect_date(values, normalized_name):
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
    numeric_ratio = calculate_match_ratio(
        values,
        matches_numeric
    )

    decimal_ratio = calculate_match_ratio(
        values,
        matches_decimal
    )

    reasons = []

    if numeric_ratio > 0:
        reasons.append(
            f"{numeric_ratio:.0%} of values are numeric."
        )

    if decimal_ratio > 0:
        reasons.append(
            "The column contains decimal values."
        )

    confidence = (
        numeric_ratio if decimal_ratio > 0 else 0.0
    )

    return confidence, reasons


def detect_categorical(values, normalized_name=""):
    if len(values) == 0:
        return 0.0, []

    non_text_ratio = calculate_match_ratio(
        values,
        lambda value: (
            matches_numeric(value)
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
        reasons.append(
            "The column contains a small set of "
            "repeating values."
        )

    elif uniqueness <= 0.20:
        confidence = 0.97
        reasons.append(
            "Values repeat frequently."
        )

    elif uniqueness <= 0.50:
        confidence = 0.85
        reasons.append(
            "The column contains repeated values."
        )

    else:
        confidence = 0.0

    if has_name_hint(
        normalized_name,
        CATEGORICAL_NAME_HINTS
    ):
        confidence = max(
            confidence,
            0.92 if uniqueness < 0.95 else 0.78
        )

        reasons.append(
            "Column name suggests categorical data."
        )

    return confidence, reasons


def detect_text(values, normalized_name=""):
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

    if normalized_name in PERSON_NAME_HINTS:
        confidence = 0.96
        reasons.append(
            "Column name identifies person-name text."
        )

    elif average_length >= 20:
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


# ============================================================
# Column type detection
# ============================================================

def detect_column_type(
    series,
    explicit_identifier_exists=False
):
    """
    Detect the most likely type for one column.

    The optional dataset context determines whether
    a person-name column should be considered an
    identifier or ordinary text.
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
            normalized_name,
            explicit_identifier_exists
        )
    )

    candidates["Identifier"] = {
        "score": identifier_score,
        "reasons": identifier_reasons
    }

    boolean_score, boolean_reasons = detect_boolean(
        values,
        normalized_name
    )

    candidates["Boolean"] = {
        "score": boolean_score,
        "reasons": boolean_reasons
    }

    email_score, email_reasons = detect_email(
        values,
        normalized_name
    )

    candidates["Email"] = {
        "score": email_score,
        "reasons": email_reasons
    }

    currency_score, currency_reasons = detect_currency(
        values,
        normalized_name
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
        detect_categorical(
            values,
            normalized_name
        )
    )

    if normalized_name in PERSON_NAME_HINTS:
        categorical_score = 0.0
        categorical_reasons = []

    candidates["Categorical"] = {
        "score": categorical_score,
        "reasons": categorical_reasons
    }

    text_score, text_reasons = detect_text(
        values,
        normalized_name
    )

    # Preserve the earlier Name-as-Identifier behavior
    # only when there is no explicit identifier.
    if (
        normalized_name in PERSON_NAME_HINTS
        and not explicit_identifier_exists
    ):
        text_score = min(text_score, 0.90)

    candidates["Text"] = {
        "score": text_score,
        "reasons": text_reasons
    }

    # Avoid classifying ID columns as numeric simply
    # because their values contain numbers.
    if is_explicit_identifier_name(column_name):
        candidates["Integer"]["score"] = min(
            candidates["Integer"]["score"],
            0.50
        )
        candidates["Decimal"]["score"] = min(
            candidates["Decimal"]["score"],
            0.50
        )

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
        "confidence": round(confidence, 4),
        "confidence_percent": round(
            confidence * 100, 1
        ),
        "auto_accepted": auto_accepted,
        "requires_confirmation": not auto_accepted,
        "reasons": reasons
    }


# ============================================================
# Dataset-wide detection
# ============================================================

def detect_dataset_types(df):
    """
    Detect column types using dataset-wide context.
    """
    identifier_columns = (
        find_explicit_identifier_columns(df)
    )

    detection_results = []

    for column in df.columns:
        result = detect_column_type(
            df[column],
            explicit_identifier_exists=bool(
                [
                    identifier
                    for identifier in identifier_columns
                    if identifier != str(column)
                ]
            )
        )

        detection_results.append(result)

    return detection_results


def get_columns_requiring_confirmation(
    detection_results
):
    """Return columns below the acceptance threshold."""
    return [
        result
        for result in detection_results
        if result["requires_confirmation"]
    ]


def get_auto_accepted_columns(
    detection_results
):
    """Return automatically accepted columns."""
    return [
        result
        for result in detection_results
        if result["auto_accepted"]
    ]
