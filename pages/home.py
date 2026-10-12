import streamlit as st
from components.help_button import help_button
from components.logo import show_logo


def show_home_page():

    
    show_logo() # Clear Frame Analytics Logo

    st.title("Clear Frame Analytics")


    help_button( # Blue ? Icon
        "Home Page Help",
        """
        Upload a CSV or Excel dataset to begin.
        """
    )

    # Allowing user to upload file

    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx"],
        accept_multiple_files=False
    )

    if uploaded_file is not None:

        st.success(f"Uploaded: {uploaded_file.name}")

        
        # Going from Home Page to Analysis Page

         
            
           