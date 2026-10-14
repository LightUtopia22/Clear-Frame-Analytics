"""
Visualization Component
Handles chart generation, chart element selection,
color customization, and axis title customization.
"""
import matplotlib.pyplot as plt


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
    """Return the available chart types."""

    return CHART_TYPES


def get_color_names():
    """Return the available chart colors."""

    return list(CHART_COLORS.keys())


def get_numeric_columns(df):
    """Return numeric columns from the dataset."""

    return df.select_dtypes(
        include="number"
    ).columns.tolist()


def get_chart_elements(df, chart_type):
    """
    Return the elements that can be individually
    customized for the selected chart type.
    """

    numeric_columns = get_numeric_columns(df)

    if not numeric_columns:
        return []

    if chart_type == "Pie Chart":
        category_column = df.columns[0]

        return (
            df[category_column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

    if chart_type == "Bar Chart":
        category_column = df.columns[0]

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
        "Histogram",
        "Box Plot"
    ]:
        return numeric_columns

    return []


def create_default_color_map(
    elements,
    chart_type=None
):
    """
    Create the initial color assignment for
    each customizable chart element.
    """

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
    """
    Change the color of one selected chart element.
    """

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
    x_axis_title="",
    y_axis_title=""
):
    """
    Generate the selected chart using the
    current customization settings.
    """

    numeric_columns = get_numeric_columns(df)

    if not numeric_columns:
        return None

    figure, axis = plt.subplots(
        figsize=(7, 3.8)
    )

    if chart_type == "Bar Chart":
        _create_bar_chart(
            df,
            axis,
            numeric_columns,
            color_map
        )

    elif chart_type == "Line Chart":
        _create_line_chart(
            df,
            axis,
            numeric_columns,
            color_map
        )

    elif chart_type == "Scatter Plot":
        _create_scatter_plot(
            df,
            axis,
            numeric_columns,
            color_map
        )

    elif chart_type == "Histogram":
        _create_histogram(
            df,
            axis,
            numeric_columns,
            color_map
        )

    elif chart_type == "Pie Chart":
        _create_pie_chart(
            df,
            axis,
            numeric_columns,
            color_map
        )

    elif chart_type == "Box Plot":
        _create_box_plot(
            df,
            axis,
            numeric_columns,
            color_map
        )

    if chart_type != "Pie Chart":

        if x_axis_title:
            axis.set_xlabel(x_axis_title)

        if y_axis_title:
            axis.set_ylabel(y_axis_title)

    figure.tight_layout()

    return figure


def _create_bar_chart(
    df,
    axis,
    numeric_columns,
    color_map
):
    """Create a bar chart."""

    category_column = df.columns[0]
    numeric_column = numeric_columns[0]

    chart_data = (
        df.groupby(category_column)[numeric_column]
        .mean()
    )

    colors = [
        color_map.get(
            str(element),
            CHART_COLORS["Blue"]
        )
        for element in chart_data.index
    ]

    axis.bar(
        chart_data.index.astype(str),
        chart_data.values,
        color=colors
    )

    axis.set_xlabel(str(category_column))
    axis.set_ylabel(str(numeric_column))

    axis.tick_params(
        axis="x",
        rotation=45
    )


def _create_line_chart(
    df,
    axis,
    numeric_columns,
    color_map
):
    """Create a line chart."""

    for index, column in enumerate(numeric_columns):

        color = color_map.get(
            str(column),
            DEFAULT_CHART_COLORS[
                index % len(DEFAULT_CHART_COLORS)
            ]
        )

        axis.plot(
            df.index,
            df[column],
            label=str(column),
            color=color
        )

    if len(numeric_columns) > 1:
        axis.legend()


def _create_scatter_plot(
    df,
    axis,
    numeric_columns,
    color_map
):
    """Create a scatter plot."""

    if len(numeric_columns) >= 2:

        x_column = numeric_columns[0]
        y_column = numeric_columns[1]

        color = color_map.get(
            str(y_column),
            CHART_COLORS["Blue"]
        )

        axis.scatter(
            df[x_column],
            df[y_column],
            color=color
        )

        axis.set_xlabel(str(x_column))
        axis.set_ylabel(str(y_column))

    else:

        column = numeric_columns[0]

        color = color_map.get(
            str(column),
            CHART_COLORS["Blue"]
        )

        axis.scatter(
            df.index,
            df[column],
            color=color
        )

        axis.set_ylabel(str(column))


def _create_histogram(
    df,
    axis,
    numeric_columns,
    color_map
):
    """Create a histogram."""

    for column in numeric_columns:

        color = color_map.get(
            str(column),
            CHART_COLORS["Blue"]
        )

        axis.hist(
            df[column].dropna(),
            alpha=0.7,
            label=str(column),
            color=color,
            edgecolor="#808080",
            linewidth=0.7
        )

    if len(numeric_columns) > 1:
        axis.legend()


def _create_pie_chart(
    df,
    axis,
    numeric_columns,
    color_map
):
    """Create a pie chart."""

    category_column = df.columns[0]
    numeric_column = numeric_columns[0]

    chart_data = (
        df.groupby(category_column)[numeric_column]
        .sum()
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
        labels=chart_data.index.astype(str),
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
    numeric_columns,
    color_map
):
    """Create a box plot."""

    box_data = [
        df[column].dropna()
        for column in numeric_columns
    ]

    box_plot = axis.boxplot(
        box_data,
        tick_labels=numeric_columns,
        patch_artist=True
    )

    for patch, column in zip(
        box_plot["boxes"],
        numeric_columns
    ):

        patch.set_facecolor(
            color_map.get(
                str(column),
                CHART_COLORS["Blue"]
            )
        )