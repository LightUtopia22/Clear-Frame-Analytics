'''
Analysis Page UI
'''

import streamlit as st

from components.help_button import help_button
from components.logo import show_logo


def show_analysis_page():

    show_logo()

    st.title("Analysis Results")

    help_button(
        "Analysis Help",
        """
        Review the results generated from your analysis request.
        """
    )

    # Make sure a dataset was uploaded on the Home Page
    if "dataset" not in st.session_state:
        st.warning("Please upload a dataset on the Home Page")
        st.stop()

    # Get the uploaded dataset from session state
    df = st.session_state["dataset"]

    st.success("Dataset loaded successfully.")

    st.write(
        "Your analysis results will appear here."
    )
    
    st.subheader("Original Dataset Preview")

            # Display entire dataset in a fixed-height,
            # scrollable preview
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=385
    )