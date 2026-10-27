"""
Data Type Confirmation Component

Displays columns whose detected data types require
user confirmation or correction.
"""

import streamlit as st

from components.data_detection import DATA_TYPES


def initialize_type_confirmation(detection_results):
    """
    Create the session-state information needed
    to track automatic and manually confirmed types.
    """

    if "confirmed_data_types" not in st.session_state:
        st.session_state["confirmed_data_types"] = {}

    if "type_confirmation_states" not in st.session_state:
        st.session_state["type_confirmation_states"] = {}

    # Automatically save high-confidence types
    for result in detection_results:

        column_name = result["column"]
        detected_type = result["detected_type"]

        if result["auto_accepted"]:

            if (
                column_name
                not in st.session_state["confirmed_data_types"]
            ):
                st.session_state[
                    "confirmed_data_types"
                ][column_name] = detected_type

        else:

            if (
                column_name
                not in st.session_state[
                    "type_confirmation_states"
                ]
            ):
                st.session_state[
                    "type_confirmation_states"
                ][column_name] = {
                    "state": "confirm_assumption",
                    "selected_type": None
                }


def get_unresolved_columns(detection_results):
    """
    Return detection results for columns that
    still require user confirmation.
    """

    unresolved = []

    for result in detection_results:

        column_name = result["column"]

        if (
            column_name
            not in st.session_state.get(
                "confirmed_data_types",
                {}
            )
        ):
            unresolved.append(result)

    return unresolved


def all_data_types_confirmed(detection_results):
    """
    Return True when every detected column
    has a confirmed data type.
    """

    confirmed_types = st.session_state.get(
        "confirmed_data_types",
        {}
    )

    return len(confirmed_types) == len(
        detection_results
    )


def show_data_type_confirmation(
    detection_results,
    show_interface=True
):
    """
    Check whether data types are confirmed and,
    when requested, display confirmation controls
    for uncertain columns.
    """

    initialize_type_confirmation(
        detection_results
    )

    unresolved_columns = get_unresolved_columns(
        detection_results
    )

    # Everything is already confirmed
    if not unresolved_columns:
        return True

    # Only check confirmation status
    # without displaying the interface
    if not show_interface:
        return False

    st.subheader("Data Type Confirmation")

    st.write(
        "Please confirm the detected data type "
        "for the following columns."
    )

    # Column headers
    (
        column_header,
        type_header,
        yes_header,
        no_header
    ) = st.columns(
        [3, 3, 1, 1],
        vertical_alignment="center"
    )

    with column_header:
        st.markdown("**Column**")

    with type_header:
        st.markdown("**Data Type**")

    for result in unresolved_columns:

        column_name = result["column"]
        detected_type = result["detected_type"]

        confirmation_state = (
            st.session_state[
                "type_confirmation_states"
            ][column_name]
        )

        current_state = confirmation_state[
            "state"
        ]

        # Initial assumed type confirmation
        if current_state == "confirm_assumption":

            (
                name_column,
                type_column,
                yes_column,
                no_column
            ) = st.columns(
                [3, 3, 1, 1],
                vertical_alignment="center"
            )

            with name_column:

                st.markdown(
                    f"{column_name}"
                )

            with type_column:

                st.markdown(
                    detected_type
                )

            with yes_column:

                if st.button(
                    "Yes",
                    key=(
                        f"type_yes_"
                        f"{column_name}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        "confirmed_data_types"
                    ][column_name] = detected_type

                    st.session_state[
                        "type_confirmation_states"
                    ].pop(
                        column_name,
                        None
                    )

                    st.rerun()

            with no_column:

                if st.button(
                    "No",
                    key=(
                        f"type_no_"
                        f"{column_name}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        "type_confirmation_states"
                    ][column_name][
                        "state"
                    ] = "select_type"

                    st.rerun()

        # User rejected the assumed type
        elif current_state == "select_type":

            (
                name_column,
                type_column,
                yes_column,
                no_column
            ) = st.columns(
                [3, 3, 1, 1],
                vertical_alignment="center"
            )

            with name_column:

                st.markdown(
                    f"**{column_name}**"
                )

            with type_column:

                corrected_type = st.selectbox(
                    "Select the correct data type",
                    [
                        "Select a data type"
                    ] + DATA_TYPES,
                    key=(
                        f"type_dropdown_"
                        f"{column_name}"
                    ),
                    label_visibility="collapsed"
                )

            if (
                corrected_type
                != "Select a data type"
            ):

                st.session_state[
                    "type_confirmation_states"
                ][column_name][
                    "selected_type"
                ] = corrected_type

                st.session_state[
                    "type_confirmation_states"
                ][column_name][
                    "state"
                ] = "confirm_correction"

                st.rerun()

        # Confirm the user's corrected type
        elif current_state == "confirm_correction":

            selected_type = confirmation_state[
                "selected_type"
            ]

            (
                name_column,
                type_column,
                yes_column,
                no_column
            ) = st.columns(
                [3, 3, 1, 1],
                vertical_alignment="center"
            )

            with name_column:

                st.markdown(
                    f"**{column_name}**"
                )

            with type_column:

                st.markdown(
                    selected_type
                )

            with yes_column:

                if st.button(
                    "Yes",
                    key=(
                        f"correction_yes_"
                        f"{column_name}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        "confirmed_data_types"
                    ][column_name] = selected_type

                    st.session_state[
                        "type_confirmation_states"
                    ].pop(
                        column_name,
                        None
                    )

                    st.rerun()

            with no_column:

                if st.button(
                    "No",
                    key=(
                        f"correction_no_"
                        f"{column_name}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        "type_confirmation_states"
                    ][column_name][
                        "state"
                    ] = "select_type"

                    st.session_state[
                        "type_confirmation_states"
                    ][column_name][
                        "selected_type"
                    ] = None

                    dropdown_key = (
                        f"type_dropdown_"
                        f"{column_name}"
                    )

                    if (
                        dropdown_key
                        in st.session_state
                    ):
                        del st.session_state[
                            dropdown_key
                        ]

                    st.rerun()

        st.markdown(
            "<div style='height: 8px;'></div>",
            unsafe_allow_html=True
        )

    return False