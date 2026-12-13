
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

    st.markdown(
        """
        ![Mindoro Nature](https://commons.wikimedia.org/wiki/Special:FilePath/Mountain_of_Mindoro_Philippines.jpg)
        """
    )

    st.markdown(
        """
        # 🌦️ Mindoro Weather Prediction
        ### Weather Prediction System for the Island of Mindoro
        """
    )

    st.divider()

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        with st.container():

            st.markdown(
                """
                <div style="
                    background-color: black;
                    color: white;
                    padding: 20px;
                    border-radius: 15px;
                    text-align: center;
                ">
                    <h2 style="color: white;">
                        Mindoro Weather Prediction
                    </h2>
                    <p style="color: white;">
                        Your Account
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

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
                            st.warning("Please enter your username and password.")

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
                                st.error("Invalid username or password.")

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
                            st.error("Password must contain at least 8 characters.")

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
