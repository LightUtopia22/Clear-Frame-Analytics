
"""
Clear Frame Analytics - Analysis Page

Accepts analysis requests, displays results, allows users
to inspect generated analysis plans, and navigate between
the Home and Visualization pages.
"""

import pandas as pd
import streamlit as st

from components.help_button import help_button
from components.logo import show_logo

from components.ai_analysis import (
    analyze_dataset,
    AnalysisError
)


# ============================================================
# Reset visualization state
# ============================================================

def reset_visualization_state():
    """
    Reset visualization settings when a new analysis
    result is generated or the user returns Home.
    """

    visualization_keys = [
        # Original visualization session keys
        "visualization_chart_type",
        "visualization_color_map",
        "visualization_chart_title",
        "visualization_x_title",
        "visualization_y_title",
        "previous_chart_element",
        "chart_type_selector",
        "chart_element_selector",
        "chart_color_selector",
        "chart_title_input",
        "x_axis_title_input",
        "y_axis_title_input",

        # Additional visualization session keys
        "visualization_complete",
        "visualization_config",
        "visualization_figure",
        "visualization_chart",
        "visualization_data",
        "generated_chart",
        "generated_figure",
        "chart_type",
        "chart_title",
        "chart_x",
        "chart_y",
        "chart_color",
        "chart_columns"
    ]

    for key in visualization_keys:
        st.session_state.pop(key, None)


# ============================================================
# Reset analysis state
# ============================================================

def reset_analysis_state():
    """
    Clear analysis results and generated plans.
    """

    st.session_state["analysis_complete"] = False
    st.session_state["analyzed_dataset"] = None
    st.session_state["analysis_plan"] = None

    st.session_state.pop(
        "debug_analysis_plan",
        None
    )


# ============================================================
# Analysis page
# ============================================================

def show_analysis_page():

    # --------------------------------------------------------
    # Logo
    # --------------------------------------------------------

    show_logo()

    # --------------------------------------------------------
    # Help button
    # --------------------------------------------------------

    help_button(
        "Analysis Help",
        "Enter your analysis request in the text box. "
        "Your analyzed dataset will appear below, along "
        "with your formatted dataset. You can also expand "
        "the Generated Analysis Plan section to view the "
        "operations selected for your request."
    )

    # --------------------------------------------------------
    # Analysis page styling
    # --------------------------------------------------------

    st.markdown(
        """
        <style>

        /* Make Analysis Request label larger */
        [data-testid="stTextArea"] label p {
            font-size: 20px;
            font-weight: 600;
        }

        /* Back to Home button */
        .st-key-to_home button {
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

        .st-key-to_home button p {
            color: white !important;
            font-weight: 600 !important;
        }

        .st-key-to_home button:hover {
            background-color: #0088CC !important;
            border-color: #0088CC !important;
            color: white !important;
        }

        .st-key-to_home button:focus,
        .st-key-to_home button:active {
            color: white !important;
            box-shadow: none !important;
        }

        /* Analyze button */
        .st-key-analyze_button {
            display: flex;
            justify-content: flex-end;
            width: 100%;
        }

        .st-key-analyze_button button {
            background-color: #FFFFFF !important;
            color: #333333 !important;

            font-size: 16px !important;
            font-weight: 600 !important;

            padding: 8px 14px !important;

            border: 2px solid #CCCCCC !important;
            border-radius: 8px !important;

            box-shadow: none !important;
        }

        .st-key-analyze_button button p {
            color: #333333 !important;
            font-weight: 600 !important;
        }

        .st-key-analyze_button button:hover {
            background-color: #F0F0F0 !important;
            border-color: #AAAAAA !important;
            color: #333333 !important;
        }

        /* To Visualization button */
        .st-key-to_visualization {
            display: flex;
            justify-content: flex-end;
            width: 100%;
        }

        .st-key-to_visualization button {
            width: 150px !important;
            min-width: 150px !important;

            background-color: #0099E6 !important;
            color: white !important;

            font-size: 16px !important;
            font-weight: 600 !important;

            padding: 8px 14px !important;

            border: 2px solid #0099E6 !important;
            border-radius: 8px !important;

            box-shadow: none !important;
        }

        .st-key-to_visualization button p {
            color: white !important;
            font-weight: 600 !important;
        }

        .st-key-to_visualization button:hover {
            background-color: #0088CC !important;
            border-color: #0088CC !important;
            color: white !important;
        }

        .st-key-to_visualization button:focus,
        .st-key-to_visualization button:active {
            color: white !important;
            box-shadow: none !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # Spacing below logo
    # --------------------------------------------------------

    st.markdown(
        "<div style='height: 100px;'></div>",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # Initialize analysis state
    # --------------------------------------------------------

    if "analysis_complete" not in st.session_state:
        st.session_state["analysis_complete"] = False

    if "analyzed_dataset" not in st.session_state:
        st.session_state["analyzed_dataset"] = None

    if "analysis_plan" not in st.session_state:
        st.session_state["analysis_plan"] = None

    # --------------------------------------------------------
    # Validate formatted dataset
    # --------------------------------------------------------

    df = st.session_state.get("formatted_dataset")

    if not isinstance(df, pd.DataFrame):

        st.warning(
            "Please upload and format a dataset "
            "on the Home Page."
        )

        if st.button(
            "< Home",
            key="to_home"
        ):

            reset_analysis_state()
            reset_visualization_state()

            st.session_state.page = "home"

            st.rerun()

        return

    # --------------------------------------------------------
    # Analysis request input
    # --------------------------------------------------------

    analysis_request = st.text_area(
        "Enter your analysis request here",
        placeholder=(
            "Example: Show me the sales of each person "
            "who works in the electronics department."
        ),
        height=170,
        key="analysis_request_input"
    )

    # --------------------------------------------------------
    # Analyze button
    # --------------------------------------------------------

    analyze_space, analyze_column = st.columns(
        [18, 1]
    )

    with analyze_column:

        analyze_button = st.button(
            "Analyze",
            key="analyze_button"
        )

    # --------------------------------------------------------
    # Execute analysis
    # --------------------------------------------------------

    if analyze_button:

        # Clear previous results before a new analysis.
        reset_analysis_state()

        if not analysis_request.strip():

            st.warning(
                "Please enter an analysis request."
            )

        else:

            try:

                with st.spinner(
                    "Analyzing dataset..."
                ):

                    analyzed_df, plan = analyze_dataset(
                        analysis_request,
                        df
                    )

                # Save analyzed dataset.
                st.session_state[
                    "analyzed_dataset"
                ] = analyzed_df

                # Save structured analysis plan.
                st.session_state[
                    "analysis_plan"
                ] = plan.model_dump(
                    mode="json"
                )

                # Reset old visualization settings.
                reset_visualization_state()

                # Mark analysis as completed.
                st.session_state[
                    "analysis_complete"
                ] = True

                # Display appropriate result message.
                if analyzed_df.empty:

                    st.warning(
                        "The analysis completed, but no "
                        "records matched the requested "
                        "conditions. Check the filter "
                        "values or try rewording your request."
                    )

                else:

                    st.success(
                        "Analysis completed successfully."
                    )

            except AnalysisError as error:

                st.session_state[
                    "analysis_complete"
                ] = False

                st.session_state[
                    "analyzed_dataset"
                ] = None

                st.session_state[
                    "analysis_plan"
                ] = None

                st.error(
                    str(error)
                )

            except Exception as error:

                st.session_state[
                    "analysis_complete"
                ] = False

                st.session_state[
                    "analyzed_dataset"
                ] = None

                st.session_state[
                    "analysis_plan"
                ] = None

                st.error(
                    "An unexpected error occurred "
                    "during analysis."
                )

                print(
                    f"Unexpected analysis error: {error}"
                )

    # --------------------------------------------------------
    # Generated analysis plan
    # --------------------------------------------------------

    debug_plan = st.session_state.get(
        "debug_analysis_plan"
    )

    if debug_plan is not None:

        with st.expander(
            "Generated Analysis Plan",
            expanded=False
        ):

            st.write(
                "These operations were generated from "
                "your analysis request. They are executed "
                "in the order shown."
            )

            st.json(
                debug_plan
            )

    # --------------------------------------------------------
    # Analysis results
    # --------------------------------------------------------

    if st.session_state["analysis_complete"]:

        analyzed_df = st.session_state.get(
            "analyzed_dataset"
        )

        if isinstance(analyzed_df, pd.DataFrame):

            # ----------------------------------------------
            # Analyzed dataset preview
            # ----------------------------------------------

            st.subheader(
                "Analyzed Dataset Preview"
            )

            if analyzed_df.empty:

                st.info(
                    "No records matched the analysis request."
                )

            else:

                st.dataframe(
                    analyzed_df,
                    use_container_width=True,
                    hide_index=True,
                    height=385
                )

            st.caption(
                f"Rows: {len(analyzed_df)} | "
                f"Columns: {len(analyzed_df.columns)}"
            )

            # ----------------------------------------------
            # Formatted dataset preview
            # ----------------------------------------------

            st.subheader(
                "Formatted Dataset Preview"
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                height=385
            )

            st.caption(
                f"Rows: {len(df)} | "
                f"Columns: {len(df.columns)}"
            )

    # --------------------------------------------------------
    # Bottom navigation
    # --------------------------------------------------------

    st.divider()

    home_column, middle_space, visualization_column = (
        st.columns(
            [1, 7, 0.79]
        )
    )

    # --------------------------------------------------------
    # Back to Home button
    # --------------------------------------------------------

    with home_column:

        if st.button(
            "< Home",
            key="to_home"
        ):

            st.session_state.page = "home"

            # Clear analysis results when returning Home.
            reset_analysis_state()

            # Clear visualization settings.
            reset_visualization_state()

            st.rerun()

    # --------------------------------------------------------
    # To Visualization button
    # --------------------------------------------------------

    if st.session_state["analysis_complete"]:

        analyzed_df = st.session_state.get(
            "analyzed_dataset"
        )

        if (
            isinstance(analyzed_df, pd.DataFrame)
            and not analyzed_df.empty
        ):

            with visualization_column:

                if st.button(
                    "To Visualization >",
                    key="to_visualization"
                ):

                    st.session_state.page = (
                        "visualization"
                    )

                    st.rerun()
