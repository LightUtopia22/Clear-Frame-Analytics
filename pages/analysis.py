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

    # Analysis page styling (if wanted later)

    # Analysis Results Title
    st.markdown(
        '<div class="analysis-title">Analysis Results</div>',
        unsafe_allow_html=True
    )

    # Make sure a dataset was uploaded on the Home Page
    if "dataset" not in st.session_state:
        st.warning("Please upload a dataset on the Home Page")
        st.stop()

    # Get the uploaded dataset from session state
    df = st.session_state["dataset"]

    # Add spacing below the logo
    st.markdown(
    "<div style='height: 100px;'></div>",
    unsafe_allow_html=True
    )

    # Analysis Request Box
    analysis_request = st.text_area(
        "Enter your analysis request here",
        placeholder="Example: Show the average sales for each product.",
        height=150
    )

    # Analyze Button
    col1, col2 = st.columns([8, 1])

    with col2:
        analyze_button = st.button("Analyze")

    # Initial analysis state (no previews)
    if "analysis_complete" not in st.session_state:
        st.session_state["analysis_complete"] = False

    # When Analyze button is clicked
    if analyze_button:

        if analysis_request.strip():

            #Analysis processing will be added here later

            st.session_state["analysis_complete"] = True
            
        else:
            st.warning("Please enter an analysis request.")

    # Display datatset previews after Analyze button is clicked
    if st.session_state["analysis_complete"]:

        # Analyzed dataset preview
        st.subheader("Analyzed Datatset Preview")

        # Placeholder until analysis processing is implemeneted

        analyzed_df = df.copy()

        st.dataframe(
            analyzed_df,
            use_container_width=True,
            hide_index=True,
            height=385
        )
        
        st.subheader("Original Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=385
        )