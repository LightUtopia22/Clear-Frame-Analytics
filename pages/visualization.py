'''
Visualization Page UI
'''
'''
Visualization Page UI
'''

import streamlit as st
import matplotlib.pyplot as plt

from components.help_button import help_button
from components.logo import show_logo


def show_visualization_page():

    show_logo()

    help_button(
        "Visualization Help",
        """
        Review and customize the visualization generated from your analysis.
        """
    )

    # =========================================================
    # VISUALIZATION PAGE STYLING
    # =========================================================

    st.markdown(
        """
        <style>

        /* Visualization title */
        .visualization-title {
            font-size: 40px;
            font-weight: 600;
            margin-bottom: 12px;
        }


        /* =================================================== */
        /* VISUALIZATION AREA                                  */
        /* =================================================== */

        .visualization-space {
            height: 20px;
        }


        /* =================================================== */
        /* CONTROL LABELS                                      */
        /* =================================================== */

        .control-label {
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 6px;
        }


        /* =================================================== */
        /* BACK TO ANALYSIS BUTTON                             */
        /* =================================================== */

        .st-key-to_analysis button {
            width: 120px !important;
            min-width: 120px !important;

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


        /* =================================================== */
        /* EXPORT BUTTON                                       */
        /* =================================================== */

        .st-key-export_button {
            display: flex;
            justify-content: center;
            width: 100%;
        }

        .st-key-export_button button {
            width: 180px !important;
            min-width: 180px !important;

            height: 52px !important;

            background-color: #D9D9D9 !important;
            color: #333333 !important;

            font-size: 18px !important;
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


    # =========================================================
    # SPACING BELOW LOGO
    # =========================================================

    st.markdown(
        "<div style='height: 100px;'></div>",
        unsafe_allow_html=True
    )


    # =========================================================
    # PAGE TITLE
    # =========================================================

    st.markdown(
        '<div class="visualization-title">Visualization</div>',
        unsafe_allow_html=True
    )


    # =========================================================
    # VERIFY ANALYSIS EXISTS
    # =========================================================

    if "dataset" not in st.session_state:

        st.warning(
            "Please upload and analyze a dataset before "
            "viewing the Visualization Page."
        )

        if st.button("< Analysis", key="to_analysis"):
            st.session_state.page = "analysis"
            st.rerun()

        st.stop()


    # Get dataset
    df = st.session_state["dataset"]


    # =========================================================
    # VISUALIZATION
    # =========================================================

    st.markdown(
        '<div class="visualization-space"></div>',
        unsafe_allow_html=True
    )

    # ---------------------------------------------------------
    # Temporary visualization
    # This will later be replaced by the actual visualization
    # generated from the user's analysis.
    # ---------------------------------------------------------

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        figure, axis = plt.subplots(
            figsize=(10, 4.5)
        )

        # Temporary chart using first numeric column
        df[numeric_columns[0]].plot(
            kind="line",
            ax=axis
        )

        axis.set_title(
            f"{numeric_columns[0]} Visualization"
        )

        axis.set_xlabel("X-Axis")
        axis.set_ylabel(numeric_columns[0])

        figure.tight_layout()

        st.pyplot(
            figure,
            use_container_width=True
        )

        plt.close(figure)

    else:

        st.info(
            "The generated visualization will appear here."
        )


    # =========================================================
    # VISUALIZATION OPTIONS
    # =========================================================

    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    # One row containing all customization controls
    chart_column, color_column, x_column, y_column = st.columns(
        [1.2, 1.2, 1.5, 1.5]
    )


    # ---------------------------------------------------------
    # CHART TYPE
    # ---------------------------------------------------------

    with chart_column:

        chart_type = st.selectbox(
            "Chart / Graph",
            [
                "Bar Chart",
                "Line Chart",
                "Scatter Plot",
                "Histogram",
                "Pie Chart",
                "Box Plot"
            ],
            key="chart_type"
        )


    # ---------------------------------------------------------
    # COLOR PALETTE
    # ---------------------------------------------------------

    with color_column:

        color_palette = st.selectbox(
            "Color Palette",
            [
                "Blue",
                "Green",
                "Warm",
                "Purple"
            ],
            key="color_palette"
        )


    # ---------------------------------------------------------
    # X-AXIS TITLE
    # ---------------------------------------------------------

    with x_column:

        x_axis_title = st.text_input(
            "X-Axis Title:",
            key="x_axis_title"
        )


    # ---------------------------------------------------------
    # Y-AXIS TITLE
    # ---------------------------------------------------------

    with y_column:

        y_axis_title = st.text_input(
            "Y-Axis Title:",
            key="y_axis_title"
        )


    # =========================================================
    # EXPORT BUTTON
    # =========================================================

    st.markdown(
        "<div style='height: 25px;'></div>",
        unsafe_allow_html=True
    )

    if st.button(
        "Export",
        key="export_button"
    ):

        # Export functionality will be implemented later
        pass


    # =========================================================
    # BACK TO ANALYSIS
    # =========================================================

    st.markdown(
        "<div style='height: 20px;'></div>",
        unsafe_allow_html=True
    )

    if st.button(
        "< Analysis",
        key="to_analysis"
    ):

        # Only change pages.
        # Do NOT reset analysis_complete.
        st.session_state.page = "analysis"

        st.rerun()