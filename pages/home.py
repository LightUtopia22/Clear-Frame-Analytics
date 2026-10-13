import streamlit as st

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
        Upload a CSV or Excel dataset using the upload button.
        """
    )

    # =========================================================
    # CSS
    # =========================================================

    st.markdown(
        """
        <style>

        /* --------------------------------------------------- */
        /* Upload section                                     */
        /* --------------------------------------------------- */

        .upload-section {
            padding-top: 220px;
        }

        .upload-title {
            text-align: center;
            font-size: 40px;
            font-weight: 600;
            margin-bottom: 12px;
        }

        [data-testid="stFileUploader"] {
            width: 300px;
            margin-left: auto;
            margin-right: auto;
        }

        [data-testid="stFileUploaderDropzone"] {
            background-color: transparent;
            border: none;
            padding: 0;
            min-height: 100px;
            position: relative;
        }

        [data-testid="stFileUploaderDropzone"] button {
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);

            font-size: 18px;
            padding: 10px 28px;
            min-height: 52px;
        }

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


        /* --------------------------------------------------- */
        /* Hide uploader after a file has been selected       */
        /* --------------------------------------------------- */

        .st-key-uploader_hidden {
            display: none !important;
        }


        /* --------------------------------------------------- */
        /* Selected/current file row                          */
        /* --------------------------------------------------- */

        .st-key-file_display {
            width: 350px;

            margin-left: auto;
            margin-right: auto;

            margin-top: 5px;
            margin-bottom: 5px;
        }

        .file-information {
            display: flex;
            align-items: center;

            gap: 10px;

            min-height: 46px;
        }

        .file-icon {
            display: flex;
            justify-content: center;
            align-items: center;

            width: 36px;
            height: 36px;

            flex-shrink: 0;

            background-color: #292B36;
            color: white;

            border-radius: 6px;

            font-size: 20px;
        }

        .file-text {
            min-width: 0;
        }

        .file-name {
            max-width: 220px;

            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;

            font-size: 14px;
            font-weight: 500;
        }

        .file-status {
            margin-top: 2px;

            color: #777777;

            font-size: 12px;
        }


        /* --------------------------------------------------- */
        /* File X button                                      */
        /* --------------------------------------------------- */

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


        /* --------------------------------------------------- */
        /* Invalid-file error                                 */
        /* --------------------------------------------------- */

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


        /* --------------------------------------------------- */
        /* Upload success message                             */
        /* --------------------------------------------------- */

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


        /* --------------------------------------------------- */
        /* To Analysis button                                 */
        /* --------------------------------------------------- */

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

        </style>
        """,
        unsafe_allow_html=True
    )


    # =========================================================
    # TOP SPACING
    # =========================================================

    st.markdown(
        '<div class="upload-section"></div>',
        unsafe_allow_html=True
    )


    # =========================================================
    # TITLE
    # =========================================================

    st.markdown(
        '<div class="upload-title">Upload Your Dataset</div>',
        unsafe_allow_html=True
    )


    # =========================================================
    # CHECK FOR CURRENT DATASET
    # =========================================================

    dataset_exists = "dataset" in st.session_state


    # =========================================================
    # NO VALID DATASET
    # =========================================================

    if not dataset_exists:

        # -----------------------------------------------------
        # Normal uploader
        # -----------------------------------------------------

        if "selected_file_name" not in st.session_state:

            uploaded_file = st.file_uploader(
                "Upload your dataset",
                accept_multiple_files=False,
                label_visibility="collapsed",
                key="initial_dataset_uploader"
            )

            if uploaded_file is not None:

                # Save basic file information before processing
                st.session_state["selected_file_name"] = (
                    uploaded_file.name
                )

                st.session_state["selected_file_size"] = (
                    uploaded_file.size
                )

                try:

                    # Process file
                    df = process_uploaded_file(uploaded_file)

                    # Save valid dataset
                    st.session_state["dataset"] = df

                    st.session_state["dataset_name"] = (
                        uploaded_file.name
                    )

                    # Remove invalid-file state
                    st.session_state.pop(
                        "file_error",
                        None
                    )

                    # Reset analysis
                    st.session_state["analysis_complete"] = False

                    st.rerun()

                except FileProcessingError as error:

                    # Make sure invalid file is not stored
                    st.session_state.pop(
                        "dataset",
                        None
                    )

                    st.session_state.pop(
                        "dataset_name",
                        None
                    )

                    # Save error
                    st.session_state["file_error"] = str(error)

                    # Reset analysis
                    st.session_state["analysis_complete"] = False

                    st.rerun()


        # -----------------------------------------------------
        # Invalid file has been selected
        # -----------------------------------------------------

        else:

            file_name = st.session_state["selected_file_name"]

            file_size = st.session_state.get(
                "selected_file_size",
                0
            )

            # Convert bytes to KB
            file_size_kb = file_size / 1024

            with st.container(key="file_display"):

                file_column, remove_column = st.columns(
                    [6, 1],
                    vertical_alignment="center"
                )

                # File information
                with file_column:

                    st.markdown(
                        f"""
                        <div class="file-information">

                            <div class="file-icon">
                                &#9638;
                            </div>

                            <div class="file-text">

                                <div class="file-name">
                                    {file_name}
                                </div>

                                <div class="file-status">
                                    {file_size_kb:.1f} KB
                                </div>

                            </div>

                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # Remove invalid file
                with remove_column:

                    if st.button(
                        "×",
                        key="remove_selected_file",
                        help="Remove file"
                    ):

                        # Clear selected-file information
                        st.session_state.pop(
                            "selected_file_name",
                            None
                        )

                        st.session_state.pop(
                            "selected_file_size",
                            None
                        )

                        # Clear error
                        st.session_state.pop(
                            "file_error",
                            None
                        )

                        # Clear uploader
                        st.session_state.pop(
                            "initial_dataset_uploader",
                            None
                        )

                        st.rerun()


            # -------------------------------------------------
            # Error directly under file row
            # -------------------------------------------------

            if "file_error" in st.session_state:

                with st.container(key="file_error"):

                    st.error(
                        st.session_state["file_error"]
                    )


    # =========================================================
    # VALID DATASET
    # =========================================================

    if "dataset" in st.session_state:

        df = st.session_state["dataset"]

        dataset_name = st.session_state.get(
            "dataset_name",
            "Dataset"
        )

        # Remove temporary selected-file state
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


        # -----------------------------------------------------
        # Current dataset row
        # -----------------------------------------------------

        with st.container(key="file_display"):

            file_column, remove_column = st.columns(
                [6, 1],
                vertical_alignment="center"
            )

            # File information
            with file_column:

                st.markdown(
                    f"""
                    <div class="file-information">

                        <div class="file-icon">
                            &#9638;
                        </div>

                        <div class="file-text">

                            <div class="file-name">
                                {dataset_name}
                            </div>

                            <div class="file-status">
                                Current dataset
                            </div>

                        </div>

                    </div>
                    """,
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

                    # Remove dataset name
                    st.session_state.pop(
                        "dataset_name",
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

                    st.rerun()


        # -----------------------------------------------------
        # Upload success
        # -----------------------------------------------------

        with st.container(key="upload_success"):

            st.success(
                f"Uploaded: {dataset_name}"
            )


        # -----------------------------------------------------
        # Dataset preview
        # -----------------------------------------------------

        st.subheader("Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=385
        )


        # -----------------------------------------------------
        # To Analysis
        # -----------------------------------------------------

        empty_column, button_column = st.columns(
            [8, 1]
        )

        with button_column:

            if st.button(
                "To Analysis >",
                key="to_analysis"
            ):

                st.session_state.page = "analysis"

                st.rerun()