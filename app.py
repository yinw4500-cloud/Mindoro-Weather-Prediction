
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


# ==========================================
# FILE LOCATIONS
# ==========================================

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


def find_file(candidates):
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


DATA_FILE = find_file(DATA_CANDIDATES)
GZ_FILE = find_file(GZ_CANDIDATES)
MODEL_FILE = find_file(MODEL_CANDIDATES)


# ==========================================
# LOAD DATASET AND MODEL
# ==========================================

@st.cache_data
def load_data(path):

    if path.endswith(".gz"):
        df = pd.read_csv(path, compression="gzip")
    else:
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


# ==========================================
# LOCATION HANDLING
# ==========================================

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

    if "location" in df.columns:

        df["location"] = (
            df["location"]
            .astype("string")
            .str.strip()
        )

        df["location"] = df["location"].replace(
            "",
            pd.NA
        )

    return df


def get_locations(df):

    if "location" not in df.columns:
        return []

    locations = (
        df["location"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    locations = locations[locations != ""]

    return sorted(locations.unique().tolist())


# ==========================================
# CHANGE PASSWORD
# ==========================================

def show_change_password(user):

    st.subheader("Change Password")

    st.write(
        "Update your account password below."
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

                st.warning(
                    "Please complete all fields."
                )

            elif new_password != confirm_password:

                st.error(
                    "New passwords do not match."
                )

            elif len(new_password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            elif new_password == current_password:

                st.warning(
                    "Your new password must be different."
                )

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
        "Welcome to Mindoro Weather Prediction. "
        "This dashboard provides an overview of weather "
        "records across the island of Mindoro."
    )

    total_records = len(df)

    locations = get_locations(df)

    total_locations = len(locations)

    available_features = len([
        feature for feature in FEATURES
        if feature in df.columns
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
        "Available Weather Features",
        available_features
    )

    st.divider()

    st.subheader("Weather Dataset Preview")

    if "location" in df.columns:

        preview = (
            df.groupby(
                "location",
                group_keys=False,
                dropna=False,
                sort=False
            )
            .head(2)
        )

        st.caption(
            "Showing up to two sample records from each location."
        )

        st.dataframe(
            preview,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("All Available Mindoro Locations")

        location_counts = (
            df["location"]
            .fillna("Location not specified")
            .value_counts()
            .rename_axis("Location")
            .reset_index(name="Weather Records")
        )

        st.dataframe(
            location_counts,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "No location column was found in the dataset."
        )

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

    if "location" in df.columns:

        st.subheader("Weather Records by Location")

        location_counts = (
            df["location"]
            .fillna("Location not specified")
            .value_counts()
            .sort_values(ascending=False)
        )

        st.bar_chart(location_counts)

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            st.caption(
                f"Dataset coverage: {valid_dates.min().date()} "
                f"to {valid_dates.max().date()}"
            )


# ==========================================
# WEATHER PREDICTION
# ==========================================

def show_prediction(df, model):

    st.title("🌤️ Weather Prediction")

    st.write(
        "Select a location and enter weather information "
        "to predict whether rain is expected tomorrow."
    )

    if model is None:

        st.error(
            "The trained weather model could not be loaded."
        )

        return

    missing_features = [
        feature for feature in FEATURES
        if feature not in df.columns
    ]

    if missing_features:

        st.error(
            "Missing required features: "
            + ", ".join(missing_features)
        )

        return

    if "location" not in df.columns:

        st.error(
            "Location column is missing from the dataset."
        )

        return

    locations = get_locations(df)

    if not locations:

        st.warning(
            "No locations were found in the dataset."
        )

        return

    selected_location = st.selectbox(
        "Select Mindoro Location",
        locations
    )

    location_data = df[
        df["location"] == selected_location
    ].copy()

    if "date" in location_data.columns:

        location_data = location_data.sort_values(
            "date"
        )

    if location_data.empty:

        st.warning(
            "No weather records available."
        )

        return

    latest_record = location_data.iloc[-1]

    st.subheader(
        f"Weather Information: {selected_location}"
    )

    st.caption(
        "Values are initially filled using the latest "
        "available record for this location."
    )

    values = {}

    labels = {
        "T2M": "Average Temperature (°C)",
        "T2M_MAX": "Maximum Temperature (°C)",
        "T2M_MIN": "Minimum Temperature (°C)",
        "RH2M": "Relative Humidity (%)",
        "PRECTOTCORR": "Corrected Precipitation (mm)",
        "WS10M": "Wind Speed (m/s)"
    }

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
                    labels[feature],
                    value=float(default_value),
                    format="%.2f",
                    key=f"prediction_{feature}"
                )

        predict_button = st.form_submit_button(
            "Generate Weather Prediction",
            use_container_width=True
        )

    if predict_button:

        try:

            input_data = pd.DataFrame(
                [values],
                columns=FEATURES
            )

            prediction = int(
                model.predict(input_data)[0]
            )

            st.divider()

            st.subheader(
                "🌦️ Weather Prediction Result"
            )

            # Get probability values from the model
            probabilities = model.predict_proba(
                input_data
            )[0]

            classes = list(model.classes_)

            probability_dict = {
                int(class_label): float(probability) * 100
                for class_label, probability
                in zip(classes, probabilities)
            }

            rain_probability = probability_dict.get(
                1, 0.0
            )

            no_rain_probability = probability_dict.get(
                0, 0.0
            )

            if prediction == 1:

                st.error(
                    "🌧️ RAIN EXPECTED TOMORROW"
                )

                st.metric(
                    "Rain Probability",
                    f"{rain_probability:.1f}%"
                )

                st.progress(
                    rain_probability / 100
                )

                st.write(
                    "The model predicts that rainfall "
                    "is expected tomorrow in "
                    f"{selected_location}."
                )

            elif prediction == 0:

                st.success(
                    "☀️ NO RAIN EXPECTED TOMORROW"
                )

                st.metric(
                    "No-Rain Probability",
                    f"{no_rain_probability:.1f}%"
                )

                st.progress(
                    no_rain_probability / 100
                )

                st.write(
                    "The model predicts that rainfall "
                    "is not expected tomorrow in "
                    f"{selected_location}."
                )

            else:

                st.warning(
                    f"Unknown prediction class: {prediction}"
                )

                return

            st.divider()

            st.subheader("Prediction Probability")

            col1, col2 = st.columns(2)

            col1.metric(
                "🌧️ Rain",
                f"{rain_probability:.1f}%"
            )

            col2.metric(
                "☀️ No Rain",
                f"{no_rain_probability:.1f}%"
            )

            st.caption(
                "Probability values are estimates produced "
                "by the Random Forest model. They are not "
                "guarantees of actual weather conditions."
            )

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )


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
            .fillna("Location not specified")
            .value_counts()
            .sort_values(ascending=False)
        )

        st.bar_chart(location_counts)

    numeric_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    if numeric_features:

        st.divider()

        st.subheader("Weather Feature Analysis")

        selected_feature = st.selectbox(
            "Select Weather Feature",
            numeric_features
        )

        if "location" in df.columns:

            averages = (
                df.groupby(
                    "location",
                    dropna=False
                )[selected_feature]
                .mean()
                .sort_values(ascending=False)
            )

            averages.index = averages.index.fillna(
                "Location not specified"
            )

            st.bar_chart(averages)

        elif "date" in df.columns:

            trend = df[
                ["date", selected_feature]
            ].dropna()

            trend = trend.set_index("date")

            st.line_chart(trend)

        else:

            st.line_chart(
                df[selected_feature]
            )

        st.subheader("Weather Feature Summary")

        st.dataframe(
            df[numeric_features].describe(),
            use_container_width=True
        )

    if "date" in df.columns and numeric_features:

        st.divider()

        st.subheader("Weather Trends Over Time")

        trend_feature = st.selectbox(
            "Choose a feature for the trend",
            numeric_features,
            key="trend_feature"
        )

        trend_data = df[
            ["date", trend_feature]
        ].dropna()

        trend_data = trend_data.sort_values(
            "date"
        )

        trend_data = trend_data.set_index(
            "date"
        )

        st.line_chart(trend_data)


# ==========================================
# WEATHER RECORDS
# ==========================================

def show_weather_records(df):

    st.title("📋 Weather Records")

    st.write(
        "View and filter the weather records "
        "stored in the dataset."
    )

    filtered_df = df.copy()

    if "location" in df.columns:

        locations = get_locations(df)

        selected_locations = st.multiselect(
            "Select Locations",
            locations,
            default=locations
        )

        filtered_df = filtered_df[
            filtered_df["location"].isin(
                selected_locations
            )
        ]

        st.caption(
            f"{len(selected_locations)} of "
            f"{len(locations)} locations selected."
        )

    if "date" in df.columns:

        valid_dates = filtered_df["date"].dropna()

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

    # Authentication
    if not show_authentication():
        st.stop()

    user = st.session_state.get(
        "current_user"
    )

    if not user:

        st.error(
            "User information not found. Please log in again."
        )

        logout()
        st.stop()

    # Find dataset
    if DATA_FILE:

        selected_data_file = DATA_FILE

    elif GZ_FILE:

        selected_data_file = GZ_FILE

    else:

        st.error(
            "Weather dataset not found."
        )

        st.write("Expected locations:")

        for path in DATA_CANDIDATES + GZ_CANDIDATES:
            st.code(path)

        st.stop()

    # Find model
    if not MODEL_FILE:

        st.error(
            "Trained weather model not found."
        )

        for path in MODEL_CANDIDATES:
            st.code(path)

        st.stop()

    # Load files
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

        st.error(
            "The weather dataset is empty."
        )

        st.stop()

    # Sidebar
    with st.sidebar:

        st.title(
            "🌦️ Mindoro Weather Prediction"
        )

        st.write("Welcome!")

        st.write(
            f"**{user.get('username', 'Teacher')}**"
        )

        st.caption(
            f"Role: {user.get('role', 'user').title()}"
        )

        st.divider()

        page = st.radio(
            "Navigation",
            [
                "🏠 Dashboard",
                "🌤️ Weather Prediction",
                "📊 Analytics",
                "📋 Weather Records",
                "👤 My Account"
            ],
            label_visibility="collapsed"
        )

        st.divider()

        st.caption(
            "Mindoro Weather Prediction System"
        )

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            logout()

    # Page navigation
    if page == "🏠 Dashboard":

        show_dashboard(df)

    elif page == "🌤️ Weather Prediction":

        show_prediction(df, model)

    elif page == "📊 Analytics":

        show_analytics(df)

    elif page == "📋 Weather Records":

        show_weather_records(df)

    elif page == "👤 My Account":

        show_account(user)


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    main()
