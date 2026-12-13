
import os
import joblib
import streamlit as st
import pandas as pd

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


# ==========================================
# WEATHER FEATURES
# ==========================================

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]

WEATHER_LABELS = {
    "T2M": "Average Temperature (°C)",
    "T2M_MAX": "Highest Temperature (°C)",
    "T2M_MIN": "Lowest Temperature (°C)",
    "RH2M": "Humidity (%)",
    "PRECTOTCORR": "Rainfall (mm)",
    "WS10M": "Wind Speed (m/s)"
}


# ==========================================
# DATA SOURCE INFORMATION
# ==========================================

DATA_SOURCE = {
    "name": "NASA POWER",
    "description": (
        "NASA Prediction of Worldwide Energy Resources "
        "(POWER) provides meteorological and solar data "
        "for research and other applications."
    ),
    "website": "https://power.larc.nasa.gov/",
    "api": "https://power.larc.nasa.gov/api/",
    "documentation": (
        "https://power.larc.nasa.gov/docs/"
    ),
    "data_access": (
        "https://power.larc.nasa.gov/data-access-viewer/"
    )
}

WEATHER_REFERENCES = {
    "T2M": {
        "name": "Temperature at 2 Meters",
        "description": "Average air temperature measured at 2 meters above the surface.",
        "unit": "°C"
    },
    "T2M_MAX": {
        "name": "Maximum Temperature at 2 Meters",
        "description": "Maximum air temperature measured at 2 meters.",
        "unit": "°C"
    },
    "T2M_MIN": {
        "name": "Minimum Temperature at 2 Meters",
        "description": "Minimum air temperature measured at 2 meters.",
        "unit": "°C"
    },
    "RH2M": {
        "name": "Relative Humidity at 2 Meters",
        "description": "Percentage of moisture in the air.",
        "unit": "%"
    },
    "PRECTOTCORR": {
        "name": "Corrected Precipitation",
        "description": "Corrected total precipitation or rainfall.",
        "unit": "mm/day"
    },
    "WS10M": {
        "name": "Wind Speed at 10 Meters",
        "description": "Wind speed measured 10 meters above the surface.",
        "unit": "m/s"
    }
}


# ==========================================
# FIND FILES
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
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data(path):

    if path.endswith(".gz"):
        df = pd.read_csv(path, compression="gzip")
    else:
        df = pd.read_csv(path)

    df.columns = df.columns.str.strip()

    if "date" in df.columns:

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

    return df


# ==========================================
# LOAD TRAINED MODEL
# ==========================================

@st.cache_resource
def load_model(path):

    return joblib.load(path)


# ==========================================
# NORMALIZE LOCATION
# ==========================================

def normalize_location_column(df):

    df.columns = df.columns.str.strip()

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

            df = df.rename(
                columns={name: "location"}
            )

            break

    if "location" not in df.columns:

        raise ValueError(
            "The dataset does not contain a location column."
        )

    df["location"] = (
        df["location"]
        .astype("string")
        .str.strip()
    )

    df = df.dropna(
        subset=["location"]
    ).copy()

    return df


# ==========================================
# WEATHER CONDITION
# ==========================================

def get_weather_condition(prediction, values):

    if int(prediction) == 1:

        return "🌧️ Rainy"

    humidity = values["RH2M"]
    temperature = values["T2M"]
    rainfall = values["PRECTOTCORR"]

    if rainfall > 0.5 or humidity >= 85:

        return "☁️ Cloudy"

    elif temperature >= 30 and humidity < 75:

        return "☀️ Sunny"

    else:

        return "☁️ Cloudy"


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
# DASHBOARD
# ==========================================

def show_dashboard(df):

    st.title("🌦️ Mindoro Weather Dashboard")

    st.write(
        "Welcome to Mindoro Weather Prediction. "
        "This system analyzes weather information "
        "to help predict possible weather conditions "
        "across the island of Mindoro."
    )

    total_locations = df["location"].nunique()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Locations Covered",
        f"{total_locations:,}"
    )

    col2.metric(
        "Weather Parameters",
        len(FEATURES)
    )

    col3.metric(
        "Data Provider",
        "NASA POWER"
    )

    st.divider()

    st.subheader("About the Weather Data")

    st.write(
        "The system uses six meteorological parameters "
        "for weather analysis and machine learning predictions."
    )

    for feature in FEATURES:

        st.write(
            f"• **{WEATHER_LABELS[feature]}**"
        )

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            st.divider()

            st.subheader("Dataset Coverage")

            col1, col2 = st.columns(2)

            col1.metric(
                "Starting Date",
                str(valid_dates.min().date())
            )

            col2.metric(
                "Ending Date",
                str(valid_dates.max().date())
            )

    st.divider()

    st.info(
        "Visit the Data References page to learn about "
        "the weather data provider, official documentation, "
        "and the sources of the parameters used by this system."
    )


# ==========================================
# WEATHER PREDICTION
# ==========================================

def show_prediction(df, model):

    st.title("🌤️ Weather Prediction")

    st.write(
        "Select a Mindoro location and enter weather "
        "information to predict tomorrow's weather."
    )

    if model is None:

        st.error("Trained weather model not found.")
        return

    missing_features = [
        feature for feature in FEATURES
        if feature not in df.columns
    ]

    if missing_features:

        st.error(
            "Missing weather features: "
            + ", ".join(missing_features)
        )

        return

    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    if not locations:

        st.error("No locations found in the dataset.")
        return

    default_index = next(
        (
            i for i, location in enumerate(locations)
            if location.casefold() == "san jose"
        ),
        0
    )

    selected_location = st.selectbox(
        "Select Mindoro Location",
        locations,
        index=default_index
    )

    location_data = df[
        df["location"].str.casefold()
        == selected_location.strip().casefold()
    ].copy()

    if location_data.empty:

        st.error(
            f"No weather records found for {selected_location}."
        )

        return

    if "date" in location_data.columns:

        location_data = location_data.sort_values("date")

    latest_record = location_data.iloc[-1]

    st.success(
        f"Weather data loaded for {selected_location}."
    )

    st.subheader(
        f"Weather Information: {selected_location}"
    )

    st.caption(
        "The values below come from the latest available "
        "dataset entry. You can change them before predicting."
    )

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
                    WEATHER_LABELS[feature],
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

            prediction = model.predict(input_data)[0]

            condition = get_weather_condition(
                prediction,
                values
            )

            st.divider()

            st.subheader("Prediction Result")

            st.markdown(
                f"## {condition}"
            )

            if int(prediction) == 1:

                st.warning(
                    "The Decision Tree predicts that rain "
                    "may occur tomorrow."
                )

            else:

                st.success(
                    "The Decision Tree predicts that rain "
                    "is unlikely tomorrow."
                )

            if hasattr(model, "predict_proba"):

                probabilities = model.predict_proba(input_data)[0]

                classes = list(model.classes_)

                if 1 in classes:

                    rain_probability = probabilities[
                        classes.index(1)
                    ] * 100

                    st.metric(
                        "Rain Probability",
                        f"{rain_probability:.2f}%"
                    )

            st.caption(
                "The model predicts Rain or No Rain. "
                "Sunny and Cloudy are additional display "
                "categories based on temperature, humidity, "
                "and rainfall."
            )

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )


# ==========================================
# ANALYTICS
# ==========================================

def show_analytics(df):

    st.title("📊 Weather Analytics")

    st.write(
        "Explore weather information and trends across Mindoro."
    )

    numeric_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    if not numeric_features:

        st.warning("No weather features found.")
        return

    st.subheader("Weather Feature Analysis")

    selected_feature = st.selectbox(
        "Select Weather Feature",
        numeric_features,
        format_func=lambda x: WEATHER_LABELS[x]
    )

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

        trend_feature = st.selectbox(
            "Choose Weather Feature",
            numeric_features,
            format_func=lambda x: WEATHER_LABELS[x],
            key="trend_feature"
        )

        trend_data = df[
            ["date", trend_feature]
        ].dropna()

        trend_data = trend_data.sort_values("date")

        trend_data = trend_data.set_index("date")

        st.line_chart(trend_data)


# ==========================================
# DATA REFERENCES
# ==========================================

def show_data_references(df):

    st.title("📚 Data References")

    st.write(
        "This page provides information about the external "
        "weather data sources, documentation, and parameters "
        "used by the Mindoro Weather Prediction System."
    )

    st.divider()

    # --------------------------------------
    # MAIN DATA PROVIDER
    # --------------------------------------

    st.subheader("1. Weather Data Provider")

    st.markdown("### 🛰️ NASA POWER")

    st.write(DATA_SOURCE["description"])

    st.markdown(
        f"**Official Website:** "
        f"[NASA POWER]({DATA_SOURCE['website']})"
    )

    st.markdown(
        f"**API Reference:** "
        f"[NASA POWER API]({DATA_SOURCE['api']})"
    )

    st.markdown(
        f"**Documentation:** "
        f"[Official Documentation]({DATA_SOURCE['documentation']})"
    )

    st.markdown(
        f"**Data Access:** "
        f"[NASA POWER Data Access Viewer]({DATA_SOURCE['data_access']})"
    )

    st.divider()

    # --------------------------------------
    # WEATHER PARAMETERS
    # --------------------------------------

    st.subheader("2. Weather Parameters and References")

    st.write(
        "The following parameters are used as input features "
        "by the machine learning model."
    )

    reference_data = []

    for feature, details in WEATHER_REFERENCES.items():

        reference_data.append({
            "Parameter": feature,
            "Description": details["name"],
            "Meaning": details["description"],
            "Unit": details["unit"]
        })

    reference_df = pd.DataFrame(reference_data)

    st.dataframe(
        reference_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Parameter names and definitions should be checked "
        "against the NASA POWER documentation for the exact "
        "temporal and spatial data configuration used."
    )

    st.markdown(
        "[View NASA POWER Documentation]"
        "(https://power.larc.nasa.gov/docs/)"
    )

    st.divider()

    # --------------------------------------
    # HOW DATA IS USED
    # --------------------------------------

    st.subheader("3. How the Data is Used")

    st.markdown(
        """
        **Dataset**

        The collected weather information is stored in the
        system's CSV dataset.

        **Machine Learning Training**

        The weather parameters are used to train the
        Decision Tree model to classify weather conditions
        into Rain or No Rain.

        **Weather Prediction**

        The latest available weather values for a selected
        location are used as the starting inputs for prediction.

        **Weather Analytics**

        The dataset is used to calculate averages, summaries,
        and weather trends for the covered locations.
        """
    )

    st.divider()

    # --------------------------------------
    # DATASET INFORMATION
    # --------------------------------------

    st.subheader("4. Dataset Information")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Locations Covered",
            f"{df['location'].nunique():,}"
        )

    with col2:

        st.metric(
            "Weather Parameters",
            len([
                feature for feature in FEATURES
                if feature in df.columns
            ])
        )

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            st.write(
                f"**Dataset Date Range:** "
                f"{valid_dates.min().date()} "
                f"to {valid_dates.max().date()}"
            )

    # Show coordinates only if present in dataset

    coordinate_columns = [
        column for column in df.columns
        if column.lower() in [
            "latitude",
            "longitude",
            "lat",
            "lon",
            "long"
        ]
    ]

    if coordinate_columns:

        st.write("**Available Location Coordinates**")

        st.dataframe(
            df[
                ["location"] + coordinate_columns
            ].drop_duplicates(),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # --------------------------------------
    # SOURCE VERIFICATION
    # --------------------------------------

    st.subheader("5. Source Verification")

    st.info(
        "NASA POWER is listed as the intended reference "
        "provider. Verify that the CSV dataset was actually "
        "downloaded from NASA POWER before presenting this "
        "attribution as a confirmed source."
    )

    st.write(
        "For complete documentation, record the original "
        "API request, coordinates, date range, parameters, "
        "temporal resolution, and retrieval date used when "
        "collecting the dataset."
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

    if not show_authentication():

        st.stop()

    user = st.session_state.get("current_user")

    if not user:

        st.error(
            "User information not found. Please log in again."
        )

        logout()
        st.stop()

    # --------------------------------------
    # FIND DATASET
    # --------------------------------------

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

    # --------------------------------------
    # FIND MODEL
    # --------------------------------------

    if not MODEL_FILE:

        st.error("Trained Decision Tree model not found.")

        st.write("Expected model locations:")

        for path in MODEL_CANDIDATES:

            st.code(path)

        st.stop()

    # --------------------------------------
    # LOAD DATA AND MODEL
    # --------------------------------------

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

    # ======================================
    # SIDEBAR
    # ======================================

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
                "Data References",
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

    # ======================================
    # DISPLAY PAGES
    # ======================================

    if page == "Dashboard":

        show_dashboard(df)

    elif page == "Weather Prediction":

        show_prediction(df, model)

    elif page == "Analytics":

        show_analytics(df)

    elif page == "Data References":

        show_data_references(df)

    elif page == "My Account":

        show_account(user)


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    main()
