
import streamlit as st

from auth import (
    register_user,
    authenticate_user,
    initialize_database
)


def show_authentication():

    initialize_database()

    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if "current_user" not in st.session_state:
        st.session_state["current_user"] = None

    if "show_login" not in st.session_state:
        st.session_state["show_login"] = False

    # Already logged in
    if st.session_state["authenticated"]:
        return True

    # SYSTEM TITLE
    st.markdown(
        """
        <h1 style="text-align:center;">
            🌦️ Mindoro Weather AI
        </h1>
        <p style="text-align:center;">
            Mindoro-Wide Weather Prediction System
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    left, center, right = st.columns([1, 2, 1])

    with center:

        # LOGIN / REGISTER SELECTOR
        page = st.radio(
            "Select Account",
            ["Login", "Register"],
            index=0 if st.session_state["show_login"] else 1,
            horizontal=True
        )

        # =========================
        # LOGIN PAGE
        # =========================

        if page == "Login":

            st.session_state["show_login"] = True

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

            if st.button(
                "Login",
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

                        st.success("Login successful!")

                        st.rerun()

                    else:

                        st.error(
                            "Invalid username or password."
                        )

        # =========================
        # REGISTRATION PAGE
        # =========================

        else:

            st.session_state["show_login"] = False

            st.subheader("Create Your Account")

            full_name = st.text_input(
                "Full Name",
                key="register_full_name"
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
                key="register_confirm_password"
            )

            if st.button(
                "Create Account",
                use_container_width=True
            ):

                if not all([
                    full_name.strip(),
                    email.strip(),
                    username.strip(),
                    password,
                    confirm_password
                ]):

                    st.error(
                        "Please complete all fields."
                    )

                elif password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                elif len(password) < 8:

                    st.error(
                        "Password must contain at least 8 characters."
                    )

                else:

                    success, message = register_user(
                        full_name.strip(),
                        email.strip(),
                        username.strip(),
                        password
                    )

                    if success:

                        st.session_state["show_login"] = True

                        # Clear registration fields
                        for key in [
                            "register_full_name",
                            "register_email",
                            "register_username",
                            "register_password",
                            "register_confirm_password"
                        ]:
                            st.session_state.pop(key, None)

                        st.success(
                            "Account created successfully! Please log in."
                        )

                        st.rerun()

                    else:

                        st.error(message)

    return False


# =========================
# LOGOUT FUNCTION
# =========================

def logout():

    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None
    st.session_state["show_login"] = True

    st.rerun()
