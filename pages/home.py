import streamlit as st
import pandas as pd

from components.help_button import help_button
from components.logo import show_logo

from components.file_processing import (
    process_uploaded_file,
    FileProcessingError
)

def show_home_page():

    show_logo()

    help_button(
        "Home Page Help",
        """
        Upload a CSV or Excel dataset to begin.
        """
    )

    # Home page styling
    st.markdown(
        """
        <style>

        /* Upload section */
        .upload-section {
            padding-top: 220px;
        }

        /* Upload Your Dataset title */
        .upload-title {
            text-align: center;
            font-size: 28px;
            font-weight: 600;
            margin-bottom: 12px;
        }

        /* Center the file uploader */
        [data-testid="stFileUploader"] {
            width: 300px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Remove gray uploader background and border */
        [data-testid="stFileUploaderDropzone"] {
            background-color: transparent;
            border: none;
            padding: 0;
            min-height: 100px;
            position: relative;
        }

        /* Center the Upload button */
        [data-testid="stFileUploaderDropzone"] button {
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);

            font-size: 18px;
            padding: 10px 28px;
            min-height: 52px;
        }

        /* Center file size/type information below button */
        [data-testid="stFileUploaderDropzoneInstructions"] {
            position: absolute;
            top: 62px;
            left: 0;
            width: 100%;

            text-align: center;
            margin: 0;
        }

        [data-testid="stFileUploaderDropzoneInstructions"] > div {
            width: 100%;
            text-align: center;
        }

        [data-testid="stFileUploaderDropzoneInstructions"] small {
            display: block;
            width: 100%;
            text-align: center;
        }

        /* Position To Analysis button on the right */
        .st-key-to_analysis {
            display: flex;
            justify-content: flex-end;
            margin-top: 20px;
        }

        /* Style To Analysis button */
        .st-key-to_analysis button {
            font-size: 18px;
            padding: 10px 24px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # Space before upload section
    st.markdown(
        '<div class="upload-section"></div>',
        unsafe_allow_html=True
    )

    # Upload section title
    st.markdown(
        '<div class="upload-title">Upload Your Dataset</div>',
        unsafe_allow_html=True
    )

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx"],
        accept_multiple_files=False,
        label_visibility="collapsed"
    )

    # Only show the dataset preview after a file is uploaded
    if uploaded_file is not None:

        try:

            # Validate and process CSV or Excel File
            df = process_uploaded_file(uploaded_file)

            # Store dataset for use on other pages
            st.session_state["dataset"] = df

            # Upload confirmation
            st.success(f"Uploaded: {uploaded_file.name}")

            # Dataset preview
            st.subheader("Dataset Preview")

            # Display entire dataset in a fixed-height,
            # scrollable preview
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                height=385
            )

            # Navigate to Analysis page
            if st.button("To Analysis", key="to_analysis"):
                st.session_state.page = "analysis"
                st.rerun()

        except FileProcessingError as error:

            # Remove any previously stored dataset
            st.session_state.pop("dataset", None)

            # Display file processing error
            st.error(str(error))

    else:

        # Clear dataset when no file is selected
        st.session_state.pop("dataset", None)