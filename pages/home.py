import streamlit as st
import pandas as pd

from components.help_button import help_button
from components.logo import show_logo


def show_home_page():

    show_logo()

    help_button(
        "Home Page Help",
        """
        Upload a CSV or Excel dataset using the upload button.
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
            font-size: 40px;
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

        /* Current uploaded file display */
        .current-file {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;

            padding: 8px 10px;
        }

        /* Current file icon */
        .current-file-icon {
            font-size: 26px;
        }

        /* Current file name */
        .current-file-name {
            font-size: 14px;
            font-weight: 500;
        }

        /* Current dataset text */
        .current-file-status {
            font-size: 12px;
            color: #777777;
        }

        /* Center current dataset row */
        .st-key-current_dataset_row {
            width: 350px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Style remove/change dataset button */
        .st-key-remove_dataset button {
            width: 36px !important;
            min-width: 36px !important;
            height: 36px !important;

            padding: 0 !important;

            border-radius: 50% !important;

            font-size: 20px !important;
            font-weight: 600 !important;

            color: #777777 !important;
            background-color: white !important;

            border: 1px solid #D0D0D0 !important;

            box-shadow: none !important;
        }

        /* Remove/change dataset button hover */
        .st-key-remove_dataset button:hover {
            color: #0099E6 !important;
            border-color: #0099E6 !important;
            background-color: #F5FBFF !important;
        }

        /* Upload success message container */
        .st-key-upload_success {
            width: 300px;
            margin-left: auto;
            margin-right: auto;
            margin-top: 0px;
            margin-bottom: 60px;
        }

        /* Make upload success box smaller */
        .st-key-upload_success [data-testid="stAlert"] {
            padding: 8px 12px;
        }

        /* Make upload success text smaller */
        .st-key-upload_success [data-testid="stAlert"] p {
            font-size: 14px;
        }

        /* Style To Analysis button */
        .st-key-to_analysis button {
            width: 130px !important;
            min-width: 130px !important;

            background-color: #0099E6 !important;
            color: white !important;

            font-size: 16px !important;
            font-weight: 600 !important;

            padding: 8px 14px !important;

            border: 2px solid #0099E6 !important;
            border-radius: 8px !important;

            box-shadow: none !important;
        }

        /* Keep To Analysis text white */
        .st-key-to_analysis button p {
            color: white !important;
            font-weight: 600 !important;
        }

        /* To Analysis button hover */
        .st-key-to_analysis button:hover {
            background-color: #0088CC !important;
            border-color: #0088CC !important;
            color: white !important;
        }

        /* Remove focus/click effects */
        .st-key-to_analysis button:focus,
        .st-key-to_analysis button:active {
            color: white !important;
            box-shadow: none !important;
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

    # Check if a dataset has already been uploaded
    dataset_exists = "dataset" in st.session_state

    # ---------------------------------------------------------
    # NO DATASET UPLOADED YET
    # ---------------------------------------------------------
    if not dataset_exists:

        uploaded_file = st.file_uploader(
            "Upload your dataset",
            type=["csv", "xlsx"],
            accept_multiple_files=False,
            label_visibility="collapsed",
            key="initial_dataset_uploader"
        )

        # Process uploaded file
        if uploaded_file is not None:

            try:

                # Read CSV
                if uploaded_file.name.lower().endswith(".csv"):
                    df = pd.read_csv(uploaded_file)

                # Read Excel
                elif uploaded_file.name.lower().endswith(".xlsx"):
                    df = pd.read_excel(uploaded_file)

                else:
                    st.error("Unsupported file type.")
                    return

                # Store dataset for use on other pages
                st.session_state["dataset"] = df

                # Store dataset name
                st.session_state["dataset_name"] = uploaded_file.name

                # Reset previous analysis
                st.session_state["analysis_complete"] = False

                # Refresh page so uploader disappears
                st.rerun()

            except Exception as error:
                st.error(
                    f"Unable to read the uploaded dataset: {error}"
                )
                return

    # ---------------------------------------------------------
    # DATASET ALREADY UPLOADED
    # ---------------------------------------------------------
    if "dataset" in st.session_state:

        # Get stored dataset
        df = st.session_state["dataset"]

        # Get stored dataset name
        dataset_name = st.session_state.get(
            "dataset_name",
            "Dataset"
        )

        # Current dataset row
        with st.container(key="current_dataset_row"):

            file_column, remove_column = st.columns([6, 1])

            # Show current dataset
            with file_column:

                st.markdown(
                    f'<div class="current-file">'
                    f'<div class="current-file-icon">&#9638;</div>'
                    f'<div>'
                    f'<div class="current-file-name">{dataset_name}</div>'
                    f'<div class="current-file-status">Current dataset</div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            # Remove current dataset
            with remove_column:

                if st.button(
                    "×",
                    key="remove_dataset",
                    help="Upload a different dataset"
                ):

                    # Remove stored dataset
                    del st.session_state["dataset"]

                    # Remove stored dataset name
                    if "dataset_name" in st.session_state:
                        del st.session_state["dataset_name"]

                    # Remove previous analysis state
                    if "analysis_complete" in st.session_state:
                        del st.session_state["analysis_complete"]

                    # Clear old uploader state
                    if "initial_dataset_uploader" in st.session_state:
                        del st.session_state["initial_dataset_uploader"]

                    # Refresh Home page
                    st.rerun()

        # Upload confirmation
        with st.container(key="upload_success"):
            st.success(f"Uploaded: {dataset_name}")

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

        # Create empty space on the left and
        # a button column on the right
        empty_column, button_column = st.columns([8, 1])

        # Place To Analysis button in the right column
        with button_column:

            if st.button("To Analysis >", key="to_analysis"):
                st.session_state.page = "analysis"
                st.rerun()