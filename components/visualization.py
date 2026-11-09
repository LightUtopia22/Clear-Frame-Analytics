"""
Visualization Component

Handles analysis-aware chart generation,
automatic column selection, chart customization,
colors, titles, and chart recommendations.
"""

import matplotlib.pyplot as plt
import pandas as pd

CHART_COLORS = {
    "Black": "#000000",
    "Grey": "#808080",
    "Red": "#FF0000",
    "Yellow": "#FFFF00",
    "Green": "#00A651",
    "Blue": "#0099E6",
    "Cyan": "#00FFFF",
    "Pink": "#FF69B4",
    "Brown": "#8B4513",
    "Beige": "#F5F5DC"
}

DEFAULT_CHART_COLORS = [
    "#0099E6",
    "#FF0000",
    "#00A651",
    "#FFFF00",
    "#FF69B4",
    "#00FFFF",
    "#8B4513",
    "#808080",
    "#F5F5DC",
    "#000000"
]

CHART_TYPES = [
    "Bar Chart",
    "Line Chart",
    "Scatter Plot",
    "Histogram",
    "Pie Chart",
    "Box Plot"
]

def get_explicit_visualization(df, analysis_plan):
    """Return a validated, user-requested chart specification, if any."""
    if not isinstance(analysis_plan, dict):
        return None
    spec = analysis_plan.get("visualization")
    if not isinstance(spec, dict) or not spec.get("requested"):
        return None
    if spec.get("chart_type") not in CHART_TYPES:
        return None
    for name in ("x_column", "y_column"):
        if spec.get(name) and spec[name] not in df.columns:
            return None
    return spec

def get_chart_types():
    """Return available chart types."""

    return CHART_TYPES

def get_color_names():
    """Return available chart colors."""

    return list(CHART_COLORS.keys())

def format_column_name(column_name):
    """Format a column name for display on a chart."""

    return str(column_name).replace("_", " ")

def is_identifier_column(column, confirmed_types=None):
    """Determine whether a column represents an identifier."""

    if confirmed_types:

        confirmed_type = confirmed_types.get(column)

        if confirmed_type == "Identifier":
            return True

    column_name = (
        str(column)
        .lower()
        .replace("_", "")
        .replace(" ", "")
    )

    identifier_names = {
        "id",
        "employeeid",
        "customerid",
        "productid",
        "orderid",
        "userid",
        "studentid",
        "accountid",
        "transactionid",
        "recordid"
    }

    if column_name in identifier_names:
        return True

    if column_name.endswith("id"):
        return True

    return False

def get_numeric_columns(df, confirmed_types=None):
    """Return meaningful numeric measurement columns."""

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    return [
        column
        for column in numeric_columns
        if not is_identifier_column(
            column,
            confirmed_types
        )
    ]

def get_datetime_columns(df, confirmed_types=None):
    """Return date and time columns."""

    datetime_columns = []

    for column in df.columns:

        if confirmed_types:

            confirmed_type = confirmed_types.get(
                column
            )

            if confirmed_type == "Date/Time":
                datetime_columns.append(column)
                continue

        if pd.api.types.is_datetime64_any_dtype(
            df[column]
        ):
            datetime_columns.append(column)

    return datetime_columns

def get_categorical_columns(df, confirmed_types=None):
    """Return reasonable categorical chart columns."""

    categorical_columns = []

    for column in df.columns:

        if is_identifier_column(
            column,
            confirmed_types
        ):
            continue

        if confirmed_types:

            confirmed_type = confirmed_types.get(
                column
            )

            if confirmed_type == "Categorical":
                categorical_columns.append(column)
                continue

        if (
            pd.api.types.is_object_dtype(df[column])
            or pd.api.types.is_string_dtype(df[column])
            or pd.api.types.is_bool_dtype(df[column])
        ):

            unique_count = df[column].nunique(
                dropna=True
            )

            if unique_count <= 20:
                categorical_columns.append(column)

    return categorical_columns

def get_text_label_column(df, confirmed_types=None):
    """
    Find a useful text column for labeling
    individual records.
    """

    preferred_names = [
        "name",
        "employee_name",
        "employee name",
        "product_name",
        "product name",
        "customer_name",
        "customer name"
    ]

    for preferred_name in preferred_names:

        for column in df.columns:

            if str(column).lower() == preferred_name:
                return column

    for column in df.columns:

        if is_identifier_column(
            column,
            confirmed_types
        ):
            continue

        if (
            pd.api.types.is_object_dtype(df[column])
            or pd.api.types.is_string_dtype(df[column])
        ):

            unique_count = df[column].nunique(
                dropna=True
            )

            if (
                unique_count > 1
                and unique_count <= 20
            ):
                return column

    return None

def get_plan_operations(analysis_plan):
    """Return operations stored in the analysis plan."""

    if not analysis_plan:
        return []

    return analysis_plan.get(
        "operations",
        []
    )

def get_analysis_focus_column(
    df,
    analysis_plan
):
    """
    Determine the main numeric column referenced
    by the user's analysis request.
    """

    operations = get_plan_operations(
        analysis_plan
    )

    for operation in reversed(operations):

        operation_type = operation.get(
            "operation"
        )

        if operation_type == "sort":

            column = operation.get("column")

            if (
                column in df.columns
                and pd.api.types.is_numeric_dtype(
                    df[column]
                )
            ):
                return column

        if operation_type == "calculated_column":

            column = operation.get(
                "new_column"
            )

            if (
                column in df.columns
                and pd.api.types.is_numeric_dtype(
                    df[column]
                )
            ):
                return column

        if operation_type == "aggregate":

            target = operation.get(
                "target_column"
            )

            aggregation = operation.get(
                "aggregation"
            )

            expected_name = (
                f"{str(aggregation).title()} "
                f"of {target}"
            )

            if expected_name in df.columns:
                return expected_name

            if target in df.columns:
                return target

        if operation_type == "group_aggregate":

            target = operation.get(
                "target_column"
            )

            aggregation = operation.get(
                "aggregation"
            )

            expected_name = (
                f"{str(aggregation).title()} "
                f"of {target}"
            )

            if expected_name in df.columns:
                return expected_name

            if target in df.columns:
                return target

    return None

def get_analysis_group_column(
    df,
    analysis_plan
):
    """Find a grouping column used by the analysis."""

    operations = get_plan_operations(
        analysis_plan
    )

    for operation in reversed(operations):

        if operation.get(
            "operation"
        ) == "group_aggregate":

            group_columns = operation.get(
                "group_columns"
            )

            if group_columns:

                for column in group_columns:

                    if column in df.columns:
                        return column

    return None

def recommend_chart_type(
    df,
    analysis_plan=None,
    confirmed_types=None
):
    """
    Recommend the initial chart type based on
    the analysis plan and resulting dataset.
    """

    explicit = get_explicit_visualization(df, analysis_plan)
    if explicit:
        return explicit["chart_type"]

    operations = get_plan_operations(
        analysis_plan
    )

    for operation in operations:

        if operation.get(
            "operation"
        ) == "group_aggregate":
            return "Bar Chart"

    for operation in operations:

        if operation.get(
            "operation"
        ) == "sort":
            return "Bar Chart"

    numeric_columns = get_numeric_columns(
        df,
        confirmed_types
    )

    categorical_columns = get_categorical_columns(
        df,
        confirmed_types
    )

    datetime_columns = get_datetime_columns(
        df,
        confirmed_types
    )

    if datetime_columns and numeric_columns:
        return "Line Chart"

    if categorical_columns and numeric_columns:
        return "Bar Chart"

    if len(numeric_columns) >= 2:
        return "Scatter Plot"

    if len(numeric_columns) == 1:
        return "Histogram"

    if categorical_columns:
        return "Pie Chart"

    return "Bar Chart"

def get_recommendation_reason(
    df,
    recommended_chart,
    analysis_plan=None,
    confirmed_types=None
):
    """
    Return a short explanation for why a chart
    was recommended.
    """

    configuration = get_chart_configuration(
        df,
        recommended_chart,
        confirmed_types,
        analysis_plan
    )

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    category_column = configuration["category_column"]

    if recommended_chart == "Bar Chart":

        if x_column and y_column:
            return (
                f"Best fit for comparing {format_column_name(y_column)} "
                f"across {format_column_name(x_column)}."
            )

        return (
            "Best fit for comparing values "
            "across individual records."
        )

    if recommended_chart == "Line Chart":

        if x_column and y_column:
            return (
                f"Best fit for showing how "
                f"{format_column_name(y_column)} changes across "
                f"{format_column_name(x_column)}."
            )

        return (
            "Best fit for showing changes "
            "across an ordered sequence."
        )

    if recommended_chart == "Scatter Plot":

        if x_column and y_column:
            return (
                f"Best fit for comparing the relationship "
                f"between {format_column_name(x_column)} and "
                f"{format_column_name(y_column)}."
            )

        return (
            "Best fit for comparing two numeric variables."
        )

    if recommended_chart == "Histogram":

        if x_column:
            return (
                f"Best fit for showing the distribution "
                f"of {format_column_name(x_column)}."
            )

        return (
            "Best fit for showing the distribution "
            "of a numeric column."
        )

    if recommended_chart == "Pie Chart":

        if category_column:
            return (
                f"Best fit for showing the proportion "
                f"of records in each "
                f"{format_column_name(category_column)} category."
            )

        return (
            "Best fit for showing category proportions."
        )

    if recommended_chart == "Box Plot":

        if y_column:
            return (
                f"Best fit for showing the spread "
                f"and distribution of "
                f"{format_column_name(y_column)}."
            )

        return (
            "Best fit for showing numeric distributions "
            "and possible outliers."
        )

    return "Recommended based on the current analysis."

def get_chart_configuration(
    df,
    chart_type,
    confirmed_types=None,
    analysis_plan=None
):
    """
    Determine the columns that should be used
    by the selected chart.
    """

    numeric_columns = get_numeric_columns(
        df,
        confirmed_types
    )

    categorical_columns = get_categorical_columns(
        df,
        confirmed_types
    )

    datetime_columns = get_datetime_columns(
        df,
        confirmed_types
    )

    focus_column = get_analysis_focus_column(
        df,
        analysis_plan
    )

    group_column = get_analysis_group_column(
        df,
        analysis_plan
    )

    label_column = get_text_label_column(
        df,
        confirmed_types
    )

    configuration = {
        "x_column": None,
        "y_column": None,
        "category_column": None,
        "numeric_columns": numeric_columns
    }

    if chart_type == "Bar Chart":

        if group_column and focus_column:
            configuration["x_column"] = group_column
            configuration["y_column"] = focus_column

        elif label_column and focus_column:
            configuration["x_column"] = label_column
            configuration["y_column"] = focus_column

        elif categorical_columns and focus_column:
            configuration["x_column"] = categorical_columns[0]
            configuration["y_column"] = focus_column

        elif categorical_columns and numeric_columns:
            configuration["x_column"] = categorical_columns[0]
            configuration["y_column"] = numeric_columns[0]

        elif label_column and numeric_columns:
            configuration["x_column"] = label_column
            configuration["y_column"] = numeric_columns[0]

        elif numeric_columns:
            configuration["y_column"] = (
                focus_column
                if focus_column
                else numeric_columns[0]
            )

    elif chart_type == "Line Chart":

        if datetime_columns and focus_column:
            configuration["x_column"] = datetime_columns[0]
            configuration["y_column"] = focus_column

        elif datetime_columns and numeric_columns:
            configuration["x_column"] = datetime_columns[0]
            configuration["y_column"] = numeric_columns[0]

        elif len(numeric_columns) >= 2:
            configuration["x_column"] = numeric_columns[0]

            if (
                focus_column
                and focus_column != numeric_columns[0]
            ):
                configuration["y_column"] = focus_column

            else:
                configuration["y_column"] = numeric_columns[1]

        elif numeric_columns:
            configuration["y_column"] = (
                focus_column
                if focus_column
                else numeric_columns[0]
            )

    elif chart_type == "Scatter Plot":

        if len(numeric_columns) >= 2:

            if focus_column in numeric_columns:

                other_columns = [
                    column
                    for column in numeric_columns
                    if column != focus_column
                ]

                if other_columns:
                    configuration["x_column"] = other_columns[0]
                    configuration["y_column"] = focus_column

            else:
                configuration["x_column"] = numeric_columns[0]
                configuration["y_column"] = numeric_columns[1]

        elif numeric_columns:
            configuration["y_column"] = numeric_columns[0]

    elif chart_type == "Histogram":

        if focus_column:
            configuration["x_column"] = focus_column

        elif numeric_columns:
            configuration["x_column"] = numeric_columns[0]

    elif chart_type == "Pie Chart":

        if group_column:
            configuration["category_column"] = group_column

        elif categorical_columns:
            configuration["category_column"] = categorical_columns[0]

    elif chart_type == "Box Plot":

        if group_column and focus_column:
            configuration["x_column"] = group_column
            configuration["y_column"] = focus_column

        elif categorical_columns and focus_column:
            configuration["x_column"] = categorical_columns[0]
            configuration["y_column"] = focus_column

        elif categorical_columns and numeric_columns:
            configuration["x_column"] = categorical_columns[0]
            configuration["y_column"] = numeric_columns[0]

        elif numeric_columns:
            configuration["y_column"] = (
                focus_column
                if focus_column
                else numeric_columns[0]
            )

    explicit = get_explicit_visualization(df, analysis_plan)
    if explicit and explicit["chart_type"] == chart_type:
        x_column = explicit.get("x_column")
        y_column = explicit.get("y_column")
        if chart_type == "Pie Chart":
            configuration["category_column"] = x_column
        else:
            if x_column:
                configuration["x_column"] = x_column
            if y_column:
                configuration["y_column"] = y_column

    return configuration

def get_default_titles(
    df,
    chart_type,
    confirmed_types=None,
    analysis_plan=None
):
    """Generate meaningful default chart titles."""

    configuration = get_chart_configuration(
        df,
        chart_type,
        confirmed_types,
        analysis_plan
    )

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    category_column = configuration["category_column"]

    chart_title = ""
    x_title = ""
    y_title = ""

    display_x = (
        format_column_name(x_column)
        if x_column
        else ""
    )

    display_y = (
        format_column_name(y_column)
        if y_column
        else ""
    )

    display_category = (
        format_column_name(category_column)
        if category_column
        else ""
    )

    if chart_type == "Bar Chart":

        if x_column and y_column:
            chart_title = (
                f"{display_y} by {display_x}"
            )

            x_title = display_x
            y_title = display_y

        elif y_column:
            chart_title = display_y
            x_title = "Record"
            y_title = display_y

    elif chart_type == "Line Chart":

        if x_column and y_column:
            chart_title = (
                f"{display_y} by {display_x}"
            )

            x_title = display_x
            y_title = display_y

        elif y_column:
            chart_title = display_y
            x_title = "Record"
            y_title = display_y

    elif chart_type == "Scatter Plot":

        if x_column and y_column:
            chart_title = (
                f"{display_y} vs {display_x}"
            )

            x_title = display_x
            y_title = display_y

        elif y_column:
            chart_title = display_y
            x_title = "Record"
            y_title = display_y

    elif chart_type == "Histogram":

        if x_column:
            chart_title = (
                f"Distribution of {display_x}"
            )

            x_title = display_x
            y_title = "Frequency"

    elif chart_type == "Pie Chart":

        if category_column:
            chart_title = (
                f"Distribution of {display_category}"
            )

    elif chart_type == "Box Plot":

        if x_column and y_column:
            chart_title = (
                f"{display_y} Distribution by {display_x}"
            )

            x_title = display_x
            y_title = display_y

        elif y_column:
            chart_title = (
                f"Distribution of {display_y}"
            )

            x_title = display_y
            y_title = display_y

    explicit = get_explicit_visualization(df, analysis_plan)
    if explicit and explicit["chart_type"] == chart_type:
        chart_title = explicit.get("title") or chart_title
        x_title = explicit.get("x_axis_label") or x_title
        y_title = explicit.get("y_axis_label") or y_title

    return chart_title, x_title, y_title

def get_chart_elements(
    df,
    chart_type,
    confirmed_types=None,
    analysis_plan=None
):
    """Return customizable chart elements."""

    configuration = get_chart_configuration(
        df,
        chart_type,
        confirmed_types,
        analysis_plan
    )

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    category_column = configuration["category_column"]

    if chart_type == "Bar Chart":

        if x_column:
            return (
                df[x_column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

        if y_column:
            return [str(y_column)]

    if chart_type == "Pie Chart":

        if category_column:
            return (
                df[category_column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

    if chart_type in [
        "Line Chart",
        "Scatter Plot",
        "Histogram"
    ]:

        if y_column:
            return [str(y_column)]

        if x_column:
            return [str(x_column)]

    if chart_type == "Box Plot":

        if x_column:
            return (
                df[x_column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

        if y_column:
            return [str(y_column)]

    return []

def create_default_color_map(
    elements,
    chart_type=None
):
    """Create initial chart colors."""

    color_map = {}

    for index, element in enumerate(elements):

        if chart_type in [
            "Pie Chart",
            "Line Chart"
        ]:

            color_map[str(element)] = (
                DEFAULT_CHART_COLORS[
                    index % len(DEFAULT_CHART_COLORS)
                ]
            )

        else:

            color_map[str(element)] = (
                CHART_COLORS["Blue"]
            )

    return color_map

def update_element_color(
    color_map,
    selected_element,
    selected_color
):
    """Change one chart element color."""

    if selected_element is None:
        return color_map

    if selected_color not in CHART_COLORS:
        return color_map

    if selected_element == "All Elements":
        for element in color_map:
            color_map[element] = CHART_COLORS[selected_color]
    else:
        color_map[str(selected_element)] = CHART_COLORS[selected_color]

    return color_map

def generate_chart(
    df,
    chart_type,
    color_map,
    chart_title="",
    x_axis_title="",
    y_axis_title="",
    confirmed_types=None,
    analysis_plan=None
):
    """Generate the selected chart."""

    configuration = get_chart_configuration(
        df,
        chart_type,
        confirmed_types,
        analysis_plan
    )

    numeric_columns = configuration[
        "numeric_columns"
    ]

    if (
        not numeric_columns
        and chart_type != "Pie Chart"
    ):
        return None

    if (
        chart_type == "Pie Chart"
        and not configuration["category_column"]
    ):
        return None

    figure, axis = plt.subplots(
        figsize=(7, 3.8)
    )

    if chart_type == "Bar Chart":

        _create_bar_chart(
            df,
            axis,
            configuration,
            color_map
        )

    elif chart_type == "Line Chart":

        _create_line_chart(
            df,
            axis,
            configuration,
            color_map
        )

    elif chart_type == "Scatter Plot":

        _create_scatter_plot(
            df,
            axis,
            configuration,
            color_map
        )

    elif chart_type == "Histogram":

        _create_histogram(
            df,
            axis,
            configuration,
            color_map
        )

    elif chart_type == "Pie Chart":

        _create_pie_chart(
            df,
            axis,
            configuration,
            color_map
        )

    elif chart_type == "Box Plot":

        _create_box_plot(
            df,
            axis,
            configuration,
            color_map
        )

    if chart_title:

        axis.set_title(
            chart_title,
            fontsize=14,
            fontweight="bold",
            pad=12
        )

    if chart_type != "Pie Chart":

        if x_axis_title:
            axis.set_xlabel(
                x_axis_title
            )

        if y_axis_title:
            axis.set_ylabel(
                y_axis_title
            )

    figure.tight_layout()

    return figure

def _create_bar_chart(df, axis, configuration, color_map):
    """Display missing numeric values as N/A without changing the dataset."""
    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    if not y_column:
        return

    if x_column:
        labels = df[x_column].fillna("Missing").astype(str)
        values = pd.to_numeric(df[y_column], errors="coerce")
        positions = list(range(len(df)))
        colors = [
            color_map.get(label, CHART_COLORS["Blue"])
            for label in labels
        ]
        axis.bar(positions, values.fillna(0), color=colors)
        axis.set_xticks(positions)
        axis.set_xticklabels(labels)
        missing_positions = [i for i, missing in enumerate(values.isna()) if missing]
        for position in missing_positions:
            axis.annotate(
                "N/A", (position, 0), xytext=(0, 5),
                textcoords="offset points", ha="center", va="bottom",
                fontsize=9, color="#666666"
            )
        if len(df) > 6:
            axis.tick_params(axis="x", rotation=45)
    else:
        values = pd.to_numeric(df[y_column], errors="coerce")
        positions = list(range(len(df)))
        color = color_map.get(str(y_column), CHART_COLORS["Blue"])
        axis.bar(positions, values.fillna(0), color=color)
        for position, missing in enumerate(values.isna()):
            if missing:
                axis.annotate(
                    "N/A", (position, 0), xytext=(0, 5),
                    textcoords="offset points", ha="center", va="bottom",
                    fontsize=9, color="#666666"
                )

def _create_line_chart(df, axis, configuration, color_map):
    """Leave gaps where numeric measurements are missing."""
    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    if not y_column:
        return

    color = color_map.get(str(y_column), CHART_COLORS["Blue"])
    values = pd.to_numeric(df[y_column], errors="coerce")
    if x_column:
        valid_x = df[x_column].notna()
        axis.plot(
            df.loc[valid_x, x_column], values.loc[valid_x],
            color=color, marker="o"
        )
        missing_count = int((~valid_x).sum())
        if missing_count:
            axis.text(
                0.99, 0.02, f"{missing_count} missing X value(s) not plotted",
                transform=axis.transAxes, ha="right", va="bottom",
                fontsize=8, color="#666666"
            )
    else:
        axis.plot(range(len(df)), values.to_numpy(), color=color, marker="o")

def _create_scatter_plot(df, axis, configuration, color_map):
    """Indicate records that cannot be plotted due to missing coordinates."""
    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    if not y_column:
        return

    color = color_map.get(str(y_column), CHART_COLORS["Blue"])
    y_values = pd.to_numeric(df[y_column], errors="coerce")
    if x_column:
        x_values = pd.to_numeric(df[x_column], errors="coerce")
    else:
        x_values = pd.Series(range(len(df)), index=df.index)
    valid = x_values.notna() & y_values.notna()
    axis.scatter(x_values[valid], y_values[valid], color=color)
    missing_count = int((~valid).sum())
    if missing_count:
        axis.text(
            0.99, 0.02, f"{missing_count} record(s) missing chart coordinates",
            transform=axis.transAxes, ha="right", va="bottom",
            fontsize=8, color="#666666"
        )

def _create_histogram(df, axis, configuration, color_map):
    """Report missing measurements excluded from the distribution."""
    column = configuration["x_column"]
    if not column:
        return

    color = color_map.get(str(column), CHART_COLORS["Blue"])
    values = pd.to_numeric(df[column], errors="coerce")
    axis.hist(values.dropna(), color=color, edgecolor="#808080", linewidth=0.7)
    missing_count = int(values.isna().sum())
    if missing_count:
        axis.text(
            0.99, 0.98, f"Missing values: {missing_count}",
            transform=axis.transAxes, ha="right", va="top",
            fontsize=8, color="#666666"
        )

def _create_pie_chart(
    df,
    axis,
    configuration,
    color_map
):
    """Create a pie chart."""

    category_column = configuration[
        "category_column"
    ]

    if not category_column:
        return

    chart_data = (
        df[category_column]
        .fillna("Missing")
        .astype(str)
        .value_counts()
    )

    colors = [
        color_map.get(
            str(element),
            DEFAULT_CHART_COLORS[
                index % len(DEFAULT_CHART_COLORS)
            ]
        )
        for index, element in enumerate(
            chart_data.index
        )
    ]

    wedges, labels, percentages = axis.pie(
        chart_data.values,
        labels=chart_data.index,
        colors=colors,
        autopct="%1.1f%%"
    )

    for wedge, percentage in zip(
        wedges,
        percentages
    ):

        red, green, blue, alpha = (
            wedge.get_facecolor()
        )

        if (
            red < 0.1
            and green < 0.1
            and blue < 0.1
        ):
            percentage.set_color("white")

        else:
            percentage.set_color("black")

def _create_box_plot(df, axis, configuration, color_map):
    """Retain categories with no measurements and mark them N/A."""
    x_column = configuration["x_column"]
    y_column = configuration["y_column"]
    if not y_column:
        return

    values = pd.to_numeric(df[y_column], errors="coerce")
    if x_column:
        labels = df[x_column].fillna("Missing").astype(str)
        categories = labels.unique().tolist()
        box_data = []
        valid_categories = []
        empty_categories = []
        for category in categories:
            group_values = values[labels == category].dropna()
            if group_values.empty:
                empty_categories.append(category)
            else:
                box_data.append(group_values.to_numpy())
                valid_categories.append(category)

        if box_data:
            positions = [categories.index(category) + 1 for category in valid_categories]
            box_plot = axis.boxplot(
                box_data, positions=positions, patch_artist=True,
                widths=0.6
            )
            for patch, category in zip(box_plot["boxes"], valid_categories):
                patch.set_facecolor(color_map.get(str(category), CHART_COLORS["Blue"]))
        axis.set_xticks(range(1, len(categories) + 1))
        axis.set_xticklabels(categories)
        axis.set_xlim(0.5, max(len(categories), 1) + 0.5)
        for category in empty_categories:
            position = categories.index(category) + 1
            axis.annotate(
                "N/A", (position, 0), xycoords=("data", "axes fraction"),
                xytext=(0, 5), textcoords="offset points",
                ha="center", va="bottom", fontsize=9, color="#666666"
            )
        if len(categories) > 6:
            axis.tick_params(axis="x", rotation=45)
    else:
        available = values.dropna()
        if not available.empty:
            box_plot = axis.boxplot(
                [available.to_numpy()],
                tick_labels=[format_column_name(y_column)], patch_artist=True
            )
            box_plot["boxes"][0].set_facecolor(
                color_map.get(str(y_column), CHART_COLORS["Blue"])
            )
        else:
            axis.set_xticks([1])
            axis.set_xticklabels([format_column_name(y_column)])
            axis.text(0.5, 0.5, "N/A: no measurements", transform=axis.transAxes,
                      ha="center", va="center", color="#666666")
        missing_count = int(values.isna().sum())
        if missing_count:
            axis.text(0.99, 0.98, f"Missing values: {missing_count}",
                      transform=axis.transAxes, ha="right", va="top",
                      fontsize=8, color="#666666")