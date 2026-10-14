'''
Analysis Page UI
'''

import streamlit as st
import pandas as pd

from components.help_button import help_button
from components.logo import show_logo


def show_analysis_page():

    show_logo()

    help_button(
        "Analysis Help",
        """
        Review the results generated from your analysis request.
        """
    )

    # Analysis page styling
    st.markdown(
        """
        <style>

        /* Analysis Results title */
        .analysis-title {
            font-size: 40px;
            font-weight: 600;
            margin-bottom: 12px;
        }

        /* Make Analysis Request label larger */
        [data-testid="stTextArea"] label p {
            font-size: 20px;
            font-weight: 600;
        }


        /* =================================================== */
        /* BACK TO HOME BUTTON                                 */
        /* =================================================== */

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


        /* =================================================== */
        /* TO VISUALIZATION BUTTON                             */
        /* =================================================== */

        /*
        Push the button to the far right of its column.
        */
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

    # Analysis Results title
    st.markdown(
        '<div class="analysis-title">Analysis Results</div>',
        unsafe_allow_html=True
    )

    # Make sure a dataset was uploaded on the Home Page
    if "dataset" not in st.session_state:
        st.warning("Please upload a dataset on the Home Page")

        # Back to Home button
        if st.button("< Home", key="to_home"):
            st.session_state.page = "home"
            st.rerun()

        st.stop()

    # Get the uploaded dataset from session state
    df = st.session_state["dataset"]

    # Analysis Request Box
    analysis_request = st.text_area(
        "Enter your analysis request here",
        placeholder="Example: Show the average sales for each product.",
        height=170
    )

    # Analyze Button
    col1, col2 = st.columns([8, 1])

    with col2:
        analyze_button = st.button("Analyze")

    # Initial analysis state
    if "analysis_complete" not in st.session_state:
        st.session_state["analysis_complete"] = False

    # When Analyze button is clicked
    if analyze_button:

        if analysis_request.strip():

            # Analysis processing will be added here later

            st.session_state["analysis_complete"] = True

        else:
            st.warning("Please enter an analysis request.")

    # =========================================================
    # ANALYSIS RESULTS
    # =========================================================

    if st.session_state["analysis_complete"]:

        # Analyzed dataset preview
        st.subheader("Analyzed Dataset Preview")

        # Placeholder until analysis processing is implemented
        analyzed_df = df.copy()

        st.dataframe(
            analyzed_df,
            use_container_width=True,
            hide_index=True,
            height=385
        )

        # Original dataset preview
        st.subheader("Original Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=385
        )

    # =========================================================
    # BOTTOM NAVIGATION
    # =========================================================

    # Use three columns across the full width of the page.
    home_column, middle_space, visualization_column = st.columns(
        [1, 7, 0.9]
    )

    # Back to Home button
    with home_column:

        if st.button("< Home", key="to_home"):

            st.session_state.page = "home"

            # Reset analysis when returning home
            st.session_state["analysis_complete"] = False

            st.rerun()

    # To Visualization button
    if st.session_state["analysis_complete"]:

        with visualization_column:

            if st.button(
                "To Visualization >",
                key="to_visualization"
            ):

                st.session_state.page = "visualization"

                st.rerun()