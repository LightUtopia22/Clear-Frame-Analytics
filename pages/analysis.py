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

    # Switching from Home Page to Analysis Page

    if "uploaded_file" not in st.session_state:
        st.warning("Please upload a dataset on the Home Page")
        st.stop()

        uploaded_file = st.session_state["uploaded_file"]

        st.success(f"Dataset loaded : {uploaded_file.name}")


    st.write(
        "Your analysis results will appear here."
    )