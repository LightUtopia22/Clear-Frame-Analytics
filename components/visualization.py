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

    color_map[str(selected_element)] = (
        CHART_COLORS[selected_color]
    )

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


def _create_bar_chart(
    df,
    axis,
    configuration,
    color_map
):
    """Create a bar chart."""

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]

    if x_column and y_column:

        chart_data = df[
            [x_column, y_column]
        ].dropna()

        if chart_data[x_column].duplicated().any():

            chart_data = (
                chart_data.groupby(
                    x_column,
                    dropna=False,
                    sort=False
                )[y_column]
                .mean()
                .reset_index()
            )

        colors = [
            color_map.get(
                str(element),
                CHART_COLORS["Blue"]
            )
            for element in chart_data[x_column]
        ]

        axis.bar(
            chart_data[x_column].astype(str),
            chart_data[y_column],
            color=colors
        )

        if len(chart_data) > 6:

            axis.tick_params(
                axis="x",
                rotation=45
            )

    elif y_column:

        color = color_map.get(
            str(y_column),
            CHART_COLORS["Blue"]
        )

        axis.bar(
            range(len(df)),
            df[y_column],
            color=color
        )


def _create_line_chart(
    df,
    axis,
    configuration,
    color_map
):
    """Create a line chart."""

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]

    if not y_column:
        return

    color = color_map.get(
        str(y_column),
        CHART_COLORS["Blue"]
    )

    if x_column:

        chart_data = df[
            [x_column, y_column]
        ].dropna().copy()

        axis.plot(
            chart_data[x_column],
            chart_data[y_column],
            color=color,
            marker="o"
        )

    else:

        axis.plot(
            df.index,
            df[y_column],
            color=color,
            marker="o"
        )


def _create_scatter_plot(
    df,
    axis,
    configuration,
    color_map
):
    """Create a scatter plot."""

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]

    if not y_column:
        return

    color = color_map.get(
        str(y_column),
        CHART_COLORS["Blue"]
    )

    if x_column:

        axis.scatter(
            df[x_column],
            df[y_column],
            color=color
        )

    else:

        axis.scatter(
            df.index,
            df[y_column],
            color=color
        )


def _create_histogram(
    df,
    axis,
    configuration,
    color_map
):
    """Create a histogram."""

    column = configuration["x_column"]

    if not column:
        return

    color = color_map.get(
        str(column),
        CHART_COLORS["Blue"]
    )

    axis.hist(
        df[column].dropna(),
        color=color,
        edgecolor="#808080",
        linewidth=0.7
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


def _create_box_plot(
    df,
    axis,
    configuration,
    color_map
):
    """Create a box plot."""

    x_column = configuration["x_column"]
    y_column = configuration["y_column"]

    if not y_column:
        return

    if x_column:

        categories = (
            df[x_column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        box_data = []
        valid_categories = []

        for category in categories:

            values = df.loc[
                df[x_column].astype(str) == category,
                y_column
            ].dropna()

            if not values.empty:

                box_data.append(values)
                valid_categories.append(category)

        if not box_data:
            return

        box_plot = axis.boxplot(
            box_data,
            tick_labels=valid_categories,
            patch_artist=True
        )

        for patch, category in zip(
            box_plot["boxes"],
            valid_categories
        ):

            patch.set_facecolor(
                color_map.get(
                    str(category),
                    CHART_COLORS["Blue"]
                )
            )

        if len(valid_categories) > 6:

            axis.tick_params(
                axis="x",
                rotation=45
            )

    else:

        box_plot = axis.boxplot(
            [df[y_column].dropna()],
            tick_labels=[
                format_column_name(y_column)
            ],
            patch_artist=True
        )

        box_plot["boxes"][0].set_facecolor(
            color_map.get(
                str(y_column),
                CHART_COLORS["Blue"]
            )
        )