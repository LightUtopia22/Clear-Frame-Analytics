import streamlit as st
from components.help_button import help_button
from components.logo import show_logo


def show_home_page():

    
    show_logo()

    st.title("Clear Frame Analytics")

    help_button(
        "Home Page Help",
        """
        Upload a CSV or Excel dataset to begin.
        """
    )

    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:

        st.success(f"Uploaded: {uploaded_file.name}")

        # Dataset processing and preview will go here later

        analysis_request = st.text_area(
            "Analysis Request",
            placeholder="Example: Show the average salary for each department."
        )

        if st.button("Analyze"):

            # Analysis code will eventually be called here
            pass