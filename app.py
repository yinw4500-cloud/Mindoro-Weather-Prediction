
import streamlit as st
import pandas as pd
import joblib
import os

from auth_ui import show_authentication, logout
from auth import (
    change_password,
    get_all_users,
    set_user_status,
    get_user
)

st.set_page_config(
    page_title="Mindoro Weather AI",
    page_icon="🌦️",
    layout="wide"
)

DATA_FILE = "data/mindoro_weather_dataset.csv"
MODEL_FILE = "models/weather_model.pkl"

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)


@st.cache_resource
def load_model():
    return joblib.load(MODEL_FILE)


if not show_authentication():
    st.stop()


current_user = st.session_state.current_user

if isinstance(current_user, dict):
    current_user = dict(current_user)
else:
    current_user = dict(current_user)

username = current_user.get("username", "Teacher")
role = current_user.get("role", "user")
user_id = current_user.get("id")


if not os.path.exists(DATA_FILE):
    st.error("Weather dataset not found.")
    st.write("Expected location:", DATA_FILE)
    st.stop()


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load weather dataset: {error}")
    st.stop()


model = None

if os.path.exists(MODEL_FILE):
    try:
        model = load_model()
    except Exception as error:
        st.warning(f"Weather model could not be loaded: {error}")
else:
    st.warning("Weather model not found. Prediction is currently unavailable.")


location_candidates = [
    "location",
    "Location",
    "LOCATION",
    "city",
    "City",
    "municipality",
    "Municipality",
    "province",
    "Province",
    "site",
    "Site"
]

location_column = next(
    (column for column in location_candidates if column in df.columns),
    None
)

date_column = next(
    (column for column in ["date", "Date", "DATE"] if column in df.columns),
    None
)


st.markdown("""
<style>
.stApp {
    background-color: #f5f8f6;
}

h1, h2, h3 {
    color: #245c43;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e0e8e2;
}

div.stButton > button {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


st.sidebar.title("🌦️ Mindoro Weather AI")

st.sidebar.caption("Weather Prediction System")

st.sidebar.divider()

st.sidebar.write(f"**Account:** {username}")

st.sidebar.write(
    f"**Role:** {'Administrator' if role == 'admin' else 'Teacher'}"
)

st.sidebar.divider()


if role == "admin":
    menu_options = [
        "Dashboard",
        "Weather Records",
        "Analytics",
        "Prediction",
        "User Management",
        "My Account"
    ]
else:
    menu_options = [
        "Dashboard",
        "Weather Records",
        "Analytics",
        "Prediction",
        "My Account"
    ]


page = st.sidebar.radio(
    "Navigation",
    menu_options
)

st.sidebar.divider()

if st.sidebar.button("Logout", use_container_width=True):
    logout()


# DASHBOARD

if page == "Dashboard":

    st.title("🌦️ Mindoro Weather Dashboard")

    st.write(
        f"Welcome back, **{username}**! "
        "Here is your weather system overview."
    )

    st.divider()

    total_records = len(df)

    total_columns = len(df.columns)

    total_locations = (
        df[location_column].nunique()
        if location_column
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Weather Records",
        f"{total_records:,}"
    )

    col2.metric(
        "Dataset Columns",
        total_columns
    )

    col3.metric(
        "Locations",
        total_locations if location_column else "N/A"
    )

    col4.metric(
        "Missing Values",
        f"{df.isnull().sum().sum():,}"
    )

    st.divider()

    st.subheader("Weather Dataset Preview")

    st.caption(
        "These are sample records from the weather dataset."
    )

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    if location_column:

        st.subheader("Weather Records by Location")

        location_counts = (
            df[location_column]
            .value_counts()
            .head(15)
        )

        st.bar_chart(location_counts)

    if date_column:

        st.subheader("Weather Data Coverage")

        dates = pd.to_datetime(
            df[date_column],
            errors="coerce"
        ).dropna()

        if not dates.empty:

            col1, col2 = st.columns(2)

            col1.metric(
                "First Recorded Date",
                dates.min().strftime("%B %d, %Y")
            )

            col2.metric(
                "Latest Recorded Date",
                dates.max().strftime("%B %d, %Y")
            )

    st.info(
        "Use the navigation menu to explore weather records, "
        "analytics, and weather predictions."
    )


# WEATHER RECORDS

elif page == "Weather Records":

    st.title("📋 Weather Records")

    st.write(
        "View and search the historical weather information "
        "stored in the dataset."
    )

    st.divider()

    filtered_df = df.copy()

    if location_column:

        locations = sorted(
            filtered_df[location_column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_location = st.selectbox(
            "Select Location",
            ["All Locations"] + locations
        )

        if selected_location != "All Locations":

            filtered_df = filtered_df[
                filtered_df[location_column].astype(str)
                == selected_location
            ]

    col1, col2 = st.columns(2)

    with col1:

        search_text = st.text_input(
            "Search Records",
            placeholder="Enter a value to search..."
        )

    with col2:

        number_of_records = st.selectbox(
            "Records to Display",
            [10, 50, 100, 500, 1000, 10000]
        )

    if search_text:

        mask = filtered_df.astype(str).apply(
            lambda column: column.str.contains(
                search_text,
                case=False,
                na=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[mask]

    st.metric(
        "Matching Weather Records",
        f"{len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df.head(number_of_records),
        use_container_width=True,
        height=450
    )

    st.download_button(
        "Download Weather Records",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="mindoro_weather_records.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Understanding Weather Measurements")

    explanations = {
        "T2M": "Average air temperature measured at 2 meters (°C).",
        "T2M_MAX": "Maximum air temperature (°C).",
        "T2M_MIN": "Minimum air temperature (°C).",
        "RH2M": "Relative humidity in percentage (%).",
        "PRECTOTCORR": "Corrected precipitation or rainfall measurement (mm/day).",
        "WS10M": "Wind speed measured at 10 meters (m/s)."
    }

    for feature, explanation in explanations.items():

        if feature in df.columns:
            st.write(f"**{feature}:** {explanation}")


# ANALYTICS

elif page == "Analytics":

    st.title("📊 Weather Analytics")

    st.write(
        "Explore weather patterns, measurements, "
        "and historical information."
    )

    st.divider()

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if not numeric_columns:

        st.warning("No numerical weather information found.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            selected_feature = st.selectbox(
                "Select Weather Measurement",
                numeric_columns
            )

        with col2:

            chart_type = st.selectbox(
                "Select Chart",
                ["Line Chart", "Bar Chart", "Histogram"]
            )

        st.subheader(
            f"{selected_feature} Analysis"
        )

        chart_data = df[selected_feature].dropna()

        if chart_type == "Line Chart":

            st.line_chart(chart_data.reset_index(drop=True))

        elif chart_type == "Bar Chart":

            st.bar_chart(
                chart_data.value_counts()
                .sort_index()
                .head(50)
            )

        else:

            histogram = pd.cut(
                chart_data,
                bins=20
            ).value_counts().sort_index()

            st.bar_chart(histogram)

        st.divider()

        st.subheader("Weather Measurement Summary")

        summary = df[numeric_columns].describe().T

        st.dataframe(
            summary,
            use_container_width=True
        )

        if location_column:

            st.divider()

            st.subheader("Weather Comparison by Location")

            selected_locations = st.multiselect(
                "Choose Locations",
                sorted(
                    df[location_column]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )
            )

            if selected_locations:

                comparison = df[
                    df[location_column].astype(str)
                    .isin(selected_locations)
                ]

                available_features = [
                    feature
                    for feature in numeric_columns
                    if feature != "YEAR"
                ]

                if available_features:

                    comparison_feature = st.selectbox(
                        "Select Measurement to Compare",
                        available_features
                    )

                    comparison_data = comparison.groupby(
                        location_column
                    )[comparison_feature].mean()

                    st.bar_chart(comparison_data)


# PREDICTION

elif page == "Prediction":

    st.title("🌤️ Weather Prediction")

    st.write(
        "Enter weather measurements below to generate "
        "a prediction using the trained machine learning model."
    )

    st.divider()

    if model is None:

        st.error(
            "Prediction is unavailable because the trained model "
            "could not be loaded."
        )

    else:

        model_features = list(
            getattr(model, "feature_names_in_", FEATURES)
        )

        if len(model_features) != len(FEATURES) or set(model_features) != set(FEATURES):

            st.error(
                "The model's expected input features do not match "
                "the prediction form. Check train_model.py and "
                "the saved weather_model.pkl."
            )

        else:

            st.subheader("Enter Weather Information")

            col1, col2 = st.columns(2)

            with col1:

                temperature = st.number_input(
                    "Average Temperature (°C)",
                    min_value=-20.0,
                    max_value=60.0,
                    value=28.0
                )

                maximum_temperature = st.number_input(
                    "Maximum Temperature (°C)",
                    min_value=-20.0,
                    max_value=60.0,
                    value=32.0
                )

                minimum_temperature = st.number_input(
                    "Minimum Temperature (°C)",
                    min_value=-20.0,
                    max_value=60.0,
                    value=24.0
                )

            with col2:

                humidity = st.number_input(
                    "Relative Humidity (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=75.0
                )

                rainfall = st.number_input(
                    "Precipitation (mm/day)",
                    min_value=0.0,
                    max_value=1000.0,
                    value=5.0
                )

                wind_speed = st.number_input(
                    "Wind Speed (m/s)",
                    min_value=0.0,
                    max_value=100.0,
                    value=3.0
                )

            st.divider()

            if st.button(
                "Generate Weather Prediction",
                use_container_width=True
            ):

                if minimum_temperature > maximum_temperature:

                    st.error(
                        "Minimum temperature cannot be greater "
                        "than maximum temperature."
                    )

                elif not (
                    minimum_temperature <= temperature <= maximum_temperature
                ):

                    st.error(
                        "Average temperature should be between "
                        "the minimum and maximum temperatures."
                    )

                else:

                    input_values = {
                        "T2M": temperature,
                        "T2M_MAX": maximum_temperature,
                        "T2M_MIN": minimum_temperature,
                        "RH2M": humidity,
                        "PRECTOTCORR": rainfall,
                        "WS10M": wind_speed
                    }

                    input_df = pd.DataFrame(
                        [[input_values[feature] for feature in model_features]],
                        columns=model_features
                    )

                    try:

                        prediction = model.predict(input_df)[0]

                        st.success("Prediction generated successfully!")

                        st.subheader("Prediction Result")

                        st.markdown(
                            f"### {prediction}"
                        )

                        if hasattr(model, "predict_proba"):

                            probabilities = model.predict_proba(
                                input_df
                            )[0]

                            classes = model.classes_

                            probability_df = pd.DataFrame({
                                "Weather Class": classes,
                                "Probability (%)": probabilities * 100
                            })

                            st.subheader("Prediction Probabilities")

                            st.bar_chart(
                                probability_df.set_index("Weather Class")
                            )

                            st.dataframe(
                                probability_df,
                                use_container_width=True
                            )

                        st.caption(
                            "Predictions are estimates generated from "
                            "historical data. They are not guaranteed "
                            "actual weather conditions."
                        )

                    except Exception as error:

                        st.error(
                            f"Unable to generate prediction: {error}"
                        )


# USER MANAGEMENT

elif page == "User Management":

    st.title("👥 User Management")

    st.write(
        "Administrator page for managing teacher accounts."
    )

    if role != "admin":

        st.error("You are not authorized to access this page.")

    else:

        st.divider()

        users = get_all_users()

        if users:

            users_df = pd.DataFrame(users)

            total_users = len(users_df)

            active_users = (
                users_df["is_active"] == 1
            ).sum()

            inactive_users = (
                users_df["is_active"] == 0
            ).sum()

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Accounts", total_users)

            col2.metric("Active Accounts", int(active_users))

            col3.metric("Inactive Accounts", int(inactive_users))

            st.divider()

            st.subheader("Registered Accounts")

            display_columns = [
                column
                for column in [
                    "id",
                    "username",
                    "role",
                    "created_at",
                    "is_active"
                ]
                if column in users_df.columns
            ]

            st.dataframe(
                users_df[display_columns],
                use_container_width=True
            )

            st.divider()

            st.subheader("Manage Teacher Account")

            teacher_users = [
                user for user in users
                if user.get("role") == "user"
            ]

            if teacher_users:

                user_options = {
                    f"{user['username']} (ID: {user['id']})": user
                    for user in teacher_users
                }

                selected_user_name = st.selectbox(
                    "Select Teacher",
                    list(user_options.keys())
                )

                selected_user = user_options[selected_user_name]

                status = selected_user["is_active"] == 1

                st.write(
                    f"Current Status: {'Active' if status else 'Inactive'}"
                )

                if status:

                    if st.button(
                        "Deactivate Account",
                        use_container_width=True
                    ):

                        success = set_user_status(
                            selected_user["id"],
                            False
                        )

                        if success:

                            st.success("Teacher account deactivated.")

                            st.rerun()

                        else:

                            st.error("Unable to update account.")

                else:

                    if st.button(
                        "Activate Account",
                        use_container_width=True
                    ):

                        success = set_user_status(
                            selected_user["id"],
                            True
                        )

                        if success:

                            st.success("Teacher account activated.")

                            st.rerun()

                        else:

                            st.error("Unable to update account.")

            else:

                st.info("No teacher accounts registered yet.")

        else:

            st.info("No registered accounts found.")


# MY ACCOUNT

elif page == "My Account":

    st.title("👤 My Account")

    st.write(
        "View your account information and change your password."
    )

    st.divider()

    user_information = get_user(user_id) if user_id else current_user

    if user_information:

        st.subheader("Account Information")

        col1, col2 = st.columns(2)

        with col1:

            st.text_input(
                "Username",
                value=user_information.get("username", ""),
                disabled=True
            )

            st.text_input(
                "Account Role",
                value=user_information.get("role", "user").title(),
                disabled=True
            )

        with col2:

            st.text_input(
                "Account ID",
                value=str(user_information.get("id", "")),
                disabled=True
            )

            st.text_input(
                "Account Status",
                value=(
                    "Active"
                    if user_information.get("is_active", 1) == 1
                    else "Inactive"
                ),
                disabled=True
            )

    st.divider()

    st.subheader("🔐 Change Password")

    st.write(
        "Enter your current password and choose a new password."
    )

    with st.form("change_password_form"):

        current_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_new_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Change Password",
            use_container_width=True
        )

        if submitted:

            if not current_password or not new_password or not confirm_new_password:

                st.error("Please complete all password fields.")

            elif new_password != confirm_new_password:

                st.error("New passwords do not match.")

            elif len(new_password) < 8:

                st.error(
                    "New password must contain at least 8 characters."
                )

            elif current_password == new_password:

                st.error(
                    "Your new password must be different "
                    "from your current password."
                )

            else:

                success, message = change_password(
                    user_id,
                    current_password,
                    new_password
                )

                if success:

                    st.success(message)

                    st.info(
                        "Your password has been updated. "
                        "Please remember your new password."
                    )

                else:

                    st.error(message)

    st.divider()

    st.caption("Mindoro Weather AI | Account Settings")
