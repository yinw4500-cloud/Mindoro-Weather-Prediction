
import streamlit as st

from auth import (
    register_user,
    authenticate_user,
    initialize_database
)


def show_authentication():

    initialize_database()

    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if "current_user" not in st.session_state:
        st.session_state["current_user"] = None

    if "show_login" not in st.session_state:
        st.session_state["show_login"] = True

    if "registration_message" not in st.session_state:
        st.session_state["registration_message"] = ""

    if st.session_state["authenticated"]:
        return True

    st.markdown("""
    <style>
    .stApp {
        background-image:
            linear-gradient(
                rgba(0, 0, 0, 0.40),
                rgba(0, 0, 0, 0.55)
            ),
            url("https://commons.wikimedia.org/wiki/Special:FilePath/Mountain_of_Mindoro_Philippines.jpg");

        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    /* Solid black panel */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #000000 !important;
        background-color: #000000 !important;
        border: 1px solid #444444 !important;
        border-radius: 15px !important;
        padding: 20px !important;
        opacity: 1 !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: #000000 !important;
        background-color: #000000 !important;
    }

    /* White text */
    div[data-testid="stVerticalBlockBorderWrapper"] h1,
    div[data-testid="stVerticalBlockBorderWrapper"] h2,
    div[data-testid="stVerticalBlockBorderWrapper"] h3,
    div[data-testid="stVerticalBlockBorderWrapper"] p,
    div[data-testid="stVerticalBlockBorderWrapper"] label,
    div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stWidgetLabel"] {
        color: #ffffff !important;
    }

    /* Input fields */
    div[data-testid="stVerticalBlockBorderWrapper"] input {
        background-color: #ffffff !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        border: 1px solid #aaaaaa !important;
    }

    /* Buttons */
    div[data-testid="stVerticalBlockBorderWrapper"] button {
        background-color: #245c43 !important;
        color: #ffffff !important;
        border: none !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] button p {
        color: #ffffff !important;
    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown("")
    st.markdown("")

    st.markdown("""
    <h1 style="text-align:center; color:white;">
        🌦️ Mindoro Weather Prediction
    </h1>

    <p style="text-align:center; color:white;">
        Weather Prediction System for the Island of Mindoro
    </p>
    """, unsafe_allow_html=True)

    st.markdown("")

    left, center, right = st.columns([1, 1.8, 1])

    with center:

        with st.container(border=True):

            st.markdown("""
            <h2 style="text-align:center; color:white;">
                Mindoro Weather Prediction
            </h2>

            <p style="text-align:center; color:white;">
                Your Account
            </p>
            """, unsafe_allow_html=True)

            login_col, register_col = st.columns(2)

            with login_col:
                if st.button("Login", use_container_width=True):
                    st.session_state["show_login"] = True
                    st.rerun()

            with register_col:
                if st.button("Register", use_container_width=True):
                    st.session_state["show_login"] = False
                    st.rerun()

            st.divider()

            if st.session_state["registration_message"]:

                st.success(
                    st.session_state["registration_message"]
                )

                st.session_state["registration_message"] = ""

            if st.session_state["show_login"]:

                st.subheader("Welcome Back")
                st.caption("Log in to your account.")

                with st.form("login_form"):

                    username = st.text_input("Username")

                    password = st.text_input(
                        "Password",
                        type="password"
                    )

                    login_button = st.form_submit_button(
                        "Login to Dashboard",
                        use_container_width=True
                    )

                    if login_button:

                        if not username or not password:

                            st.warning(
                                "Please enter your username and password."
                            )

                        else:

                            user = authenticate_user(
                                username.strip(),
                                password
                            )

                            if user:

                                st.session_state["authenticated"] = True
                                st.session_state["current_user"] = user

                                st.rerun()

                            else:

                                st.error(
                                    "Invalid username or password."
                                )

            else:

                st.subheader("Register Account")
                st.caption("Create your account.")

                with st.form("register_form"):

                    username = st.text_input("Username")

                    password = st.text_input(
                        "Create Password",
                        type="password"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password"
                    )

                    register_button = st.form_submit_button(
                        "Create Account",
                        use_container_width=True
                    )

                    if register_button:

                        if not username or not password or not confirm_password:

                            st.warning("Please complete all fields.")

                        elif password != confirm_password:

                            st.error("Passwords do not match.")

                        elif len(password) < 8:

                            st.error(
                                "Password must contain at least 8 characters."
                            )

                        else:

                            success, message = register_user(
                                username.strip(),
                                password
                            )

                            if success:

                                st.session_state["show_login"] = True

                                st.session_state["registration_message"] = (
                                    "Account created successfully! Please log in."
                                )

                                st.rerun()

                            else:

                                st.error(message)

    return False


def logout():

    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None
    st.session_state["show_login"] = True

    st.rerun()
