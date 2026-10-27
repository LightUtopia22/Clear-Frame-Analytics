import streamlit as st

from pages.home import show_home_page
from pages.analysis import show_analysis_page
from pages.visualization import show_visualization_page


st.set_page_config(
    page_title="Clear Frame Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Hide Streamlit sidebar
st.markdown(
    """
    <style>
    
    /* Main application background */
    [data-testid="stAppViewContainer"] {
        background-color: #F5F5F5;
    }

    /* Main content area */
    [data-testid="stMain"] {
        background-color: #F5F5F5;
    }
    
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


# Set starting page
if "page" not in st.session_state:
    st.session_state.page = "home"


# Home Page
if st.session_state.page == "home":
    show_home_page()


# Analysis Page
elif st.session_state.page == "analysis":
    show_analysis_page()


# Visualization Page
elif st.session_state.page == "visualization":
    show_visualization_page()