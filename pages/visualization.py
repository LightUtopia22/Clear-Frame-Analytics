"""
Visualization Page UI
"""
import streamlit as st
import matplotlib.pyplot as plt

from components.help_button import help_button
from components.logo import show_logo

from components.visualization import (
    CHART_COLORS,
    get_chart_types,
    get_color_names,
    get_chart_elements,
    create_default_color_map,
    update_element_color,
    generate_chart
)


def show_visualization_page():

    show_logo()

    help_button(
        "Visualization Help",
        """
        Review and customize the visualization 
        generated from your analysis. Then export
        your visualization when ready.
        """
    )

    # Visualization page styling
    st.markdown(
        """
        <style>

        /* Visualization title */
        .visualization-title {
            font-size: 60px;
            font-weight: 600;
            margin-bottom: 20px;
            text-align: center;
        }

        /* Back to Analysis button */
        .st-key-to_analysis button {
            width: 100px !important;
            min-width: 100px !important;

            background-color: #0099E6 !important;
            color: white !important;

            font-size: 16px !important;
            font-weight: 600 !important;

            padding: 8px 14px !important;

            border: 2px solid #0099E6 !important;
            border-radius: 8px !important;

            box-shadow: none !important;
        }

        .st-key-to_analysis button p {
            color: white !important;
            font-weight: 600 !important;
        }

        .st-key-to_analysis button:hover {
            background-color: #0088CC !important;
            border-color: #0088CC !important;
            color: white !important;
        }

        .st-key-to_analysis button:focus,
        .st-key-to_analysis button:active {
            color: white !important;
            box-shadow: none !important;
        }

        /* Export button */
        .st-key-export_button button {
            height: 45px !important;

            background-color: #D9D9D9 !important;
            color: #333333 !important;

            font-size: 22px !important;
            font-weight: 600 !important;

            border: 2px solid #C5C5C5 !important;
            border-radius: 8px !important;

            box-shadow: none !important;
        }

        .st-key-export_button button p {
            color: #333333 !important;
            font-weight: 600 !important;
        }

        .st-key-export_button button:hover {
            background-color: #CCCCCC !important;
            border-color: #B8B8B8 !important;
            color: #222222 !important;
        }

        .st-key-export_button button:focus,
        .st-key-export_button button:active {
            box-shadow: none !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # Space below logo
    st.markdown(
        "<div style='height: 100px;'></div>",
        unsafe_allow_html=True
    )

    # Visualization title
    st.markdown(
        '<div class="visualization-title">Visualization</div>',
        unsafe_allow_html=True
    )

    # Make sure a dataset exists
    if "dataset" not in st.session_state:

        st.warning(
            "Please upload and analyze a dataset first."
        )

        if st.button(
            "< Analysis",
            key="to_analysis"
        ):
            st.session_state.page = "analysis"
            st.rerun()

        st.stop()

    # Get dataset
    df = st.session_state["dataset"]

    # Get available options
    chart_types = get_chart_types()
    color_names = get_color_names()

    # Store selected chart type
    if "visualization_chart_type" not in st.session_state:
        st.session_state["visualization_chart_type"] = (
            chart_types[0]
        )

    current_chart_type = (
        st.session_state["visualization_chart_type"]
    )

    # Get chart elements
    chart_elements = get_chart_elements(
        df,
        current_chart_type
    )

    # Create initial chart colors
    if "visualization_color_map" not in st.session_state:

        st.session_state["visualization_color_map"] = (
            create_default_color_map(
                chart_elements,
                current_chart_type
            )
        )

    # Add colors for any new chart elements
    for element in chart_elements:

        element_name = str(element)

        if (
            element_name
            not in st.session_state["visualization_color_map"]
        ):

            if current_chart_type in [
                "Pie Chart",
                "Line Chart"
            ]:

                element_index = chart_elements.index(
                    element
                )

                temporary_map = (
                    create_default_color_map(
                        chart_elements,
                        current_chart_type
                    )
                )

                st.session_state[
                    "visualization_color_map"
                ][element_name] = temporary_map[
                    element_name
                ]

            else:

                st.session_state[
                    "visualization_color_map"
                ][element_name] = CHART_COLORS[
                    "Blue"
                ]

    # Store axis titles
    if "visualization_x_title" not in st.session_state:
        st.session_state["visualization_x_title"] = ""

    if "visualization_y_title" not in st.session_state:
        st.session_state["visualization_y_title"] = ""

    # Store previous chart element
    if "previous_chart_element" not in st.session_state:
        st.session_state["previous_chart_element"] = None

    # Generate chart
    figure = generate_chart(
        df,
        current_chart_type,
        st.session_state["visualization_color_map"],
        st.session_state["visualization_x_title"],
        st.session_state["visualization_y_title"]
    )

    # Display smaller centered chart
    chart_left, chart_center, chart_right = st.columns(
        [1, 5, 1.4]
    )

    with chart_center:

        if figure is not None:

            st.pyplot(
                figure,
                use_container_width=True
            )

            plt.close(figure)

        else:

            st.info(
                "A visualization could not be generated "
                "from the current dataset."
            )

    # Space before customization controls
    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    # Customization controls
    chart_column, element_column, color_column, x_column, y_column = (
        st.columns(
            [1.2, 1.2, 1.1, 1.4, 1.4]
        )
    )

    # Chart type
    with chart_column:

        selected_chart_type = st.selectbox(
            "Chart / Graph",
            chart_types,
            index=chart_types.index(
                current_chart_type
            ),
            key="chart_type_selector"
        )

    # Change chart type
    if selected_chart_type != current_chart_type:

        st.session_state[
            "visualization_chart_type"
        ] = selected_chart_type

        new_elements = get_chart_elements(
            df,
            selected_chart_type
        )

        st.session_state[
            "visualization_color_map"
        ] = create_default_color_map(
            new_elements,
            selected_chart_type
        )

        st.session_state[
            "previous_chart_element"
        ] = None

        if "chart_element_selector" in st.session_state:
            del st.session_state[
                "chart_element_selector"
            ]

        if "chart_color_selector" in st.session_state:
            del st.session_state[
                "chart_color_selector"
            ]

        st.rerun()

    # Refresh chart elements
    chart_elements = get_chart_elements(
        df,
        selected_chart_type
    )

    # Chart element options
    element_options = [
        "Select an element"
    ] + [
        str(element)
        for element in chart_elements
    ]

    # Chart element
    with element_column:

        selected_element = st.selectbox(
            "Chart Element",
            element_options,
            key="chart_element_selector"
        )

    # Reset color selection when element changes
    if (
        selected_element
        != st.session_state["previous_chart_element"]
    ):

        st.session_state[
            "previous_chart_element"
        ] = selected_element

        if "chart_color_selector" in st.session_state:
            st.session_state[
                "chart_color_selector"
            ] = "Select a color"

    # Color options
    color_options = [
        "Select a color"
    ] + color_names

    # Color
    with color_column:

        selected_color = st.selectbox(
            "Color",
            color_options,
            key="chart_color_selector"
        )

    # X-axis title
    with x_column:

        x_axis_title = st.text_input(
            "X-Axis Title:",
            value=st.session_state[
                "visualization_x_title"
            ],
            key="x_axis_title_input"
        )

    # Y-axis title
    with y_column:

        y_axis_title = st.text_input(
            "Y-Axis Title:",
            value=st.session_state[
                "visualization_y_title"
            ],
            key="y_axis_title_input"
        )

    # Apply color after element and color are selected
    if (
        selected_element != "Select an element"
        and selected_color != "Select a color"
    ):

        current_element_color = (
            st.session_state[
                "visualization_color_map"
            ].get(
                selected_element
            )
        )

        selected_hex = CHART_COLORS[
            selected_color
        ]

        if current_element_color != selected_hex:

            st.session_state[
                "visualization_color_map"
            ] = update_element_color(
                st.session_state[
                    "visualization_color_map"
                ],
                selected_element,
                selected_color
            )

            st.rerun()

    # Update X-axis title
    if (
        x_axis_title
        != st.session_state["visualization_x_title"]
    ):

        st.session_state[
            "visualization_x_title"
        ] = x_axis_title

        st.rerun()

    # Update Y-axis title
    if (
        y_axis_title
        != st.session_state["visualization_y_title"]
    ):

        st.session_state[
            "visualization_y_title"
        ] = y_axis_title

        st.rerun()

    # Space before Export
    st.markdown(
        "<div style='height: 25px;'></div>",
        unsafe_allow_html=True
    )

    # Center Export button
    export_left, export_center, export_right = st.columns(
        [4, 1.5, 4]
    )

    with export_center:

        if st.button(
            "Export",
            key="export_button",
            use_container_width=True
        ):

            # Export functionality will be added later
            pass

    # Space before back button
    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    # Back to Analysis
    if st.button(
        "< Analysis",
        key="to_analysis"
    ):

        # Keep the existing analysis and previews
        st.session_state.page = "analysis"

        st.rerun()