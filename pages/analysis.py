'''
Analysis Page UI
'''

import streamlit as st

from components.help_button import help_button
from components.logo import show_logo
from components.ai_analysis import analyze_dataset, AnalysisError


def reset_visualization_state():
    """
    Reset visualization settings when a new
    analysis result is generated.
    """

    visualization_keys = [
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
        "y_axis_title_input"
    ]

    for key in visualization_keys:

        if key in st.session_state:
            del st.session_state[key]


def show_analysis_page():

    show_logo()

    help_button(
        "Analysis Help",
        "Enter your analysis request in the text box. "
        "Your analyzed dataset will appear below, along with "
        "your formatted dataset."
    )

    # Analysis page styling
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

    # Add spacing below the logo
    st.markdown(
        "<div style='height: 100px;'></div>",
        unsafe_allow_html=True
    )

    # Make sure a formatted dataset exists
    if "formatted_dataset" not in st.session_state:

        st.warning(
            "Please upload and format a dataset on the Home Page"
        )

        if st.button("< Home", key="to_home"):
            st.session_state.page = "home"
            st.rerun()

        st.stop()

    # Get the formatted dataset from session state
    df = st.session_state["formatted_dataset"]

    # Initial analysis state
    if "analysis_complete" not in st.session_state:
        st.session_state["analysis_complete"] = False

    if "analyzed_dataset" not in st.session_state:
        st.session_state["analyzed_dataset"] = None

    if "analysis_plan" not in st.session_state:
        st.session_state["analysis_plan"] = None

    # Analysis Request Box
    analysis_request = st.text_area(
        "Enter your analysis request here",
        placeholder=(
            "Example: Show the average salary for each department "
            "and sort the results from highest to lowest."
        ),
        height=170
    )

    # Analyze Button
    analyze_space, analyze_column = st.columns(
        [18, 1]
    )

    with analyze_column:

        analyze_button = st.button(
            "Analyze"
        )

    # When Analyze button is clicked
    if analyze_button:

        if analysis_request.strip():

            try:

                with st.spinner(
                    "Analyzing dataset..."
                ):

                    analyzed_df, plan = analyze_dataset(
                        analysis_request,
                        df
                    )

                # Save the analyzed dataset
                st.session_state[
                    "analyzed_dataset"
                ] = analyzed_df

                # Save the structured analysis plan
                st.session_state[
                    "analysis_plan"
                ] = plan.model_dump(
                    mode="json"
                )

                # Reset old visualization settings
                reset_visualization_state()

                # Analysis completed successfully
                st.session_state[
                    "analysis_complete"
                ] = True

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
                    f"during analysis: {error}"
                )

        else:

            st.warning(
                "Please enter an analysis request."
            )

    # Analysis results
    if st.session_state["analysis_complete"]:

        analyzed_df = st.session_state[
            "analyzed_dataset"
        ]

        # Analyzed dataset preview
        st.subheader(
            "Analyzed Dataset Preview"
        )

        st.dataframe(
            analyzed_df,
            use_container_width=True,
            hide_index=True,
            height=385
        )

        # Formatted dataset preview
        st.subheader(
            "Formatted Dataset Preview"
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=385
        )

    # Bottom navigation
    home_column, middle_space, visualization_column = (
        st.columns(
            [1, 7, 0.79]
        )
    )

    # Back to Home button
    with home_column:

        if st.button(
            "< Home",
            key="to_home"
        ):

            st.session_state.page = "home"

            # Reset analysis when returning home
            st.session_state[
                "analysis_complete"
            ] = False

            st.session_state[
                "analyzed_dataset"
            ] = None

            st.session_state[
                "analysis_plan"
            ] = None

            reset_visualization_state()

            st.rerun()

    # To Visualization button
    if st.session_state["analysis_complete"]:

        with visualization_column:

            if st.button(
                "To Visualization >",
                key="to_visualization"
            ):

                st.session_state.page = (
                    "visualization"
                )

                st.rerun()