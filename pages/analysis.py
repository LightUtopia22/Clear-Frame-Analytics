
"""
Clear Frame Analytics - Analysis Page

Accepts analysis requests, displays results, and
allows users to inspect the generated analysis plan.
"""

import pandas as pd
import streamlit as st

from components.ai_analysis import (
    analyze_dataset,
    AnalysisError
)


def reset_visualization_state():
    visualization_keys = [
        "visualization_complete",
        "visualization_config",
        "visualization_figure",
        "visualization_chart",
        "visualization_data",
        "generated_chart",
        "generated_figure",
        "chart_type",
        "chart_title",
        "chart_x",
        "chart_y",
        "chart_color",
        "chart_columns"
    ]

    for key in visualization_keys:
        st.session_state.pop(key, None)


def show_analysis_page():

    st.title("Analysis")

    st.write(
        "Enter an analysis request to analyze your "
        "formatted dataset using AI-assisted operations."
    )

    # Validate the formatted dataset.
    df = st.session_state.get("formatted_dataset")

    if not isinstance(df, pd.DataFrame):
        st.warning(
            "No formatted dataset is available. "
            "Please complete the previous steps first."
        )
        return

    # Initialize analysis state.
    if "analysis_complete" not in st.session_state:
        st.session_state["analysis_complete"] = False

    if "analyzed_dataset" not in st.session_state:
        st.session_state["analyzed_dataset"] = None

    if "analysis_plan" not in st.session_state:
        st.session_state["analysis_plan"] = None

    # Analysis request input.
    st.subheader("Enter your analysis request here")

    analysis_request = st.text_area(
        "Describe the analysis you want to perform:",
        height=160,
        placeholder=(
            "Example: Show me the sales of each person "
            "who works in the electronics department."
        ),
        key="analysis_request_input",
        label_visibility="collapsed"
    )

    analyze_button = st.button(
        "Analyze",
        type="primary"
    )

    # Execute analysis.
    if analyze_button:

        st.session_state["analysis_complete"] = False
        st.session_state["analyzed_dataset"] = None
        st.session_state["analysis_plan"] = None
        st.session_state.pop(
            "debug_analysis_plan", None
        )

        if not analysis_request.strip():
            st.warning(
                "Please enter an analysis request."
            )

        else:
            try:
                with st.spinner(
                    "Analyzing your dataset..."
                ):
                    analyzed_df, plan = analyze_dataset(
                        analysis_request,
                        df
                    )

                st.session_state["analyzed_dataset"] = (
                    analyzed_df
                )

                st.session_state["analysis_plan"] = (
                    plan.model_dump(mode="json")
                )

                st.session_state["analysis_complete"] = True

                reset_visualization_state()

                if analyzed_df.empty:
                    st.warning(
                        "The analysis completed, but no "
                        "records matched the requested "
                        "conditions. Check the filter "
                        "values or try rewording your request."
                    )
                else:
                    st.success(
                        "Analysis completed successfully."
                    )

            except AnalysisError as error:
                st.error(str(error))

            except Exception as error:
                st.error(
                    "An unexpected error occurred while "
                    "performing the analysis."
                )
                print(
                    f"Unexpected analysis error: {error}"
                )

    # Display the generated analysis plan.
    debug_plan = st.session_state.get(
        "debug_analysis_plan"
    )

    if debug_plan is not None:
        with st.expander(
            "Generated Analysis Plan",
            expanded=False
        ):
            st.write(
                "These operations were generated from "
                "your analysis request and executed "
                "in the order shown."
            )

            st.json(debug_plan)

    # Display analysis results.
    if st.session_state.get("analysis_complete"):

        analyzed_df = st.session_state.get(
            "analyzed_dataset"
        )

        if isinstance(analyzed_df, pd.DataFrame):

            st.subheader("Analyzed Dataset Preview")

            if analyzed_df.empty:
                st.info(
                    "No records matched the analysis request."
                )
            else:
                st.dataframe(
                    analyzed_df,
                    use_container_width=True,
                    hide_index=True
                )

            st.caption(
                f"Rows: {len(analyzed_df)} | "
                f"Columns: {len(analyzed_df.columns)}"
            )

            st.subheader("Formatted Dataset Preview")

            st.dataframe(
                df,
                use_container_width=True
            )

            st.caption(
                f"Rows: {len(df)} | "
                f"Columns: {len(df.columns)}"
            )

            st.divider()

            if not analyzed_df.empty:
                if st.button(
                    "Continue to Visualization",
                    type="primary"
                ):
                    st.session_state["current_page"] = (
                        "Visualization"
                    )
                    st.rerun()
