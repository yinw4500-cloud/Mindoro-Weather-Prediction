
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
# ALL 26 MINDORO LOCATIONS
# ==========================================

MINDORO_LOCATIONS = [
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
    "Santa Cruz",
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


# ==========================================
# DATA SOURCE INFORMATION
# ==========================================

DATA_SOURCE = {
    "name": "NASA POWER",
    "website": "https://power.larc.nasa.gov/",
    "api": "https://power.larc.nasa.gov/api/",
    "documentation": "https://power.larc.nasa.gov/docs/",
    "data_access": "https://power.larc.nasa.gov/data-access-viewer/"
}

WEATHER_REFERENCES = {
    "T2M": {
        "name": "Average Temperature",
        "description": "Air temperature measured at 2 meters.",
        "unit": "°C"
    },
    "T2M_MAX": {
        "name": "Maximum Temperature",
        "description": "Maximum air temperature at 2 meters.",
        "unit": "°C"
    },
    "T2M_MIN": {
        "name": "Minimum Temperature",
        "description": "Minimum air temperature at 2 meters.",
        "unit": "°C"
    },
    "RH2M": {
        "name": "Relative Humidity",
        "description": "Amount of moisture in the air.",
        "unit": "%"
    },
    "PRECTOTCORR": {
        "name": "Corrected Precipitation",
        "description": "Corrected total precipitation.",
        "unit": "mm/day"
    },
    "WS10M": {
        "name": "Wind Speed",
        "description": "Wind speed measured at 10 meters.",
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

        df = pd.read_csv(
            path,
            compression="gzip"
        )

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
# NORMALIZE LOCATION COLUMN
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
# GET LOCATION DATA
# ==========================================

def get_location_data(df, location):

    return df[
        df["location"].str.casefold()
        == location.strip().casefold()
    ].copy()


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

    covered_locations = df["location"].str.casefold().nunique()

    total_records = len(df)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Mindoro Locations",
        len(MINDORO_LOCATIONS)
    )

    col2.metric(
        "Locations with Dataset Records",
        covered_locations
    )

    col3.metric(
        "Weather Parameters",
        len(FEATURES)
    )

    st.divider()

    st.subheader("Mindoro Locations")

    st.write(
        "The system includes all 26 municipalities "
        "and cities of Mindoro."
    )

    location_status = []

    for location in MINDORO_LOCATIONS:

        location_data = get_location_data(
            df,
            location
        )

        location_status.append({
            "Location": location,
            "Data Availability": (
                "Available" if not location_data.empty
                else "No Dataset Records"
            ),
            "Number of Records": len(location_data)
        })

    st.dataframe(
        pd.DataFrame(location_status),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Weather Information")

    st.write(
        "The system uses six weather parameters "
        "for analysis and machine learning predictions."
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
        "Visit Data References to view the weather data "
        "provider, documentation, and parameters used."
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

    # ALWAYS SHOW ALL 26 LOCATIONS

    default_index = MINDORO_LOCATIONS.index("San Jose")

    selected_location = st.selectbox(
        "Select Mindoro Location",
        MINDORO_LOCATIONS,
        index=default_index
    )

    # GET DATA FOR SELECTED LOCATION

    location_data = get_location_data(
        df,
        selected_location
    )

    # CHECK IF LOCATION HAS DATA

    if location_data.empty:

        st.warning(
            f"No weather dataset records are currently "
            f"available for {selected_location}."
        )

        st.info(
            "This location is included in the system, "
            "but prediction requires actual weather data."
        )

        return

    # SORT BY DATE

    if "date" in location_data.columns:

        location_data = location_data.sort_values("date")

    latest_record = location_data.iloc[-1]

    st.success(
        f"Weather data found for {selected_location}."
    )

    if "date" in location_data.columns:

        if pd.notna(latest_record["date"]):

            st.caption(
                f"Latest available record: "
                f"{latest_record['date'].date()}"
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
        "Explore weather information and trends "
        "across all Mindoro locations."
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

    # INCLUDE ALL 26 LOCATIONS

    averages = (
        df.groupby("location")[selected_feature]
        .mean()
    )

    averages.index = averages.index.astype(str)

    averages = averages.reindex(
        MINDORO_LOCATIONS
    )

    st.bar_chart(averages)

    st.caption(
        "Locations without dataset records will appear "
        "without a bar."
    )

    st.divider()

    st.subheader("Weather Feature Summary")

    st.dataframe(
        df[numeric_features].describe(),
        use_container_width=True
    )

    if "date" in df.columns:

        st.divider()

        st.subheader("Weather Trends Over Time")

        selected_location = st.selectbox(
            "Select Location for Weather Trends",
            MINDORO_LOCATIONS,
            key="analytics_location"
        )

        location_data = get_location_data(
            df,
            selected_location
        )

        if location_data.empty:

            st.warning(
                f"No weather data available for {selected_location}."
            )

        else:

            trend_feature = st.selectbox(
                "Choose Weather Feature",
                numeric_features,
                format_func=lambda x: WEATHER_LABELS[x],
                key="trend_feature"
            )

            trend_data = location_data[
                ["date", trend_feature]
            ].dropna()

            trend_data = trend_data.sort_values("date")

            if trend_data.empty:

                st.warning("No trend data available.")

            else:

                trend_data = trend_data.set_index("date")

                st.line_chart(trend_data)


# ==========================================
# DATA REFERENCES
# ==========================================

def show_data_references(df):

    st.title("📚 Data References")

    st.write(
        "View the external weather data provider, "
        "official documentation, and weather parameters "
        "used by the Mindoro Weather Prediction System."
    )

    st.divider()

    # --------------------------------------
    # DATA PROVIDER
    # --------------------------------------

    st.subheader("1. Weather Data Provider")

    st.markdown("### 🛰️ NASA POWER")

    st.write(
        "NASA Prediction of Worldwide Energy Resources "
        "(POWER) provides meteorological and solar data "
        "for research and other applications."
    )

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

    st.subheader("2. Weather Parameters")

    st.write(
        "These are the weather parameters used "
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

    st.dataframe(
        pd.DataFrame(reference_data),
        use_container_width=True,
        hide_index=True
    )

    st.markdown(
        "[NASA POWER Parameter Documentation]"
        "(https://power.larc.nasa.gov/docs/)"
    )

    st.divider()

    # --------------------------------------
    # LOCATION COVERAGE
    # --------------------------------------

    st.subheader("3. Location Coverage")

    st.write(
        "The system includes the following 26 locations "
        "in Mindoro."
    )

    location_status = []

    for location in MINDORO_LOCATIONS:

        location_data = get_location_data(
            df,
            location
        )

        location_status.append({
            "Location": location,
            "Data Available": (
                "Yes" if not location_data.empty else "No"
            ),
            "Records": len(location_data)
        })

    st.dataframe(
        pd.DataFrame(location_status),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # --------------------------------------
    # HOW DATA IS USED
    # --------------------------------------

    st.subheader("4. How the Data is Used")

    st.markdown(
        """
        **Data Collection**

        Weather information is collected and stored
        in the system's CSV dataset.

        **Machine Learning Training**

        The weather parameters are used to train
        the Decision Tree model.

        **Weather Prediction**

        The latest available weather values for the
        selected location are used as prediction inputs.

        **Weather Analytics**

        The dataset is used to calculate averages,
        summaries, and weather trends.
        """
    )

    st.divider()

    # --------------------------------------
    # DATASET INFORMATION
    # --------------------------------------

    st.subheader("5. Dataset Information")

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Dataset Records",
        f"{len(df):,}"
    )

    col2.metric(
        "Locations Included",
        f"{df['location'].str.casefold().nunique():,}"
    )

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            st.write(
                f"**Dataset Date Range:** "
                f"{valid_dates.min().date()} "
                f"to {valid_dates.max().date()}"
            )

    # SHOW COORDINATES IF AVAILABLE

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

        st.subheader("Location Coordinates")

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

    st.subheader("6. Source Verification")

    st.info(
        "NASA POWER is provided as a reference source. "
        "Verify that the actual CSV dataset was collected "
        "from NASA POWER before claiming it as the confirmed "
        "source of all records."
    )

    st.write(
        "For complete source documentation, record "
        "the original API request, coordinates, date range, "
        "parameters, temporal resolution, and retrieval date."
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

    # --------------------------------------
    # AUTHENTICATION
    # --------------------------------------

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
    # LOAD DATASET AND MODEL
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
