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

    st.write(
        "Your analysis results will appear here."
    )

    '''
     analysis_request = st.text_area(
            "Analysis Request",
            placeholder="Example: Show the average salary for each department."
        )

        if st.button("Analyze"):

            # Analysis code will eventually be called here
            pass
    '''