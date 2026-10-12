import streamlit as st

from pages.home import show_home_page
from pages.analysis import show_analysis_page


st.set_page_config(
    page_title="Clear Frame Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Hide Streamlit sidebar/navigation
st.markdown(
    """
    <style>
        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="collapsedControl"] {
            display: none;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Set Home as the starting page
if "page" not in st.session_state:
    st.session_state.page = "home"

# Display the selected page
if st.session_state.page == "home":
    show_home_page()

elif st.session_state.page == "analysis":
    show_analysis_page()