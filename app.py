
import os
import re
import joblib
import streamlit as st
import pandas as pd

from auth_ui import show_authentication, logout
from auth import change_password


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


# ==========================================
# ALL 26 MINDORO LOCATIONS
# ==========================================

OCCIDENTAL_MINDORO = [
    "Abra de Ilog",
    "Calintaan",
    "Looc",
    "Lubang",
    "Magsaysay",
    "Mamburao",
    "Paluan",
    "Rizal",
    "Sablayan",
    "San Jose",
    "Santa Cruz"
]

ORIENTAL_MINDORO = [
    "Baco",
    "Bansud",
    "Bongabong",
    "Bulalacao",
    "Calapan City",
    "Gloria",
    "Mansalay",
    "Naujan",
    "Pinamalayan",
    "Pola",
    "Puerto Galera",
    "Roxas",
    "San Teodoro",
    "Socorro",
    "Victoria"
]

ALL_MINDORO_LOCATIONS = (
    OCCIDENTAL_MINDORO + ORIENTAL_MINDORO
)


# ==========================================
# FILE CHECKING
# ==========================================

def find_file(candidates):
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


DATA_FILE = find_file(DATA_CANDIDATES)
GZ_FILE = find_file(GZ_CANDIDATES)
MODEL_FILE = find_file(MODEL_CANDIDATES)


# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    return df


@st.cache_resource
def load_model(path):
    return joblib.load(path)


def normalize_location_name(name):

    name = str(name).strip().lower()

    name = re.sub(r"\s+", " ", name)

    aliases = {
        "calapan": "calapan city",
        "sta cruz": "santa cruz",
        "sta. cruz": "santa cruz",
        "abra de ilog": "abra de ilog"
    }

    return aliases.get(name, name)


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
            df = df.rename(columns={name: "location"})
            break

    if "location" in df.columns:

        df["location"] = (
            df["location"]
            .astype(str)
            .str.strip()
        )

        df["_location_key"] = (
            df["location"]
            .apply(normalize_location_name)
        )

    return df


# ==========================================
# WEATHER CONDITION LABEL
# ==========================================

def get_weather_condition(model, values):

    input_data = pd.DataFrame(
        [values],
        columns=FEATURES
    )

    probabilities = model.predict_proba(input_data)[0]

    classes = list(model.classes_)

    if 1 in classes:
        rain_probability = probabilities[classes.index(1)]
    else:
        rain_probability = 0

    rain_percentage = rain_probability * 100

    if rain_probability >= 0.50:

        condition = "Rainy"
        icon = "🌧️"
        description = "Rain is likely tomorrow."

    elif values["RH2M"] >= 75:

        condition = "Cloudy"
        icon = "☁️"
        description = "Rain is less likely, but humidity is high."

    else:

        condition = "Sunny"
        icon = "☀️"
        description = "Rain is less likely based on the model."

    return condition, icon, description, rain_percentage


# ==========================================
# DASHBOARD
# ==========================================

def show_dashboard(df):

    st.title("🌦️ Mindoro Weather Dashboard")

    st.write(
        "Welcome to the Mindoro Weather Prediction System. "
        "Explore weather records and information across "
        "Occidental and Oriental Mindoro."
    )

    total_records = len(df)

    total_locations = (
        df["_location_key"].nunique()
        if "_location_key" in df.columns
        else 0
    )

    available_features = len([
        f for f in FEATURES if f in df.columns
    ])

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Weather Records", f"{total_records:,}")
    col2.metric("Locations in Dataset", total_locations)
    col3.metric("Weather Features", available_features)

    st.divider()

    st.subheader("Weather Dataset Preview")

    if "location" in df.columns:

        preview = df.groupby(
            "_location_key",
            group_keys=False
        ).head(2)

        st.caption(
            "Showing up to two sample records per location."
        )

        st.dataframe(
            preview.drop(columns=["_location_key"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.dataframe(df.head(10), use_container_width=True)

    st.divider()

    st.subheader("Weather Records by Location")

    if "location" in df.columns:

        counts = df["location"].value_counts()

        st.bar_chart(counts)

    st.divider()

    st.subheader("Mindoro Location Verification")

    if "location" in df.columns:

        available = set(df["_location_key"].unique())

        verification = []

        for location in ALL_MINDORO_LOCATIONS:

            key = normalize_location_name(location)

            count = int(
                (df["_location_key"] == key).sum()
            )

            verification.append({
                "Location": location,
                "Province": (
                    "Occidental Mindoro"
                    if location in OCCIDENTAL_MINDORO
                    else "Oriental Mindoro"
                ),
                "Weather Records": count,
                "Status": (
                    "Available" if count > 0 else "Missing"
                )
            })

        verification_df = pd.DataFrame(verification)

        st.dataframe(
            verification_df,
            use_container_width=True,
            hide_index=True
        )

        missing_count = sum(
            1 for item in verification
            if item["Weather Records"] == 0
        )

        if missing_count:
            st.warning(
                f"{missing_count} locations have no matching "
                "records in the loaded dataset."
            )


# ==========================================
# WEATHER PREDICTION
# ==========================================

def show_prediction(df, model):

    st.title("🌤️ Weather Prediction")

    st.write(
        "Select a Mindoro location and enter weather information "
        "to predict the possible weather condition for tomorrow."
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

    if "location" not in df.columns:
        st.error("The dataset has no location column.")
        return

    available_keys = set(df["_location_key"].unique())

    # Keep all 26 locations in the dropdown.
    selected_location = st.selectbox(
        "Select Mindoro Location",
        ALL_MINDORO_LOCATIONS
    )

    selected_key = normalize_location_name(selected_location)

    location_data = df[
        df["_location_key"] == selected_key
    ].copy()

    if location_data.empty:

        st.warning(
            f"No weather records were found for {selected_location}. "
            "Please check your CSV dataset."
        )

        return

    if "date" in location_data.columns:

        location_data["date"] = pd.to_datetime(
            location_data["date"],
            errors="coerce"
        )

        location_data = location_data.sort_values("date")

    latest_record = location_data.iloc[-1]

    st.subheader(f"Weather Information: {selected_location}")

    st.caption(
        "Values are automatically filled using the latest "
        "available weather record for this location."
    )

    labels = {
        "T2M": "Average Temperature (°C)",
        "T2M_MAX": "Maximum Temperature (°C)",
        "T2M_MIN": "Minimum Temperature (°C)",
        "RH2M": "Relative Humidity (%)",
        "PRECTOTCORR": "Precipitation (mm)",
        "WS10M": "Wind Speed (m/s)"
    }

    values = {}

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
                    key=f"prediction_{selected_key}_{feature}"
                )

        submitted = st.form_submit_button(
            "Generate Weather Prediction",
            use_container_width=True
        )

    if submitted:

        try:

            condition, icon, description, probability = (
                get_weather_condition(model, values)
            )

            st.divider()

            st.subheader("Tomorrow's Predicted Weather")

            st.success(
                f"{icon} {condition}"
            )

            st.markdown(
                f"### {icon} {condition} Weather"
            )

            st.write(description)

            st.metric(
                "Probability of Rain",
                f"{probability:.2f}%"
            )

            st.caption(
                "The Rain Probability comes from the trained "
                "machine learning model. Sunny and Cloudy are "
                "estimated labels based on humidity when rain "
                "is not predicted. They are not separate model classes."
            )

        except Exception as error:

            st.error("Unable to generate prediction.")
            st.exception(error)


# ==========================================
# ANALYTICS
# ==========================================

def show_analytics(df):

    st.title("📊 Weather Analytics")

    st.write(
        "Explore weather patterns and compare locations "
        "across Mindoro."
    )

    if "location" in df.columns:

        st.subheader("Weather Records by Location")

        counts = df["location"].value_counts()

        st.bar_chart(counts)

    numeric_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    if not numeric_features:
        st.warning("No numeric weather features available.")
        return

    st.divider()

    st.subheader("Weather Feature Analysis")

    selected_feature = st.selectbox(
        "Select Weather Feature",
        numeric_features
    )

    if "location" in df.columns:

        averages = (
            df.groupby("location")[selected_feature]
            .mean()
            .sort_values(ascending=False)
        )

        st.bar_chart(averages)

    st.subheader("Weather Feature Summary")

    st.dataframe(
        df[numeric_features].describe(),
        use_container_width=True
    )

    if "date" in df.columns:

        st.divider()

        st.subheader("Weather Trends Over Time")

        feature = st.selectbox(
            "Choose Weather Feature",
            numeric_features,
            key="analytics_trend"
        )

        trend = df[["date", feature]].copy()

        trend["date"] = pd.to_datetime(
            trend["date"],
            errors="coerce"
        )

        trend = trend.dropna().sort_values("date")

        if not trend.empty:

            trend = trend.set_index("date")

            st.line_chart(trend)


# ==========================================
# WEATHER RECORDS
# ==========================================

def show_weather_records(df):

    st.title("📋 Weather Records")

    st.write(
        "Search, filter, and download weather records "
        "from your Mindoro dataset."
    )

    filtered_df = df.copy()

    if "location" in df.columns:

        locations = ALL_MINDORO_LOCATIONS

        selected_locations = st.multiselect(
            "Select Locations",
            locations,
            default=locations
        )

        selected_keys = [
            normalize_location_name(location)
            for location in selected_locations
        ]

        filtered_df = filtered_df[
            filtered_df["_location_key"].isin(selected_keys)
        ]

    if "date" in filtered_df.columns:

        filtered_df["date"] = pd.to_datetime(
            filtered_df["date"],
            errors="coerce"
        )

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

    filtered_df = filtered_df.drop(
        columns=["_location_key"],
        errors="ignore"
    )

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
# CHANGE PASSWORD
# ==========================================

def show_change_password(user):

    st.subheader("🔐 Change Password")

    st.write(
        "Update your account password using the form below."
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

            if not all([
                current_password,
                new_password,
                confirm_password
            ]):

                st.warning("Please complete all fields.")

            elif new_password != confirm_password:

                st.error("New passwords do not match.")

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

    if not show_authentication():
        st.stop()

    user = st.session_state.get("current_user")

    if not user:

        st.error(
            "User information not found. Please log in again."
        )

        logout()
        st.stop()

    # Find dataset.

    selected_data_file = DATA_FILE or GZ_FILE

    if not selected_data_file:

        st.error("Weather dataset not found.")

        st.write("Expected dataset locations:")

        for path in DATA_CANDIDATES + GZ_CANDIDATES:
            st.code(path)

        st.stop()

    # Find model.

    if not MODEL_FILE:

        st.error("Trained weather model not found.")

        for path in MODEL_CANDIDATES:
            st.code(path)

        st.stop()

    # Load dataset and model.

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

    if "location" not in df.columns:

        st.error(
            "The dataset does not contain a location column."
        )

        st.stop()

    # SIDEBAR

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

    # PAGE NAVIGATION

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


if __name__ == "__main__":
    main()
