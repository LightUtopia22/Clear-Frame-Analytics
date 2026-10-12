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
        <style>
            .cfa-logo {{
                position: absolute;
                top: -50px;
                left: -50px;
                z-index: 9999;
            }}

            .cfa-logo img {{
                width: 165px;
                height: auto;
                display: block;
            }}
        </style>

        <div class="cfa-logo">
            <a href="/" target="_self">
                <img
                    src="data:image/png;base64,{encoded_logo}"
                    alt="Clear Frame Analytics Home"
                >
            </a>
        </div>
        """,
        unsafe_allow_html=True
    )