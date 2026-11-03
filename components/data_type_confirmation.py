
"""
Data Type Confirmation Component

Displays columns whose detected data types require
user confirmation or correction.
"""

import streamlit as st

from components.data_detection import DATA_TYPES


def initialize_type_confirmation(detection_results):
    """Initialize automatic and manual data type confirmation state."""
    if "confirmed_data_types" not in st.session_state:
        st.session_state["confirmed_data_types"] = {}
    if "type_confirmation_states" not in st.session_state:
        st.session_state["type_confirmation_states"] = {}

    for result in detection_results:
        column_name = result["column"]
        detected_type = result["detected_type"]

        if result["auto_accepted"]:
            if column_name not in st.session_state["confirmed_data_types"]:
                st.session_state["confirmed_data_types"][column_name] = detected_type
        elif column_name not in st.session_state["confirmed_data_types"]:
            if column_name not in st.session_state["type_confirmation_states"]:
                st.session_state["type_confirmation_states"][column_name] = {
                    "state": "confirm_assumption",
                    "selected_type": None,
                }


def get_unresolved_columns(detection_results):
    """Return detected columns still requiring confirmation."""
    return [
        result for result in detection_results
        if result["column"] not in st.session_state.get("confirmed_data_types", {})
    ]


def all_data_types_confirmed(detection_results):
    """Return True when every detected column is confirmed."""
    confirmed_types = st.session_state.get("confirmed_data_types", {})
    return all(result["column"] in confirmed_types for result in detection_results)


def show_data_type_confirmation(detection_results, show_interface=True):
    """Check confirmation status and optionally display confirmation controls."""
    initialize_type_confirmation(detection_results)
    unresolved_columns = get_unresolved_columns(detection_results)

    if not unresolved_columns:
        return True
    if not show_interface:
        return False

    st.subheader("Data Type Confirmation")
    st.write("Please confirm the detected data type for the following columns.")

    column_header, type_header, yes_header, no_header = st.columns(
        [3, 3, 1, 1], vertical_alignment="center"
    )
    with column_header:
        st.markdown("**Column**")
    with type_header:
        st.markdown("**Data Type**")

    for result in unresolved_columns:
        column_name = result["column"]
        # Always show the actual best-supported detected type,
        # regardless of whether confidence is below 95%.
        detected_type = result["detected_type"]
        confirmation_state = st.session_state["type_confirmation_states"].setdefault(
            column_name,
            {"state": "confirm_assumption", "selected_type": None},
        )
        current_state = confirmation_state["state"]

        name_column, type_column, yes_column, no_column = st.columns(
            [3, 3, 1, 1], vertical_alignment="center"
        )
        with name_column:
            st.markdown(f"**{column_name}**" if current_state != "confirm_assumption" else column_name)

        if current_state == "confirm_assumption":
            with type_column:
                st.markdown(detected_type)
            with yes_column:
                if st.button("Yes", key=f"type_yes_{column_name}", use_container_width=True):
                    st.session_state["confirmed_data_types"][column_name] = detected_type
                    st.session_state["type_confirmation_states"].pop(column_name, None)
                    st.rerun()
            with no_column:
                if st.button("No", key=f"type_no_{column_name}", use_container_width=True):
                    st.session_state["type_confirmation_states"][column_name]["state"] = "select_type"
                    st.rerun()

        elif current_state == "select_type":
            with type_column:
                corrected_type = st.selectbox(
                    "Select the correct data type",
                    ["Select a data type"] + DATA_TYPES,
                    key=f"type_dropdown_{column_name}",
                    label_visibility="collapsed",
                )
            if corrected_type != "Select a data type":
                confirmation_state["selected_type"] = corrected_type
                confirmation_state["state"] = "confirm_correction"
                st.rerun()

        elif current_state == "confirm_correction":
            selected_type = confirmation_state["selected_type"]
            with type_column:
                st.markdown(selected_type)
            with yes_column:
                if st.button("Yes", key=f"correction_yes_{column_name}", use_container_width=True):
                    st.session_state["confirmed_data_types"][column_name] = selected_type
                    st.session_state["type_confirmation_states"].pop(column_name, None)
                    st.rerun()
            with no_column:
                if st.button("No", key=f"correction_no_{column_name}", use_container_width=True):
                    confirmation_state["state"] = "select_type"
                    confirmation_state["selected_type"] = None
                    dropdown_key = f"type_dropdown_{column_name}"
                    if dropdown_key in st.session_state:
                        del st.session_state[dropdown_key]
                    st.rerun()

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    return False
