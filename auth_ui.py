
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
        st.session_state["show_login"] = False

    if "registration_message" not in st.session_state:
        st.session_state["registration_message"] = ""

    if st.session_state["authenticated"]:
        return True

    st.markdown("""
    <style>
    .stApp {
        background-image:
            linear-gradient(
                rgba(5, 25, 20, 0.60),
                rgba(5, 25, 20, 0.75)
            ),
            url("https://commons.wikimedia.org/wiki/Special:FilePath/Mountain_of_Mindoro_Philippines.jpg");

        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .main .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    .auth-title {
        text-align: center;
        color: white;
        font-size: 40px;
        font-weight: bold;
        text-shadow: 2px 2px 8px black;
    }

    .auth-subtitle {
        text-align: center;
        color: white;
        font-size: 16px;
        margin-bottom: 25px;
        text-shadow: 1px 1px 5px black;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 18px;
        padding: 20px;
    }

    div.stButton > button {
        background-color: #245c43;
        color: white;
        border-radius: 10px;
        border: none;
        height: 45px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background-color: #347b58;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="auth-title">
        🌦️ Mindoro Weather Predictions
    </div>

    <div class="auth-subtitle">
        Weather Prediction System for the Island of Mindoro
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        with st.container(border=True):

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Login", use_container_width=True):
                    st.session_state["show_login"] = True
                    st.rerun()

            with col2:
                if st.button("Register", use_container_width=True):
                    st.session_state["show_login"] = False
                    st.rerun()

            st.divider()

            if st.session_state["show_login"]:

                st.subheader("Welcome Back")

                st.caption("Log in to your account.")

                username = st.text_input(
                    "Username",
                    key="login_username"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                if st.button(
                    "Login to Dashboard",
                    use_container_width=True
                ):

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
                            st.session_state["registration_message"] = ""

                            st.rerun()

                        else:
                            st.error("Invalid username or password.")

            else:

                st.subheader("Create Your Account")

                st.caption(
                    "Register your teacher account to access Mindoro Weather Predictions."
                )

                username = st.text_input(
                    "Username",
                    key="register_username"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    key="register_confirm_password"
                )

                if st.button(
                    "Create Your Account",
                    use_container_width=True
                ):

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

                            st.session_state["registration_message"] = message

                            for key in [
                                "register_username",
                                "register_password",
                                "register_confirm_password"
                            ]:
                                st.session_state.pop(key, None)

                            st.rerun()

                        else:
                            st.error(message)

    if st.session_state["registration_message"]:

        st.success(st.session_state["registration_message"])

        st.session_state["registration_message"] = ""

    return False


def logout():

    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None
    st.session_state["show_login"] = True

    st.rerun()
