
import os
import streamlit as st
import pandas as pd
import joblib

from auth_ui import show_authentication, logout
from auth import change_password


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mindoro Weather Prediction",
    page_icon="🌦️",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_CANDIDATES = [
    os.path.join(BASE_DIR, "data", "mindoro_weather_dataset.csv"),
    os.path.join(BASE_DIR, "mindoro_weather_dataset.csv")
]

GZ_CANDIDATES = [
    os.path.join(BASE_DIR, "data", "mindoro_weather_dataset.csv.gz"),
    os.path.join(BASE_DIR, "mindoro_weather_dataset.csv.gz")
]

MODEL_CANDIDATES = [
    os.path.join(BASE_DIR, "models", "weather_model.pkl"),
    os.path.join(BASE_DIR, "weather_model.pkl")
]

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]

LABELS = {
    "T2M": "Average Temperature (°C)",
    "T2M_MAX": "Maximum Temperature (°C)",
    "T2M_MIN": "Minimum Temperature (°C)",
    "RH2M": "Relative Humidity (%)",
    "PRECTOTCORR": "Rainfall (mm)",
    "WS10M": "Wind Speed (m/s)"
}


# ==========================================
# FILE MANAGEMENT
# ==========================================

def find_file(candidates):
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


DATA_FILE = find_file(DATA_CANDIDATES)
GZ_FILE = find_file(GZ_CANDIDATES)
MODEL_FILE = find_file(MODEL_CANDIDATES)


@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    if "date" in df.columns:
        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

    return df


@st.cache_resource
def load_model(path):
    return joblib.load(path)


def normalize_location_column(df):

    possible_names = [
        "location",
        "Location",
        "LOCATION",
        "municipality",
        "Municipality",
        "city",
        "City"
    ]

    for name in possible_names:
        if name in df.columns:
            if name != "location":
                df = df.rename(
                    columns={name: "location"}
                )
            break

    return df


# ==========================================
# WEATHER CONDITION CLASSIFICATION
# ==========================================

def get_weather_condition(
    rain_prediction,
    temperature,
    humidity,
    rainfall
):

    # The trained model predicts rain or no rain.
    if int(rain_prediction) == 1:
        return "Rainy", "🌧️"

    # Additional descriptions are rule-based.
    if rainfall >= 1:
        return "Cloudy with Rain", "🌦️"

    if humidity >= 85:
        return "Cloudy", "☁️"

    if temperature >= 30 and humidity < 75:
        return "Sunny", "☀️"

    if temperature >= 25:
        return "Partly Cloudy", "🌤️"

    return "Cloudy", "☁️"


def display_weather_condition(
    rain_prediction,
    temperature,
    humidity,
    rainfall
):

    condition, icon = get_weather_condition(
        rain_prediction,
        temperature,
        humidity,
        rainfall
    )

    st.subheader("🌤️ Predicted Weather Condition")

    st.success(f"{icon} {condition}")

    return condition


# ==========================================
# CHANGE PASSWORD
# ==========================================

def show_change_password(user):

    st.subheader("Change Password")

    st.write("Update your account password below.")

    with st.form("change_password_form"):

        current_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Update Password",
            use_container_width=True
        )

        if submitted:

            if not current_password or not new_password or not confirm_password:
                st.warning("Please complete all fields.")

            elif new_password != confirm_password:
                st.error("New passwords do not match.")

            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")

            elif new_password == current_password:
                st.warning("Your new password must be different.")

            else:

                success, message = change_password(
                    user["id"],
                    current_password,
                    new_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)


# ==========================================
# DASHBOARD
# ==========================================

def show_dashboard(df):

    st.title("🌦️ Mindoro Weather Dashboard")

    st.write(
        "Welcome to the Mindoro Weather Prediction System. "
        "View weather records and information across Mindoro."
    )

    total_records = len(df)

    total_locations = (
        df["location"].nunique()
        if "location" in df.columns else 0
    )

    total_features = len([
        f for f in FEATURES if f in df.columns
    ])

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Weather Records",
        f"{total_records:,}"
    )

    col2.metric(
        "Total Locations",
        f"{total_locations:,}"
    )

    col3.metric(
        "Weather Features",
        total_features
    )

    st.divider()

    st.subheader("Weather Dataset Preview")

    if "location" in df.columns:

        preview = df.groupby(
            "location",
            group_keys=False
        ).head(2)

        st.caption(
            "Showing up to two sample records per location."
        )

        st.dataframe(
            preview,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

    if "location" in df.columns:

        st.subheader("Weather Records by Location")

        location_counts = (
            df["location"]
            .value_counts()
            .sort_values(ascending=False)
        )

        st.bar_chart(location_counts)

    if "date" in df.columns:

        dates = df["date"].dropna()

        if not dates.empty:

            st.caption(
                f"Dataset Coverage: {dates.min().date()} "
                f"to {dates.max().date()}"
            )


# ==========================================
# WEATHER PREDICTION
# ==========================================

def show_prediction(df, model):

    st.title("🌤️ Weather Prediction")

    st.write(
        "Select a Mindoro location and enter weather "
        "information to generate a prediction."
    )

    if model is None:
        st.error("Weather model could not be loaded.")
        return

    missing_features = [
        feature for feature in FEATURES
        if feature not in df.columns
    ]

    if missing_features:

        st.error(
            "Missing dataset features: "
            + ", ".join(missing_features)
        )

        return

    # LOCATION SELECTION

    if "location" in df.columns:

        locations = sorted(
            df["location"].dropna().unique().tolist()
        )

        if not locations:
            st.warning("No locations found.")
            return

        selected_location = st.selectbox(
            "Select Mindoro Location",
            locations
        )

        location_data = df[
            df["location"] == selected_location
        ].copy()

    else:

        selected_location = "All Locations"
        location_data = df.copy()

    if "date" in location_data.columns:
        location_data = location_data.sort_values("date")

    if location_data.empty:
        st.warning("No weather records available.")
        return

    latest_record = location_data.iloc[-1]

    st.subheader(
        f"Weather Information: {selected_location}"
    )

    st.caption(
        "Values are initially based on the latest "
        "available weather record."
    )

    values = {}

    # INPUT FORM

    with st.form("prediction_form"):

        col1, col2 = st.columns(2)

        for index, feature in enumerate(FEATURES):

            default_value = pd.to_numeric(
                latest_record[feature],
                errors="coerce"
            )

            if pd.isna(default_value):
                default_value = 0.0

            with col1 if index % 2 == 0 else col2:

                values[feature] = st.number_input(
                    LABELS[feature],
                    value=float(default_value),
                    format="%.2f",
                    key=f"prediction_{feature}"
                )

        predict_button = st.form_submit_button(
            "Generate Weather Prediction",
            use_container_width=True
        )

    # PREDICTION RESULT

    if predict_button:

        try:

            input_data = pd.DataFrame(
                [values],
                columns=FEATURES
            )

            prediction = model.predict(input_data)[0]

            st.divider()

            # DISPLAY WEATHER CONDITION

            condition = display_weather_condition(
                prediction,
                values["T2M"],
                values["RH2M"],
                values["PRECTOTCORR"]
            )

            st.subheader("Weather Details")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Temperature",
                f'{values["T2M"]:.1f} °C'
            )

            col2.metric(
                "Humidity",
                f'{values["RH2M"]:.1f}%'
            )

            col3.metric(
                "Rainfall",
                f'{values["PRECTOTCORR"]:.2f} mm'
            )

            st.info(
                f"Selected Location: {selected_location}"
            )

            st.caption(
                "Rainy or no-rain prediction comes from "
                "the trained Random Forest model. "
                "Sunny, Cloudy, and Partly Cloudy are "
                "additional rule-based descriptions."
            )

        except Exception as error:

            st.error("Prediction failed.")
            st.exception(error)


# ==========================================
# WEATHER ANALYTICS
# ==========================================

def show_analytics(df):

    st.title("📊 Weather Analytics")

    st.write(
        "Explore weather information and trends across Mindoro."
    )

    if "location" in df.columns:

        st.subheader("Location Comparison")

        location_counts = (
            df["location"]
            .value_counts()
            .sort_values(ascending=False)
        )

        st.bar_chart(location_counts)

        st.caption(
            "Number of weather records available "
            "for each location."
        )

    numeric_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    if numeric_features:

        st.divider()

        st.subheader("Weather Feature Analysis")

        selected_feature = st.selectbox(
            "Select Weather Feature",
            numeric_features,
            format_func=lambda x: LABELS.get(x, x)
        )

        if "location" in df.columns:

            averages = (
                df.groupby("location")[selected_feature]
                .mean()
                .sort_values(ascending=False)
            )

            st.bar_chart(averages)

        elif "date" in df.columns:

            trend = df[
                ["date", selected_feature]
            ].dropna()

            trend = trend.set_index("date")

            st.line_chart(trend)

        st.subheader("Weather Feature Summary")

        st.dataframe(
            df[numeric_features].describe(),
            use_container_width=True
        )

    if "date" in df.columns and numeric_features:

        st.divider()

        st.subheader("Weather Trends Over Time")

        trend_feature = st.selectbox(
            "Choose Weather Feature",
            numeric_features,
            key="trend_feature",
            format_func=lambda x: LABELS.get(x, x)
        )

        trend_data = df[
            ["date", trend_feature]
        ].dropna()

        trend_data = trend_data.sort_values("date")
        trend_data = trend_data.set_index("date")

        st.line_chart(trend_data)


# ==========================================
# WEATHER RECORDS
# ==========================================

def show_weather_records(df):

    st.title("📋 Weather Records")

    st.write(
        "Search, filter, view, and download weather records."
    )

    filtered_df = df.copy()

    # LOCATION FILTER

    if "location" in df.columns:

        locations = sorted(
            df["location"].dropna().unique().tolist()
        )

        selected_locations = st.multiselect(
            "Select Locations",
            locations,
            default=locations
        )

        filtered_df = filtered_df[
            filtered_df["location"].isin(selected_locations)
        ]

    # DATE FILTER

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            col1, col2 = st.columns(2)

            with col1:

                start_date = st.date_input(
                    "Start Date",
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date
                )

            with col2:

                end_date = st.date_input(
                    "End Date",
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date
                )

            if start_date > end_date:

                st.error(
                    "Start date cannot be later than end date."
                )

                return

            filtered_df = filtered_df[
                (filtered_df["date"].dt.date >= start_date)
                & (filtered_df["date"].dt.date <= end_date)
            ]

    st.divider()

    st.metric(
        "Filtered Weather Records",
        f"{len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Weather Records",
        data=csv_data,
        file_name="mindoro_weather_records.csv",
        mime="text/csv",
        use_container_width=True
    )


# ==========================================
# MY ACCOUNT
# ==========================================

def show_account(user):

    st.title("👤 My Account")

    st.write(
        "View your account information and manage your password."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.text_input(
            "Username",
            value=user.get("username", ""),
            disabled=True
        )

    with col2:

        st.text_input(
            "Account Role",
            value=user.get("role", "user").title(),
            disabled=True
        )

    st.divider()

    show_change_password(user)


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    # AUTHENTICATION

    if not show_authentication():
        st.stop()

    user = st.session_state.get("current_user")

    if not user:

        st.error(
            "User information not found. Please log in again."
        )

        logout()
        st.stop()

    # FIND WEATHER DATASET

    if DATA_FILE:
        selected_data_file = DATA_FILE

    elif GZ_FILE:
        selected_data_file = GZ_FILE

    else:

        st.error("Weather dataset not found.")

        st.write("Expected dataset locations:")

        for path in DATA_CANDIDATES + GZ_CANDIDATES:
            st.code(path)

        st.stop()

    # FIND TRAINED MODEL

    if not MODEL_FILE:

        st.error("Trained weather model not found.")

        for path in MODEL_CANDIDATES:
            st.code(path)

        st.stop()

    # LOAD DATA AND MODEL

    try:

        df = load_data(selected_data_file)

        df = normalize_location_column(df)

        model = load_model(MODEL_FILE)

    except Exception as error:

        st.error(
            "Unable to load the weather dataset or model."
        )

        st.exception(error)
        st.stop()

    if df.empty:

        st.error("The weather dataset is empty.")
        st.stop()

    # SIDEBAR NAVIGATION

    with st.sidebar:

        st.title("🌦️ Mindoro Weather")

        st.write("Welcome!")

        st.write(
            f"**{user.get('username', 'User')}**"
        )

        st.caption(
            f"Role: {user.get('role', 'user').title()}"
        )

        st.divider()

        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Weather Prediction",
                "Analytics",
                "Weather Records",
                "My Account"
            ]
        )

        st.divider()

        st.caption(
            "Mindoro Weather Prediction System"
        )

        if st.button(
            "Logout",
            use_container_width=True
        ):

            logout()

    # PAGE DISPLAY

    if page == "Dashboard":

        show_dashboard(df)

    elif page == "Weather Prediction":

        show_prediction(df, model)

    elif page == "Analytics":

        show_analytics(df)

    elif page == "Weather Records":

        show_weather_records(df)

    elif page == "My Account":

        show_account(user)


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    main()
