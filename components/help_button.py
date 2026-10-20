import streamlit as st


def help_button(title, instructions):
    st.markdown(
        """
        <style>
        /* Position the help button in the top-right of the page.
           It will scroll out of view with the page. */
        div[data-testid="stPopover"] {
            position: absolute !important;
            top: 75px !important;
            right: 35px !important;
            left: auto !important;

            width: 50px !important;
            height: 50px !important;

            z-index: 999999 !important;
        }

        /* Circular help button */
        div[data-testid="stPopover"] button {
            position: absolute !important;
            top: 0 !important;
            right: 0 !important;
            left: auto !important;

            width: 50px !important;
            height: 50px !important;
            min-width: 50px !important;
            min-height: 50px !important;
            max-width: 140px !important;

            padding: 0 !important;
            margin: 0 !important;

            border: 3px solid #0099E6 !important;
            border-radius: 50% !important;

            background: white !important;
            box-shadow: none !important;
        }

        /* Hide Streamlit's dropdown arrow */
        div[data-testid="stPopover"] button svg,
        div[data-testid="stPopover"] button [data-testid="stIconMaterial"],
        div[data-testid="stPopover"] button span:not(:has(p)) {
            display: none !important;
        }

        /* Center the question mark */
        div[data-testid="stPopover"] button p {
            position: absolute !important;

            left: 50% !important;
            top: 50% !important;

            transform: translate(-50%, -50%) !important;

            margin: 0 !important;
            padding: 0 !important;

            color: #0099E6 !important;

            font-size: 28px !important;
            font-weight: 700 !important;
            line-height: 1 !important;
        }

        /* Hover */
        div[data-testid="stPopover"] button:hover {
            background: #F5FBFF !important;
            border-color: #0099E6 !important;
        }

        /* Remove focus/click effects */
        div[data-testid="stPopover"] button:focus,
        div[data-testid="stPopover"] button:active {
            border-color: #0099E6 !important;
            box-shadow: none !important;
        }

        /* Help popup */
        div[data-baseweb="popover"] {
            width: min(500px, 50vw) !important;
            max-width: 50vw !important;
        }

        div[data-baseweb="popover"] > div {
            width: 100% !important;
            max-width: 100% !important;
        }

        /* Keep help text together as a normal paragraph */
        div[data-baseweb="popover"] p {
            line-height: 1.6 !important;
        }

        /* On smaller screens, allow the help popup to use
           more of the available screen width */
        @media (max-width: 900px) {
            div[data-baseweb="popover"] {
                width: 90vw !important;
                max-width: 90vw !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    with st.popover("?"):
        st.subheader(title)
        st.markdown(instructions)