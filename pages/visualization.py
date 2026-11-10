"""
Visualization Page UI
"""

import streamlit as st
import matplotlib.pyplot as plt
import re

from components.help_button import help_button
from components.logo import show_logo

from components.export import (
    export_chart,
    ExportError
)

from components.visualization import (
    CHART_COLORS,
    get_chart_types,
    get_color_names,
    get_chart_elements,
    get_default_titles,
    recommend_chart_type,
    create_default_color_map,
    update_element_color,
    generate_chart
)


def show_visualization_page():

    show_logo()

    # Export Component Code
    if "show_export_options" not in st.session_state:
        st.session_state["show_export_options"] = False
    # End of Export Component Code

    help_button(
        "Visualization Help",
        """
        1. Review the requested or automatically selected visualization
        generated from your analysis request. You may export after this step if you would like. \n\n
        2. Customize your chart's titles or element colors if you want. To change a color you must first select an element,
         or all elements, then choose a color from the dropdown menu. \n\n
        3. Once you're done reviewing and/or customizing your chart, select the 'Export' button in the middle of the page.
         Select whether you want your chart as a PDF or a PNG file from the dropdown menu. The option defaults to a PDF. \n\n
        4. You can optionally type in the name of your file, below the export format option, to change the name of your export file. \n\n
        5. Select the 'Download' button once you have selected your file format and optionally changed the name of the file. \n\n
        You can go back to the analysis page by selecting the '< Analysis' button at the bottom of your page. 
        You can also select the logo to go back to the Home page. However, if you select the logo, your uploaded dataset will not be saved or 
        waiting in the Home page. \n\n
        To go back to the Home page with your dataset still there, please hit the '< Analysis' button on the Visualization page to go to the Analysis page, 
        then select the '< Home' button on the Analysis page to go to the Home page. Your dataset will be there waiting.
        """
    )

    # Visualization page styling
    st.markdown(
        """
        <style>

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

        /* Export button */
        .st-key-export_button button {
            height: 45px !important;

            background-color: #FFFFFF !important;
            color: #333333 !important;

            font-size: 22px !important;
            font-weight: 600 !important;

            border: 2px solid #D9D9D9 !important;
            border-radius: 8px !important;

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

    # Make sure an analyzed dataset exists
    if (
        "analyzed_dataset" not in st.session_state
        or st.session_state["analyzed_dataset"] is None
    ):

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

    # Use analyzed dataset
    df = st.session_state["analyzed_dataset"]

    # Get analysis plan
    analysis_plan = st.session_state.get(
        "analysis_plan"
    )

    # Get confirmed semantic data types
    confirmed_types = st.session_state.get(
        "confirmed_data_types",
        {}
    )

    # Get available options
    chart_types = get_chart_types()
    color_names = get_color_names()

    # Get recommended chart
    recommended_chart = recommend_chart_type(
        df,
        analysis_plan,
        confirmed_types
    )

    # Store selected chart type
    if "visualization_chart_type" not in st.session_state:

        st.session_state[
            "visualization_chart_type"
        ] = recommended_chart

    current_chart_type = st.session_state[
        "visualization_chart_type"
    ]

    # Get default titles
    default_chart_title, default_x_title, default_y_title = (
        get_default_titles(
            df,
            current_chart_type,
            confirmed_types,
            analysis_plan
        )
    )

    # Store titles
    if "visualization_chart_title" not in st.session_state:

        st.session_state[
            "visualization_chart_title"
        ] = default_chart_title

    if "visualization_x_title" not in st.session_state:

        st.session_state[
            "visualization_x_title"
        ] = default_x_title

    if "visualization_y_title" not in st.session_state:

        st.session_state[
            "visualization_y_title"
        ] = default_y_title

    # Initialize title inputs
    if "chart_title_input" not in st.session_state:

        st.session_state[
            "chart_title_input"
        ] = st.session_state[
            "visualization_chart_title"
        ]

    if "x_axis_title_input" not in st.session_state:

        st.session_state[
            "x_axis_title_input"
        ] = st.session_state[
            "visualization_x_title"
        ]

    if "y_axis_title_input" not in st.session_state:

        st.session_state[
            "y_axis_title_input"
        ] = st.session_state[
            "visualization_y_title"
        ]

    # Get chart elements
    chart_elements = get_chart_elements(
        df,
        current_chart_type,
        confirmed_types,
        analysis_plan
    )

    # Create initial colors
    if "visualization_color_map" not in st.session_state:

        st.session_state[
            "visualization_color_map"
        ] = create_default_color_map(
            chart_elements,
            current_chart_type
        )

    # Add missing chart colors
    for element in chart_elements:

        element_name = str(element)

        if (
            element_name
            not in st.session_state[
                "visualization_color_map"
            ]
        ):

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

    # Store previous chart element
    if "previous_chart_element" not in st.session_state:

        st.session_state[
            "previous_chart_element"
        ] = None

    # Generate chart
    figure = generate_chart(
        df,
        current_chart_type,
        st.session_state[
            "visualization_color_map"
        ],
        st.session_state[
            "visualization_chart_title"
        ],
        st.session_state[
            "visualization_x_title"
        ],
        st.session_state[
            "visualization_y_title"
        ],
        confirmed_types,
        analysis_plan
    )

    # Display centered chart
    chart_left, chart_center, chart_right = st.columns(
        [1, 5, 1.4]
    )

    with chart_center:

        if figure is not None:

            st.pyplot(
                figure,
                use_container_width=True
            )

            # Keep figure available for the Export control below.

        else:

            st.info(
                "A visualization could not be generated "
                "from the current analyzed dataset."
            )

    # Space before controls
    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    # Main controls
    chart_column, element_column, color_column = (
        st.columns(
            [1.2, 1.2, 1.1]
        )
    )

    # Create display names for chart dropdown
    chart_display_options = []

    for chart_type in chart_types:

        if chart_type == recommended_chart:

            chart_display_options.append(
                f"{chart_type} (Recommended)"
            )

        else:

            chart_display_options.append(
                chart_type
            )

    # Current dropdown value
    if current_chart_type == recommended_chart:

        current_display_value = (
            f"{current_chart_type} (Recommended)"
        )

    else:

        current_display_value = current_chart_type

    # Chart type
    with chart_column:

        selected_chart_display = st.selectbox(
            "Chart / Graph",
            chart_display_options,
            index=chart_display_options.index(
                current_display_value
            ),
            key="chart_type_selector"
        )

    # Remove recommended label
    selected_chart_type = (
        selected_chart_display.replace(
            " (Recommended)",
            ""
        )
    )

    # Change chart type
    if selected_chart_type != current_chart_type:

        st.session_state[
            "visualization_chart_type"
        ] = selected_chart_type

        new_elements = get_chart_elements(
            df,
            selected_chart_type,
            confirmed_types,
            analysis_plan
        )

        st.session_state[
            "visualization_color_map"
        ] = create_default_color_map(
            new_elements,
            selected_chart_type
        )

        new_chart_title, new_x_title, new_y_title = (
            get_default_titles(
                df,
                selected_chart_type,
                confirmed_types,
                analysis_plan
            )
        )

        st.session_state[
            "visualization_chart_title"
        ] = new_chart_title

        st.session_state[
            "visualization_x_title"
        ] = new_x_title

        st.session_state[
            "visualization_y_title"
        ] = new_y_title

        st.session_state[
            "chart_title_input"
        ] = new_chart_title

        st.session_state[
            "x_axis_title_input"
        ] = new_x_title

        st.session_state[
            "y_axis_title_input"
        ] = new_y_title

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
        selected_chart_type,
        confirmed_types,
        analysis_plan
    )

    # Chart element options
    element_options = [
        "Select an element",
        "All Elements"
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

    # Reset color when element changes
    if (
        selected_element
        != st.session_state[
            "previous_chart_element"
        ]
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

    # Title controls
    if selected_chart_type == "Pie Chart":

        title_column = st.columns(
            [1, 2, 1]
        )[1]

        with title_column:

            chart_title = st.text_input(
                "Chart Title:",
                key="chart_title_input"
            )

        x_axis_title = ""
        y_axis_title = ""

    else:

        title_column, x_column, y_column = st.columns(
            [1.4, 1.4, 1.4]
        )

        # Chart title
        with title_column:

            chart_title = st.text_input(
                "Chart Title:",
                key="chart_title_input"
            )

        # X-axis title
        with x_column:

            x_axis_title = st.text_input(
                "X-Axis Title:",
                key="x_axis_title_input"
            )

        # Y-axis title
        with y_column:

            y_axis_title = st.text_input(
                "Y-Axis Title:",
                key="y_axis_title_input"
            )

    # Apply selected color
    if (
        selected_element != "Select an element"
        and selected_color != "Select a color"
    ):

        if selected_element == "All Elements":
            current_element_color = (
                set(st.session_state["visualization_color_map"].values())
            )
        else:
            current_element_color = st.session_state[
                "visualization_color_map"
            ].get(selected_element)

        selected_hex = CHART_COLORS[
            selected_color
        ]

        if (
            (selected_element == "All Elements" and current_element_color != {selected_hex})
            or (selected_element != "All Elements" and current_element_color != selected_hex)
        ):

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

    # Update chart title
    if (
        chart_title
        != st.session_state[
            "visualization_chart_title"
        ]
    ):

        st.session_state[
            "visualization_chart_title"
        ] = chart_title

        st.rerun()

    # Update axis titles
    if selected_chart_type != "Pie Chart":

        if (
            x_axis_title
            != st.session_state[
                "visualization_x_title"
            ]
        ):

            st.session_state[
                "visualization_x_title"
            ] = x_axis_title

            st.rerun()

        if (
            y_axis_title
            != st.session_state[
                "visualization_y_title"
            ]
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
    _, export_center, _ = st.columns(
        [4, 1.5, 4]
    )

    with export_center:

        if st.button(
            "Export",
            key="export_button",
            use_container_width=True
        ):

            st.session_state["show_export_options"] = (
                not st.session_state.get(
                    "show_export_options", False
                )
            )

    # Export options
    if st.session_state.get("show_export_options", False):

        st.subheader("Export Visualization")

        # Select file format
        export_format = st.selectbox(
            "Select Export Format",
            ["PDF", "PNG"],
            key="export_format"
        )

        # User enters filename BEFORE downloading
        custom_filename = st.text_input(
            "Enter File Name",
            value="CFA_Visualization",
            placeholder="Enter a filename",
            key="custom_export_filename"
        )

        # Remove unsupported filename characters
        import re

        safe_filename = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]',
            "_",
            custom_filename
        ).strip().rstrip(".")

        # Remove an extension if the user typed one
        if safe_filename.lower().endswith((".pdf", ".png")):
            safe_filename = safe_filename.rsplit(".", 1)[0]

        if not safe_filename:

            st.warning(
                "Please enter a filename before downloading."
            )

        else:

            # Use the filename entered by the user
            file_extension = export_format.lower()

            final_filename = (
                f"{safe_filename}.{file_extension}"
            )

            if export_format == "PDF":
                mime_type = "application/pdf"
            else:
                mime_type = "image/png"

            try:

                exported_file = export_chart(
                    figure,
                    export_format
                )

                # Download with the CUSTOM filename
                st.download_button(
                    label=f"Download {export_format}",
                    data=exported_file,
                    file_name=final_filename,
                    mime=mime_type,
                    key="download_visualization",
                    use_container_width=False
                )

            except ExportError as error:

                st.error(str(error))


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

        st.session_state.page = "analysis"

        st.rerun()