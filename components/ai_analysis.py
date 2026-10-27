"""
AI-Assisted Analysis Component

Interprets a user's analysis request as a structured analysis plan,
validates the requested operations, and executes them with Pandas.
"""

from enum import Enum
from typing import List, Optional, Union

import pandas as pd
import streamlit as st
from openai import OpenAI
from pydantic import BaseModel, Field


MODEL = "gpt-6.1-sol"


class AnalysisError(Exception):
    """Error raised when an analysis request cannot be completed."""
    pass


# Supported operations

class OperationType(str, Enum):
    show_all = "show_all"
    sort = "sort"
    filter = "filter"
    select_columns = "select_columns"
    drop_columns = "drop_columns"
    rename_column = "rename_column"
    aggregate = "aggregate"
    group_aggregate = "group_aggregate"
    remove_duplicates = "remove_duplicates"
    drop_missing = "drop_missing"
    fill_missing = "fill_missing"
    replace_value = "replace_value"
    calculated_column = "calculated_column"
    limit_rows = "limit_rows"
    summary_statistics = "summary_statistics"


class AggregationType(str, Enum):
    mean = "mean"
    sum = "sum"
    min = "min"
    max = "max"
    count = "count"
    median = "median"
    std = "std"
    variance = "var"


class FilterOperator(str, Enum):
    equal = "equal"
    not_equal = "not_equal"
    greater_than = "greater_than"
    greater_than_or_equal = "greater_than_or_equal"
    less_than = "less_than"
    less_than_or_equal = "less_than_or_equal"
    contains = "contains"
    not_contains = "not_contains"
    starts_with = "starts_with"
    ends_with = "ends_with"
    is_missing = "is_missing"
    is_not_missing = "is_not_missing"


class CalculationOperator(str, Enum):
    add = "add"
    subtract = "subtract"
    multiply = "multiply"
    divide = "divide"
    percentage = "percentage"


# Values that can be safely represented in Structured Outputs
AnalysisValue = Union[str, int, float, bool]


# Structured output models

class AnalysisOperation(BaseModel):
    operation: OperationType

    # General column fields
    column: Optional[str] = None
    columns: Optional[List[str]] = None

    # Sorting
    ascending: Optional[bool] = None

    # Filtering
    filter_operator: Optional[FilterOperator] = None
    value: Optional[AnalysisValue] = None

    # Aggregation
    target_column: Optional[str] = None
    group_columns: Optional[List[str]] = None
    aggregation: Optional[AggregationType] = None

    # Rename
    new_name: Optional[str] = None

    # Missing values / replacement
    fill_value: Optional[AnalysisValue] = None
    old_value: Optional[AnalysisValue] = None
    new_value: Optional[AnalysisValue] = None

    # Calculated columns
    new_column: Optional[str] = None
    left_column: Optional[str] = None
    calculation_operator: Optional[CalculationOperator] = None
    right_column: Optional[str] = None
    number: Optional[float] = None

    # Limiting
    row_count: Optional[int] = None


class AnalysisPlan(BaseModel):
    operations: List[AnalysisOperation] = Field(
        description=(
            "Operations to perform in the order "
            "they should be executed."
        )
    )


# OpenAI setup

def get_openai_client():
    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except KeyError as error:
        raise AnalysisError(
            "The OpenAI API key could not be found."
        ) from error

    return OpenAI(api_key=api_key)


# Dataset information

def get_dataset_information(df):
    confirmed_types = st.session_state.get(
        "confirmed_data_types",
        {}
    )

    column_information = []

    for column in df.columns:
        confirmed_type = confirmed_types.get(column)

        if confirmed_type is not None:
            data_type = confirmed_type
        else:
            data_type = str(df[column].dtype)

        column_information.append(
            {
                "column_name": str(column),
                "data_type": str(data_type)
            }
        )

    return column_information

def is_no_change_request(analysis_request):
    """
    Determine whether the user is asking to return
    the entire dataset without making any changes.
    """

    request = (
        analysis_request
        .strip()
        .lower()
        .rstrip(".!?")
    )

    no_change_requests = {
        "show all rows and columns",
        "show all rows and all columns",
        "show the entire dataset",
        "show entire dataset",
        "show the full dataset",
        "show full dataset",
        "show all data",
        "show all the data",
        "show everything",
        "display all rows and columns",
        "display all rows and all columns",
        "display the entire dataset",
        "display entire dataset",
        "display the full dataset",
        "display full dataset",
        "display all data",
        "display all the data",
        "return all rows and columns",
        "return all rows and all columns",
        "return the entire dataset",
        "return entire dataset",
        "return the full dataset",
        "return full dataset",
        "keep all rows and columns",
        "keep all rows and all columns",
        "keep the entire dataset",
        "keep entire dataset",
        "keep the full dataset",
        "keep full dataset",
        "make no changes",
        "no changes",
        "do not make any changes",
        "don't make any changes",
        "keep the dataset as is"
    }

    return request in no_change_requests

# AI interpretation

def interpret_analysis_request(analysis_request, df):
    if not analysis_request.strip():
        raise AnalysisError(
            "Please enter an analysis request."
        )

    client = get_openai_client()

    dataset_information = get_dataset_information(df)

    system_message = """
You are the analysis-request interpreter for Clear Frame Analytics.

Your job is to convert the user's request into a structured analysis plan.

You do NOT write Python code.
You do NOT perform the calculations yourself.
You only select from the supported operations.

The operations will later be validated and executed by the application
using Pandas.

The dataset contains only the columns supplied to you.

Never invent a column that does not exist.

A request may contain MULTIPLE operations.

Return the operations in the order that produces the result the user
would reasonably expect.

Supported operations:

1. show_all

Return all rows and all columns without changing the dataset.

No additional fields are required.

Use this when the user is asking to view or return the entire dataset
without filtering, sorting, calculating, or otherwise changing it.

Examples:
"show all rows and columns"
"show the entire dataset"
"display all data"
"show everything"
"return the full dataset"

2. sort

Sort the rows by a column.

Use:
- column
- ascending

Examples:
"sort by salary highest to lowest"
"order by age descending"
"show youngest employees first"

3. filter

Keep rows matching a condition.

Use:
- column
- filter_operator
- value when needed

Supported filter operators:
- equal
- not_equal
- greater_than
- greater_than_or_equal
- less_than
- less_than_or_equal
- contains
- not_contains
- starts_with
- ends_with
- is_missing
- is_not_missing

4. select_columns

Keep only specified columns.

Use:
- columns

Examples:
"show only Name and Salary"
"display Department, Salary, and Age"
"keep only Name and Hire_Date"

5. drop_columns

Remove specified columns.

Use:
- columns

6. rename_column

Rename one column.

Use:
- column
- new_name

7. aggregate

Calculate one overall statistic.

Use:
- target_column
- aggregation

Supported aggregations:
- mean
- sum
- min
- max
- count
- median
- std
- variance

8. group_aggregate

Group rows and calculate a statistic.

Use:
- group_columns
- target_column
- aggregation

Example:
"average salary for each department"

9. remove_duplicates

Remove duplicate rows.

Optionally use:
- columns

If columns are provided, duplicates are determined using those columns.

10. drop_missing

Remove rows containing missing values.

Optionally use:
- columns

11. fill_missing

Replace missing values in one column.

Use:
- column
- fill_value

12. replace_value

Replace one value with another in a column.

Use:
- column
- old_value
- new_value

13. calculated_column

Create a new numeric column using existing numeric columns.

Use:
- new_column
- left_column
- calculation_operator
- either right_column OR number

Supported calculation operators:
- add
- subtract
- multiply
- divide
- percentage

Examples:

"create Total by multiplying Price by Quantity"

"create Bonus as Salary multiplied by 0.10"

"create Margin by subtracting Cost from Revenue"

For percentage:
left_column is treated as the numerator and right_column as the
denominator, and the result is multiplied by 100.

14. limit_rows

Keep only the first requested number of rows.

Use:
- row_count

Examples:
"show the first 10 rows"
"show the first 5 records"

This is also useful with sorting for requests such as:
"show the top 5 highest salaries"

15. summary_statistics

Generate descriptive statistics.

Optionally use:
- columns

Important interpretation rules:

- A user may request several operations in one sentence.

- Include every reasonable requested operation.

- Do not ignore part of the request just because another operation
  is present.

- Preserve the user's intended order when it matters.

- Use show_all only when the user is asking for the complete dataset
  without another transformation.

- "show all rows and columns" means show_all.

- "show the entire dataset" means show_all.

- "display all data" means show_all.

- "show everything" means show_all.

- If the user asks for particular columns instead of all columns,
  use select_columns rather than show_all.

- "show only Name and Salary" means select_columns with those columns.

- If the user asks for the first N rows without another transformation,
  use limit_rows.

- If the user asks for the first N rows and particular columns,
  use select_columns and limit_rows.

- "highest to lowest" means ascending = false.

- "lowest to highest" means ascending = true.

- "descending" means ascending = false.

- "ascending" means ascending = true.

- "top N" normally requires sorting descending followed by limit_rows.

- "bottom N" normally requires sorting ascending followed by limit_rows.

- "remove", "delete", or "drop" a column means drop_columns.

- "only show" particular columns means select_columns.

- "group by" means group_aggregate only when the user is actually asking
  for a grouped calculation such as average, total, count, minimum,
  maximum, median, standard deviation, or variance.

- If the user says something like "group/order the table by age descending"
  but is clearly asking for row ordering rather than a calculation,
  interpret that as sort.

- If the user asks to sort using a column and then remove that same column,
  sort first and drop the column afterward.

- If the user asks for an aggregation after filtering, filter first.

- Never generate arbitrary executable code.
"""

    user_message = f"""
Dataset columns and data types:

{dataset_information}

User analysis request:

{analysis_request}
"""

    try:
        response = client.responses.parse(
            model=MODEL,
            input=[
                {
                    "role": "system",
                    "content": system_message
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            text_format=AnalysisPlan
        )

        plan = response.output_parsed

        if plan is None:
            raise AnalysisError(
                "The analysis request could not be interpreted."
            )

        if not plan.operations:
            raise AnalysisError(
                "No supported analysis operations were found."
            )

        return plan

    except AnalysisError:
        raise

    except Exception as error:
        raise AnalysisError(
            f"The analysis request could not be interpreted: {error}"
        ) from error


# Validation helpers

def validate_column(column_name, df):
    if not column_name:
        raise AnalysisError(
            "A required column was not provided."
        )

    if column_name not in df.columns:
        raise AnalysisError(
            f"The column '{column_name}' does not exist in the dataset."
        )


def validate_columns(columns, df):
    if not columns:
        raise AnalysisError(
            "One or more columns are required for this operation."
        )

    for column in columns:
        validate_column(column, df)


def validate_numeric_column(column_name, df):
    validate_column(column_name, df)

    if not pd.api.types.is_numeric_dtype(df[column_name]):
        raise AnalysisError(
            f"The column '{column_name}' must contain numeric data "
            f"for this operation."
        )


# Individual operation execution

def execute_show_all(df, operation):
    """Return the complete dataset unchanged."""

    return df.copy().reset_index(drop=True)


def execute_sort(df, operation):
    validate_column(
        operation.column,
        df
    )

    if operation.ascending is None:
        raise AnalysisError(
            "The sort order was not specified."
        )

    return df.sort_values(
        by=operation.column,
        ascending=operation.ascending,
        na_position="last"
    ).reset_index(drop=True)


def execute_filter(df, operation):
    validate_column(
        operation.column,
        df
    )

    if operation.filter_operator is None:
        raise AnalysisError(
            "A filter condition was not provided."
        )

    column = df[operation.column]
    operator = operation.filter_operator

    if operator == FilterOperator.is_missing:
        mask = column.isna()

    elif operator == FilterOperator.is_not_missing:
        mask = column.notna()

    else:
        if operation.value is None:
            raise AnalysisError(
                "A comparison value is required for this filter."
            )

        value = operation.value

        if operator == FilterOperator.equal:
            mask = column == value

        elif operator == FilterOperator.not_equal:
            mask = column != value

        elif operator == FilterOperator.greater_than:
            mask = column > value

        elif operator == FilterOperator.greater_than_or_equal:
            mask = column >= value

        elif operator == FilterOperator.less_than:
            mask = column < value

        elif operator == FilterOperator.less_than_or_equal:
            mask = column <= value

        elif operator == FilterOperator.contains:
            mask = (
                column.astype(str)
                .str.contains(
                    str(value),
                    case=False,
                    na=False
                )
            )

        elif operator == FilterOperator.not_contains:
            mask = ~(
                column.astype(str)
                .str.contains(
                    str(value),
                    case=False,
                    na=False
                )
            )

        elif operator == FilterOperator.starts_with:
            mask = (
                column.astype(str)
                .str.startswith(
                    str(value),
                    na=False
                )
            )

        elif operator == FilterOperator.ends_with:
            mask = (
                column.astype(str)
                .str.endswith(
                    str(value),
                    na=False
                )
            )

        else:
            raise AnalysisError(
                "The requested filter is not supported."
            )

    return df.loc[mask].reset_index(drop=True)


def execute_select_columns(df, operation):
    validate_columns(
        operation.columns,
        df
    )

    return df[operation.columns].copy()


def execute_drop_columns(df, operation):
    validate_columns(
        operation.columns,
        df
    )

    return df.drop(
        columns=operation.columns
    )


def execute_rename_column(df, operation):
    validate_column(
        operation.column,
        df
    )

    if not operation.new_name:
        raise AnalysisError(
            "A new column name was not provided."
        )

    if (
        operation.new_name in df.columns
        and operation.new_name != operation.column
    ):
        raise AnalysisError(
            f"The column '{operation.new_name}' already exists."
        )

    return df.rename(
        columns={
            operation.column: operation.new_name
        }
    )


def execute_aggregate(df, operation):
    if operation.aggregation is None:
        raise AnalysisError(
            "An aggregation type was not provided."
        )

    validate_column(
        operation.target_column,
        df
    )

    aggregation = operation.aggregation.value
    target_column = operation.target_column

    if aggregation != "count":
        validate_numeric_column(
            target_column,
            df
        )

    if aggregation == "count":
        result_value = df[target_column].count()
    else:
        result_value = df[target_column].agg(
            aggregation
        )

    result_name = (
        f"{operation.aggregation.value.title()} "
        f"of {target_column}"
    )

    return pd.DataFrame(
        {
            result_name: [result_value]
        }
    )


def execute_group_aggregate(df, operation):
    if not operation.group_columns:
        raise AnalysisError(
            "At least one grouping column is required."
        )

    validate_columns(
        operation.group_columns,
        df
    )

    validate_column(
        operation.target_column,
        df
    )

    if operation.aggregation is None:
        raise AnalysisError(
            "An aggregation type was not provided."
        )

    aggregation = operation.aggregation.value

    if aggregation != "count":
        validate_numeric_column(
            operation.target_column,
            df
        )

    result = (
        df.groupby(
            operation.group_columns,
            dropna=False
        )[operation.target_column]
        .agg(aggregation)
        .reset_index()
    )

    result_name = (
        f"{operation.aggregation.value.title()} "
        f"of {operation.target_column}"
    )

    result = result.rename(
        columns={
            operation.target_column: result_name
        }
    )

    return result


def execute_remove_duplicates(df, operation):
    if operation.columns:
        validate_columns(
            operation.columns,
            df
        )

        return df.drop_duplicates(
            subset=operation.columns
        ).reset_index(drop=True)

    return df.drop_duplicates().reset_index(drop=True)


def execute_drop_missing(df, operation):
    if operation.columns:
        validate_columns(
            operation.columns,
            df
        )

        return df.dropna(
            subset=operation.columns
        ).reset_index(drop=True)

    return df.dropna().reset_index(drop=True)


def execute_fill_missing(df, operation):
    validate_column(
        operation.column,
        df
    )

    if operation.fill_value is None:
        raise AnalysisError(
            "A fill value was not provided."
        )

    result = df.copy()

    result[operation.column] = (
        result[operation.column]
        .fillna(operation.fill_value)
    )

    return result


def execute_replace_value(df, operation):
    validate_column(
        operation.column,
        df
    )

    if operation.old_value is None:
        raise AnalysisError(
            "The value to replace was not provided."
        )

    if operation.new_value is None:
        raise AnalysisError(
            "The replacement value was not provided."
        )

    result = df.copy()

    result[operation.column] = (
        result[operation.column]
        .replace(
            operation.old_value,
            operation.new_value
        )
    )

    return result


def execute_calculated_column(df, operation):
    if not operation.new_column:
        raise AnalysisError(
            "A name for the calculated column was not provided."
        )

    if operation.new_column in df.columns:
        raise AnalysisError(
            f"The column '{operation.new_column}' already exists."
        )

    validate_numeric_column(
        operation.left_column,
        df
    )

    if operation.calculation_operator is None:
        raise AnalysisError(
            "A calculation operation was not provided."
        )

    left = df[operation.left_column]

    if operation.right_column:
        validate_numeric_column(
            operation.right_column,
            df
        )

        right = df[operation.right_column]

    elif operation.number is not None:
        right = operation.number

    else:
        raise AnalysisError(
            "The calculated column requires another "
            "column or a numeric value."
        )

    operator = operation.calculation_operator

    if operator == CalculationOperator.add:
        result_values = left + right

    elif operator == CalculationOperator.subtract:
        result_values = left - right

    elif operator == CalculationOperator.multiply:
        result_values = left * right

    elif operator == CalculationOperator.divide:

        if isinstance(right, pd.Series):

            if (right == 0).any():
                raise AnalysisError(
                    "The calculation would divide by zero."
                )

        elif right == 0:
            raise AnalysisError(
                "The calculation would divide by zero."
            )

        result_values = left / right

    elif operator == CalculationOperator.percentage:

        if isinstance(right, pd.Series):

            if (right == 0).any():
                raise AnalysisError(
                    "The percentage calculation would divide by zero."
                )

        elif right == 0:
            raise AnalysisError(
                "The percentage calculation would divide by zero."
            )

        result_values = (left / right) * 100

    else:
        raise AnalysisError(
            "The requested calculation is not supported."
        )

    result = df.copy()

    result[operation.new_column] = result_values

    return result


def execute_limit_rows(df, operation):
    if operation.row_count is None:
        raise AnalysisError(
            "The number of rows was not provided."
        )

    if operation.row_count <= 0:
        raise AnalysisError(
            "The number of rows must be greater than zero."
        )

    return df.head(
        operation.row_count
    ).reset_index(drop=True)


def execute_summary_statistics(df, operation):
    if operation.columns:
        validate_columns(
            operation.columns,
            df
        )

        selected_df = df[operation.columns]

    else:
        selected_df = df

    numeric_df = selected_df.select_dtypes(
        include="number"
    )

    if numeric_df.empty:
        raise AnalysisError(
            "No numeric columns are available "
            "for summary statistics."
        )

    return (
        numeric_df.describe()
        .transpose()
        .reset_index()
        .rename(
            columns={
                "index": "Column"
            }
        )
    )


# Analysis plan execution

def execute_analysis_plan(df, plan):
    result = df.copy()

    for operation in plan.operations:

        if operation.operation == OperationType.show_all:
            result = execute_show_all(
                result,
                operation
            )

        elif operation.operation == OperationType.sort:
            result = execute_sort(
                result,
                operation
            )

        elif operation.operation == OperationType.filter:
            result = execute_filter(
                result,
                operation
            )

        elif operation.operation == OperationType.select_columns:
            result = execute_select_columns(
                result,
                operation
            )

        elif operation.operation == OperationType.drop_columns:
            result = execute_drop_columns(
                result,
                operation
            )

        elif operation.operation == OperationType.rename_column:
            result = execute_rename_column(
                result,
                operation
            )

        elif operation.operation == OperationType.aggregate:
            result = execute_aggregate(
                result,
                operation
            )

        elif operation.operation == OperationType.group_aggregate:
            result = execute_group_aggregate(
                result,
                operation
            )

        elif operation.operation == OperationType.remove_duplicates:
            result = execute_remove_duplicates(
                result,
                operation
            )

        elif operation.operation == OperationType.drop_missing:
            result = execute_drop_missing(
                result,
                operation
            )

        elif operation.operation == OperationType.fill_missing:
            result = execute_fill_missing(
                result,
                operation
            )

        elif operation.operation == OperationType.replace_value:
            result = execute_replace_value(
                result,
                operation
            )

        elif operation.operation == OperationType.calculated_column:
            result = execute_calculated_column(
                result,
                operation
            )

        elif operation.operation == OperationType.limit_rows:
            result = execute_limit_rows(
                result,
                operation
            )

        elif operation.operation == OperationType.summary_statistics:
            result = execute_summary_statistics(
                result,
                operation
            )

        else:
            raise AnalysisError(
                f"The operation '{operation.operation}' "
                f"is not supported."
            )

    return result.reset_index(drop=True)


# Main analysis function

def analyze_dataset(analysis_request, df):
    # Handle simple no change requests locally
    # without making an OpenAI API request
    if is_no_change_request(analysis_request):

        plan = AnalysisPlan(
            operations=[
                AnalysisOperation(
                    operation=OperationType.show_all
                )
            ]
        )

        result = df.copy().reset_index(
            drop=True
        )

        return result, plan

    # All other requests are interpreted by the API
    plan = interpret_analysis_request(
        analysis_request,
        df
    )

    result = execute_analysis_plan(
        df,
        plan
    )

    return result, plan