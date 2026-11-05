"""Review genuinely missing or unconvertible cells before final cleaning."""

import pandas as pd
import streamlit as st

from components.data_cleaning import clean_dataset


def find_review_issues(
    original_df,
    confirmed_data_types
):
    """
    Identify cells that remain missing after
    safe automatic conversions.
    """
    candidate = clean_dataset(
        original_df,
        confirmed_data_types
    )

    issues = []

    for position in range(len(original_df)):
        for column in original_df.columns:
            if not pd.isna(
                candidate.iloc[position][column]
            ):
                continue

            original = original_df.iloc[position][column]

            originally_missing = pd.isna(original)

            if (
                not originally_missing
                and isinstance(original, str)
            ):
                originally_missing = (
                    original.strip().lower()
                    in {
                        "", "-", "n/a", "na", "n.a.",
                        "null", "none", "nil", "missing"
                    }
                )

            issues.append({
                "row": position,
                "column": column,
                "original": original,
                "kind": (
                    "Missing value"
                    if originally_missing
                    else "Unrecognized value"
                ),
                "data_type": confirmed_data_types.get(
                    column,
                    "Text"
                )
            })

    return issues


def _valid_replacement(value, data_type):
    if not value.strip():
        return False

    probe = pd.DataFrame({
        "value": [value]
    })

    cleaned = clean_dataset(
        probe,
        {"value": data_type}
    )

    return not pd.isna(cleaned.iloc[0, 0])


def show_missing_data_review(
    original_df,
    confirmed_data_types
):
    """
    Render the review interface.

    Return True only when all decisions
    have been saved.
    """
    issues = find_review_issues(
        original_df,
        confirmed_data_types
    )

    if not issues:
        st.session_state[
            "data_review_corrections"
        ] = {}

        st.session_state[
            "data_review_complete"
        ] = True

        return True

    if st.session_state.get(
        "data_review_complete",
        False
    ):
        st.success(
            f"Data review complete: "
            f"{len(issues)} cells reviewed."
        )

        if st.button(
            "Edit missing-data answers",
            key="edit_data_review"
        ):
            st.session_state[
                "data_review_complete"
            ] = False

            st.session_state.pop(
                "formatted_dataset",
                None
            )

            st.rerun()

        return True

    st.subheader(
        "Missing and Invalid Data Review"
    )

    st.write(
        f"{len(issues)} cells need attention. "
        "Values CFA can reliably interpret have "
        "already been converted automatically. "
        "For each remaining cell, choose Yes if "
        "you know the correct value, or No to "
        "leave it blank."
    )

    for number, issue in enumerate(issues):
        row = issue["row"]
        column = issue["column"]
        original = issue["original"]

        display_value = (
            "(blank)"
            if pd.isna(original)
            else str(original)
        )

        st.markdown(
            f"**Row {row + 1} · {column}** "
            f"— {issue['kind']} "
            f"(original: `{display_value}`; "
            f"expected: {issue['data_type']})"
        )

        answer = st.radio(
            "Do you have the correct information "
            "to update this cell? If not, the "
            "cell will be left blank after cleaning.",
            ["Yes", "No"],
            index=None,
            key=f"review_answer_{number}",
            horizontal=True
        )

        if answer == "Yes":
            st.text_input(
                "Corrected value",
                key=f"review_value_{number}"
            )

        st.divider()

    submitted = st.button(
        "Apply Answers and Clean Dataset",
        key="apply_data_review"
    )

    if submitted:
        errors = []
        corrections = {}

        for number, issue in enumerate(issues):
            answer = st.session_state.get(
                f"review_answer_{number}"
            )

            replacement = st.session_state.get(
                f"review_value_{number}",
                ""
            )

            if answer not in ("Yes", "No"):
                errors.append(
                    f"Row {issue['row'] + 1}, "
                    f"{issue['column']}: "
                    "select Yes or No."
                )

            elif answer == "Yes":
                if not _valid_replacement(
                    replacement,
                    issue["data_type"]
                ):
                    errors.append(
                        f"Row {issue['row'] + 1}, "
                        f"{issue['column']}: "
                        f"enter a valid "
                        f"{issue['data_type']} value."
                    )

                else:
                    corrections[
                        (issue["row"], issue["column"])
                    ] = replacement

        if errors:
            for error in errors:
                st.error(error)

        else:
            st.session_state[
                "data_review_corrections"
            ] = corrections

            st.session_state[
                "data_review_complete"
            ] = True

            st.rerun()

    return False


def apply_review_corrections(
    original_df,
    corrections
):
    """
    Apply user-provided replacements to a copy
    before type conversion.
    """
    result = original_df.copy()

    for column in {
        column for _, column in corrections
    }:
        if column in result.columns:
            result[column] = (
                result[column].astype(object)
            )

    for (
        position,
        column
    ), replacement in corrections.items():
        if (
            column in result.columns
            and 0 <= position < len(result)
        ):
            result.iat[
                position,
                result.columns.get_loc(column)
            ] = replacement

    return result