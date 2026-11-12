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

    if "show_export_options" not in st.session_state:
        st.session_state["show_export_options"] = False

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

    st.markdown(
        "<div style='height: 100px;'></div>",
        unsafe_allow_html=True
    )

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

    df = st.session_state["analyzed_dataset"]

    analysis_plan = st.session_state.get(
        "analysis_plan"
    )

    confirmed_types = st.session_state.get(
        "confirmed_data_types",
        {}
    )

    chart_types = get_chart_types()
    color_names = get_color_names()

    recommended_chart = recommend_chart_type(
        df,
        analysis_plan,
        confirmed_types
    )

    if "visualization_chart_type" not in st.session_state:

        st.session_state[
            "visualization_chart_type"
        ] = recommended_chart

    current_chart_type = st.session_state[
        "visualization_chart_type"
    ]

    default_chart_title, default_x_title, default_y_title = (
        get_default_titles(
            df,
            current_chart_type,
            confirmed_types,
            analysis_plan
        )
    )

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

    chart_elements = get_chart_elements(
        df,
        current_chart_type,
        confirmed_types,
        analysis_plan
    )

    if "visualization_color_map" not in st.session_state:

        st.session_state[
            "visualization_color_map"
        ] = create_default_color_map(
            chart_elements,
            current_chart_type
        )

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

    if "previous_chart_element" not in st.session_state:

        st.session_state[
            "previous_chart_element"
        ] = None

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

    chart_left, chart_center, chart_right = st.columns(
        [1, 5, 1.4]
    )

    with chart_center:

        if figure is not None:

            st.pyplot(
                figure,
                use_container_width=True
            )

        else:

            st.info(
                "A visualization could not be generated "
                "from the current analyzed dataset."
            )

    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    chart_column, element_column, color_column = (
        st.columns(
            [1.2, 1.2, 1.1]
        )
    )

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

    if current_chart_type == recommended_chart:

        current_display_value = (
            f"{current_chart_type} (Recommended)"
        )

    else:

        current_display_value = current_chart_type

    with chart_column:

        selected_chart_display = st.selectbox(
            "Chart / Graph",
            chart_display_options,
            index=chart_display_options.index(
                current_display_value
            ),
            key="chart_type_selector"
        )

    selected_chart_type = (
        selected_chart_display.replace(
            " (Recommended)",
            ""
        )
    )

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

    chart_elements = get_chart_elements(
        df,
        selected_chart_type,
        confirmed_types,
        analysis_plan
    )

    element_options = [
        "Select an element",
        "All Elements"
    ] + [
        str(element)
        for element in chart_elements
    ]

    with element_column:

        selected_element = st.selectbox(
            "Chart Element",
            element_options,
            key="chart_element_selector"
        )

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

    color_options = [
        "Select a color"
    ] + color_names

    with color_column:

        selected_color = st.selectbox(
            "Color",
            color_options,
            key="chart_color_selector"
        )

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

        with title_column:

            chart_title = st.text_input(
                "Chart Title:",
                key="chart_title_input"
            )

        with x_column:

            x_axis_title = st.text_input(
                "X-Axis Title:",
                key="x_axis_title_input"
            )

        with y_column:

            y_axis_title = st.text_input(
                "Y-Axis Title:",
                key="y_axis_title_input"
            )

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

    st.markdown(
        "<div style='height: 25px;'></div>",
        unsafe_allow_html=True
    )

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

        # Select export format
        export_format = st.selectbox(
            "Select Export Format",
            ["PDF", "PNG"],
            key="export_format"
        )

        # Store the filename independently of the widget
        if "saved_export_filename" not in st.session_state:
            st.session_state["saved_export_filename"] = (
                "CFA_Visualization"
            )

        # Restore the filename when the widget is recreated
        if "custom_export_filename" not in st.session_state:
            st.session_state["custom_export_filename"] = (
                st.session_state["saved_export_filename"]
            )

        def save_export_filename():
            st.session_state["saved_export_filename"] = (
                st.session_state["custom_export_filename"]
            )

        # Filename input
        custom_filename = st.text_input(
            "Enter File Name",
            placeholder="Enter a filename",
            key="custom_export_filename",
            on_change=save_export_filename
        )

        # Remove characters invalid in Windows filenames
        safe_filename = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]',
            "_",
            custom_filename
        ).strip().rstrip(".")

        # Remove any existing PNG/PDF extension
        if safe_filename.lower().endswith((".pdf", ".png")):
            safe_filename = safe_filename.rsplit(".", 1)[0]

        if not safe_filename:

            st.warning(
                "Please enter a filename before downloading."
            )

        elif figure is None:

            st.warning(
                "There is no chart available to export."
            )

        else:

            file_extension = export_format.lower()

            final_filename = (
                f"{safe_filename}.{file_extension}"
            )

            mime_type = (
                "application/pdf"
                if export_format == "PDF"
                else "image/png"
            )

            try:

                exported_file = export_chart(
                    figure,
                    file_extension
                )

                # Display the exact filename being requested
                st.caption(
                    f"Download filename: {final_filename}"
                )

                # Recreate the download button whenever
                # the filename or format changes
                st.download_button(
                    label=f"Download {export_format}",
                    data=exported_file,
                    file_name=final_filename,
                    mime=mime_type,
                    key=(
                        "download_visualization_"
                        f"{final_filename}"
                    ),
                    use_container_width=False,
                    on_click="ignore"
                )

            except ExportError as error:

                st.error(str(error))


    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    if st.button(
        "< Analysis",
        key="to_analysis"
    ):

        st.session_state.page = "analysis"

        st.rerun()