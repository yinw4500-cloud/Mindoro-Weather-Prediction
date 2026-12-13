
import streamlit as st

from auth import (
    register_user,
    authenticate_user,
    initialize_database
)


# ==========================================
# AUTHENTICATION
# ==========================================

def show_authentication():

    initialize_database()

    # Initialize session variables
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if "current_user" not in st.session_state:
        st.session_state["current_user"] = None

    if "show_login" not in st.session_state:
        st.session_state["show_login"] = True

    if "registration_message" not in st.session_state:
        st.session_state["registration_message"] = ""

    # Skip login if already authenticated
    if st.session_state["authenticated"]:
        return True

    # ======================================
    # LOGIN PAGE DESIGN
    # ======================================

    st.markdown("""
    <style>

    .stApp {
        background-image:
            linear-gradient(
                rgba(0, 0, 0, 0.35),
                rgba(0, 0, 0, 0.45)
            ),
            url("https://commons.wikimedia.org/wiki/Special:FilePath/Mount_Halcon.jpg");

        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .st-key-auth_panel {
        background-color: #173B2D !important;
        background-image: none !important;
        padding: 25px !important;
        border: 1px solid #315B45 !important;
        border-radius: 15px !important;
    }

    .st-key-auth_panel [data-testid="stVerticalBlock"] {
        background-color: #173B2D !important;
        background-image: none !important;
    }

    .st-key-auth_panel h1,
    .st-key-auth_panel h2,
    .st-key-auth_panel h3,
    .st-key-auth_panel p,
    .st-key-auth_panel label,
    .st-key-auth_panel [data-testid="stWidgetLabel"] {
        color: white !important;
    }

    .st-key-auth_panel input {
        background-color: white !important;
        color: black !important;
        -webkit-text-fill-color: black !important;
        border: 1px solid #AAAAAA !important;
    }

    .st-key-auth_panel button {
        background-color: #245C43 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
    }

    .st-key-auth_panel button p {
        color: white !important;
    }

    .st-key-auth_panel button:hover {
        background-color: #347B58 !important;
    }

    .st-key-auth_panel hr {
        border-color: #557563 !important;
    }

    </style>
    """, unsafe_allow_html=True)

    # ======================================
    # PAGE TITLE
    # ======================================

    st.markdown("")
    st.markdown("")

    st.markdown("""
    <h1 style="
        text-align:center;
        color:white;
        text-shadow:2px 2px 6px black;
    ">
        🌦️ Mindoro Weather Prediction
    </h1>

    <p style="
        text-align:center;
        color:white;
        font-size:16px;
        text-shadow:1px 1px 5px black;
    ">
        Weather Prediction System for the Island of Mindoro
    </p>
    """, unsafe_allow_html=True)

    st.markdown("")

    # ======================================
    # CENTER LOGIN PANEL
    # ======================================

    left, center, right = st.columns([1, 1.8, 1])

    with center:

        with st.container(key="auth_panel"):

            st.markdown("""
            <h2 style="text-align:center; color:white;">
                Mindoro Weather Prediction
            </h2>

            <p style="text-align:center; color:white;">
                Your Account
            </p>
            """, unsafe_allow_html=True)

            # Login and Register buttons
            login_col, register_col = st.columns(2)

            with login_col:

                if st.button(
                    "Login",
                    use_container_width=True
                ):

                    st.session_state["show_login"] = True
                    st.rerun()

            with register_col:

                if st.button(
                    "Register",
                    use_container_width=True
                ):

                    st.session_state["show_login"] = False
                    st.rerun()

            st.divider()

            # ==================================
            # REGISTRATION MESSAGE
            # ==================================

            if st.session_state["registration_message"]:

                st.success(
                    st.session_state["registration_message"]
                )

                st.session_state["registration_message"] = ""

            # ==================================
            # LOGIN FORM
            # ==================================

            if st.session_state["show_login"]:

                st.subheader("Welcome Back")

                st.caption("Log in to your account.")

                with st.form("login_form"):

                    username = st.text_input(
                        "Username"
                    )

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

            # ==================================
            # REGISTRATION FORM
            # ==================================

            else:

                st.subheader("Register Account")

                st.caption("Create your teacher account.")

                with st.form("register_form"):

                    username = st.text_input(
                        "Username"
                    )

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

                            st.warning(
                                "Please complete all fields."
                            )

                        elif password != confirm_password:

                            st.error(
                                "Passwords do not match."
                            )

                        elif len(username.strip()) < 3:

                            st.error(
                                "Username must be at least 3 characters."
                            )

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


# ==========================================
# LOGOUT
# ==========================================

def logout():

    st.session_state["authenticated"] = False

    st.session_state["current_user"] = None

    st.session_state["show_login"] = True

    st.rerun()
