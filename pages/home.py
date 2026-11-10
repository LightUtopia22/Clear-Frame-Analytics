
import streamlit as st

from components.help_button import help_button
from components.logo import show_logo
from components.file_processing import (
    process_uploaded_file,
    FileProcessingError
)
from components.data_detection import detect_dataset_types
from components.data_type_confirmation import (
    show_data_type_confirmation
)
from components.data_cleaning import clean_dataset
from components.data_review import (
    show_missing_data_review,
    apply_review_corrections
)


def reset_review_state():
    """Clear review decisions when a dataset changes."""
    st.session_state.pop("data_review_complete", None)
    st.session_state.pop("data_review_corrections", None)

    for key in list(st.session_state):
        if key.startswith(("review_answer_", "review_value_")):
            st.session_state.pop(key, None)


def show_home_page():

    show_logo()

    help_button(
        "Home Page Help",
        "1. Upload a CSV or Excel dataset using the upload button. \n\n"
        "2. If Data Type Confirmation appears, confirm or change the assumed data type. \n\n"
        "3. If there is missing or invalid data and you know that information, select 'Yes' and fill out the text box in the 'Missing and Invalid Data Review' section."
        "If you don't know the information, then select 'No' for each option, then hit 'Apply Answers and Clean Dataset' at the bottom to finish"
        "cleaning your dataset. \n\n"
        "4. Your dataset is now ready to be analyzed. Hit the 'To Analysis >' button at the bottom of the page to continue. \n\n"
        "Your formatted dataset is still your original dataset; "
        "it has not been analyzed. \n\n"
        "Clear Frame Analytics standardizes your date and numeric values, and formats other values to match what is inside your dataset in order to make the analysis process easier."
    )

    # Page Styling
    st.markdown(
        """
        <style>

        /* Upload section */
        .upload-section {
            padding-top: 220px;
        }

        /* Upload title */
        .upload-title {
            text-align: center;
            font-size: 60px;
            font-weight: 600;
            margin-bottom: 12px;
        }

        /* Center uploader */
        [data-testid="stFileUploader"] {
            width: 300px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Remove default gray uploader background */
        [data-testid="stFileUploaderDropzone"] {
            background-color: transparent;
            border: none;
            padding: 0;
            min-height: 100px;
            position: relative;
        }

        /* Upload button */
        [data-testid="stFileUploaderDropzone"] button {
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);

            font-size: 18px;
            padding: 10px 28px;
            min-height: 52px;
        }

        /* File size/type details */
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
            margin: 0;
        }

        [data-testid="stFileUploaderDropzoneInstructions"] small {
            display: block;
            width: 100%;
            text-align: center;
        }

        /* Custom file display */
        .st-key-file_display {
            width: 350px;
            margin-left: auto;
            margin-right: auto;
            margin-top: 5px;
            margin-bottom: 0px;
        }

        .file-information {
            display: flex;
            align-items: center;
            gap: 10px;
            min-height: 46px;
        }

        /* File icon */
        .file-icon {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 36px;
            height: 36px;
            flex-shrink: 0;
            background-color: #292B36;
            color: white;
            border-radius: 6px;
            font-size: 20px;
        }

        /* File text area */
        .file-text {
            min-width: 0;
        }

        /* File name */
        .file-name {
            max-width: 235px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            font-size: 14px;
            font-weight: 500;
        }

        /* File size/current dataset */
        .file-status {
            margin-top: 2px;
            color: #777777;
            font-size: 12px;
        }

        /* Remove file buttons */
        .st-key-remove_selected_file button,
        .st-key-remove_dataset button {
            width: 36px !important;
            min-width: 36px !important;
            height: 36px !important;
            min-height: 36px !important;
            padding: 0 !important;
            background-color: white !important;
            color: #777777 !important;
            border: 1px solid #D0D0D0 !important;
            border-radius: 50% !important;
            font-size: 17px !important;
            font-weight: 500 !important;
            box-shadow: none !important;
        }

        .st-key-remove_selected_file button p,
        .st-key-remove_dataset button p {
            margin: 0 !important;
            padding: 0 !important;
            color: #777777 !important;
            line-height: 1 !important;
        }

        .st-key-remove_selected_file button:hover,
        .st-key-remove_dataset button:hover {
            background-color: #F5FBFF !important;
            border-color: #0099E6 !important;
            color: #0099E6 !important;
        }

        .st-key-remove_selected_file button:hover p,
        .st-key-remove_dataset button:hover p {
            color: #0099E6 !important;
        }

        .st-key-remove_selected_file button:focus,
        .st-key-remove_selected_file button:active,
        .st-key-remove_dataset button:focus,
        .st-key-remove_dataset button:active {
            box-shadow: none !important;
        }

        /* Invalid file error */
        .st-key-file_error {
            width: 350px;
            margin-left: auto;
            margin-right: auto;
            margin-top: 4px;
            margin-bottom: 20px;
        }

        .st-key-file_error [data-testid="stAlert"] {
            padding: 10px 12px;
        }

        .st-key-file_error [data-testid="stAlert"] p {
            font-size: 14px;
        }

        /* Upload success */
        .st-key-upload_success {
            width: 300px;
            margin-left: auto;
            margin-right: auto;
            margin-top: 5px;
            margin-bottom: 60px;
        }

        .st-key-upload_success [data-testid="stAlert"] {
            padding: 8px 12px;
        }

        .st-key-upload_success [data-testid="stAlert"] p {
            font-size: 14px;
        }

        /* To Analysis button */
        .st-key-to_analysis button {
            width: 130px !important;
            min-width: 130px !important;
            padding: 8px 14px !important;
            background-color: #0099E6 !important;
            color: white !important;
            border: 2px solid #0099E6 !important;
            border-radius: 8px !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            box-shadow: none !important;
        }

        .st-key-to_analysis button p {
            color: white !important;
            font-weight: 600 !important;
        }

        .st-key-to_analysis button:hover {
            background-color: #0088CC !important;
            border-color: #0088CC !important;
            color: white !important;
        }

        .st-key-to_analysis button:focus,
        .st-key-to_analysis button:active {
            color: white !important;
            box-shadow: none !important;
        }

        /* Disabled To Analysis button */
        .st-key-to_analysis button:disabled {
            background-color: #D9D9D9 !important;
            border-color: #D9D9D9 !important;
            color: #777777 !important;
            cursor: not-allowed !important;
        }

        .st-key-to_analysis button:disabled p {
            color: #777777 !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # Top Spacing
    st.markdown(
        '<div class="upload-section"></div>',
        unsafe_allow_html=True
    )

    # Title
    st.markdown(
        '<div class="upload-title">Upload Your Dataset</div>',
        unsafe_allow_html=True
    )

    # Check for Current Dataset
    dataset_exists = "dataset" in st.session_state

    # No Valid Dataset
    if not dataset_exists:

        # Show Uploader
        if "selected_file_name" not in st.session_state:

            uploaded_file = st.file_uploader(
                "Upload your dataset",
                accept_multiple_files=False,
                label_visibility="collapsed",
                key="initial_dataset_uploader"
            )

            if uploaded_file is not None:

                # Store selected file information
                st.session_state["selected_file_name"] = (
                    uploaded_file.name
                )

                st.session_state["selected_file_size"] = (
                    uploaded_file.size
                )

                try:

                    # Validate and process file
                    df = process_uploaded_file(
                        uploaded_file
                    )

                    # Store original dataset
                    st.session_state["dataset"] = df

                    # Store dataset name
                    st.session_state["dataset_name"] = (
                        uploaded_file.name
                    )

                    # Detect data types
                    detection_results = detect_dataset_types(
                        df
                    )

                    st.session_state[
                        "data_type_detection_results"
                    ] = detection_results

                    # Reset previous type confirmations
                    st.session_state[
                        "confirmed_data_types"
                    ] = {}

                    st.session_state[
                        "type_confirmation_states"
                    ] = {}

                    # Reset review state
                    reset_review_state()

                    # Remove previous formatted dataset
                    st.session_state.pop(
                        "formatted_dataset",
                        None
                    )

                    # Clear previous error
                    st.session_state.pop(
                        "file_error",
                        None
                    )

                    # Reset analysis
                    st.session_state[
                        "analysis_complete"
                    ] = False

                    # Refresh
                    st.rerun()

                except FileProcessingError as error:

                    # Do not store invalid data
                    st.session_state.pop(
                        "dataset",
                        None
                    )

                    st.session_state.pop(
                        "dataset_name",
                        None
                    )

                    # Clear detection information
                    st.session_state.pop(
                        "data_type_detection_results",
                        None
                    )

                    st.session_state.pop(
                        "confirmed_data_types",
                        None
                    )

                    st.session_state.pop(
                        "type_confirmation_states",
                        None
                    )

                    st.session_state.pop(
                        "formatted_dataset",
                        None
                    )

                    reset_review_state()

                    # Store error
                    st.session_state["file_error"] = str(
                        error
                    )

                    # Reset analysis
                    st.session_state[
                        "analysis_complete"
                    ] = False

                    # Refresh
                    st.rerun()

        # Invalid File Display
        else:

            file_name = st.session_state[
                "selected_file_name"
            ]

            file_size = st.session_state.get(
                "selected_file_size",
                0
            )

            file_size_kb = file_size / 1024

            with st.container(key="file_display"):

                file_column, remove_column = st.columns(
                    [6, 1],
                    vertical_alignment="center"
                )

                # File information
                with file_column:

                    file_html = (
                        '<div class="file-information">'
                        '<div class="file-icon">&#9638;</div>'
                        '<div class="file-text">'
                        f'<div class="file-name">{file_name}</div>'
                        f'<div class="file-status">{file_size_kb:.1f} KB</div>'
                        '</div>'
                        '</div>'
                    )

                    st.markdown(
                        file_html,
                        unsafe_allow_html=True
                    )

                # X button
                with remove_column:

                    if st.button(
                        "×",
                        key="remove_selected_file",
                        help="Remove file"
                    ):

                        # Remove selected file information
                        st.session_state.pop(
                            "selected_file_name",
                            None
                        )

                        st.session_state.pop(
                            "selected_file_size",
                            None
                        )

                        # Remove error
                        st.session_state.pop(
                            "file_error",
                            None
                        )

                        # Clear uploader
                        st.session_state.pop(
                            "initial_dataset_uploader",
                            None
                        )

                        # Refresh
                        st.rerun()

            # Error directly below file
            if "file_error" in st.session_state:

                with st.container(key="file_error"):

                    st.error(
                        st.session_state["file_error"]
                    )

    # Valid Dataset
    if "dataset" in st.session_state:

        # Original uploaded dataset
        df = st.session_state["dataset"]

        dataset_name = st.session_state.get(
            "dataset_name",
            "Dataset"
        )

        # Clear temporary selected-file state
        st.session_state.pop(
            "selected_file_name",
            None
        )

        st.session_state.pop(
            "selected_file_size",
            None
        )

        st.session_state.pop(
            "file_error",
            None
        )

        # Current Dataset Display
        with st.container(key="file_display"):

            file_column, remove_column = st.columns(
                [6, 1],
                vertical_alignment="center"
            )

            # Current file information
            with file_column:

                file_html = (
                    '<div class="file-information">'
                    '<div class="file-icon">&#9638;</div>'
                    '<div class="file-text">'
                    f'<div class="file-name">{dataset_name}</div>'
                    '<div class="file-status">Current dataset</div>'
                    '</div>'
                    '</div>'
                )

                st.markdown(
                    file_html,
                    unsafe_allow_html=True
                )

            # Remove/change dataset
            with remove_column:

                if st.button(
                    "×",
                    key="remove_dataset",
                    help="Upload a different dataset"
                ):

                    # Remove dataset
                    st.session_state.pop(
                        "dataset",
                        None
                    )

                    # Remove formatted dataset
                    st.session_state.pop(
                        "formatted_dataset",
                        None
                    )

                    # Reset review decisions
                    reset_review_state()

                    # Remove dataset name
                    st.session_state.pop(
                        "dataset_name",
                        None
                    )

                    # Remove detection results
                    st.session_state.pop(
                        "data_type_detection_results",
                        None
                    )

                    # Remove confirmed data types
                    st.session_state.pop(
                        "confirmed_data_types",
                        None
                    )

                    # Remove confirmation states
                    st.session_state.pop(
                        "type_confirmation_states",
                        None
                    )

                    # Remove analysis state
                    st.session_state.pop(
                        "analysis_complete",
                        None
                    )

                    # Clear uploader
                    st.session_state.pop(
                        "initial_dataset_uploader",
                        None
                    )

                    # Refresh
                    st.rerun()

        # Success Message
        with st.container(key="upload_success"):

            st.success(
                f"Uploaded: {dataset_name}"
            )

        # Get data type detection results
        detection_results = st.session_state.get(
            "data_type_detection_results",
            []
        )

        # Check whether all data types are confirmed
        types_confirmed = show_data_type_confirmation(
            detection_results,
            show_interface=False
        )

        # Initialize review status before checking conditions
        review_complete = False

        # Data types still need confirmation
        if not types_confirmed:

            st.subheader(
                "Original Dataset Preview"
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                height=385
            )

            # Show confirmation interface
            types_confirmed = show_data_type_confirmation(
                detection_results
            )

        # All data types are confirmed
        if types_confirmed:

            confirmed_data_types = st.session_state.get(
                "confirmed_data_types",
                {}
            )

            # Keep the original dataset preview visible
            # while reviewing missing or invalid values
            if not st.session_state.get(
                "data_review_complete",
                False
            ):

                st.subheader(
                    "Original Dataset Preview"
                )

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    height=385
                )

            # Review missing or unrecognizable values
            review_complete = show_missing_data_review(
                df,
                confirmed_data_types
            )

            # Format the dataset only after review is complete
            if review_complete:

                corrected_df = apply_review_corrections(
                    df,
                    st.session_state.get(
                        "data_review_corrections",
                        {}
                    )
                )

                formatted_df = clean_dataset(
                    corrected_df,
                    confirmed_data_types
                )

                # Store the formatted dataset
                st.session_state[
                    "formatted_dataset"
                ] = formatted_df

                st.subheader(
                    "Formatted Dataset Preview"
                )

                st.dataframe(
                    formatted_df,
                    use_container_width=True,
                    hide_index=True,
                    height=385
                )

            else:

                # Prevent analysis before review is complete
                st.session_state.pop(
                    "formatted_dataset",
                    None
                )

        # To Analysis
        empty_column, button_column = st.columns(
            [8, 0.76]
        )

        with button_column:

            if st.button(
                "To Analysis >",
                key="to_analysis",
                disabled=not (
                    types_confirmed
                    and review_complete
                )
            ):

                st.session_state.page = "analysis"

                st.rerun()
