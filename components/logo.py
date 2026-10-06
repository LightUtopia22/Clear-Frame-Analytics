'''
Code for adding the CFA logo to all pages
'''

import streamlit as st
import base64
from pathlib import Path


def show_logo():
    logo_path = Path("assets/cfa_logo.png")

    with open(logo_path, "rb") as image_file:
        encoded_logo = base64.b64encode(image_file.read()).decode()

    st.markdown(
        f"""
        <a href="/" target="_self">
            <img
                src="data:image/png;base64,{encoded_logo}"
                width="150"
                alt="Clear Frame Analytics Home"
            >
        </a>
        """,
        unsafe_allow_html=True
    )
