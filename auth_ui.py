
import streamlit as st

from auth import (
    register_user,
    authenticate_user,
    initialize_database
)

def show_authentication():

    initialize_database()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if "current_user" not in st.session_state:
        st.session_state.current_user = None

    # Already logged in
    if st.session_state.authenticated:
        return True

    st.markdown(
        "<h1 style='text-align:center;'>🌦️ Mindoro Weather AI</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Mindoro-Wide Weather Prediction System"
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    left, center, right = st.columns([1, 2, 1])

    with center:

        page = st.radio(
            "Account",
            ["Login", "Register"],
            horizontal=True
        )

        if page == "Login":

            st.subheader("Welcome Back")

            username = st.text_input(
                "Username",
                key="login_username"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            if st.button("Login", use_container_width=True):

                if not username or not password:
                    st.warning("Please enter your username and password.")

                else:
                    user = authenticate_user(username, password)

                    if user:
                        st.session_state.authenticated = True
                        st.session_state.current_user = user

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Invalid username or password.")

        else:

            st.subheader("Create Your Account")

            full_name = st.text_input(
                "Full Name",
                key="register_name"
            )

            email = st.text_input(
                "Email Address",
                key="register_email"
            )

            username = st.text_input(
                "Choose Username",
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
                key="register_confirm"
            )

            if st.button("Create Account", use_container_width=True):

                if password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    success, message = register_user(
                        full_name,
                        email,
                        username,
                        password
                    )

                    if success:
                        st.success(message)
                        st.info("You can now log in.")
                    else:
                        st.error(message)

    return False


def logout():

    st.session_state.authenticated = False
    st.session_state.current_user = None

    st.rerun()
