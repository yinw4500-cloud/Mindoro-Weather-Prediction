
import os
import base64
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
# FILE PATHS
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

BG_FILE = os.path.join(
    BASE_DIR,
    "mindoro_background.png"
)


# ==========================================
# BACKGROUND IMAGE AND DESIGN
# ==========================================

def set_background():

    if os.path.exists(BG_FILE):

        with open(BG_FILE, "rb") as image_file:

            encoded_image = base64.b64encode(
                image_file.read()
            ).decode()

        st.markdown(
            f"""
            <style>

            /* Main background */

            .stApp {{
                background-image:
                    url("data:image/png;base64,{encoded_image}");

                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            }}

            /* Main content panel */

            [data-testid="stMainBlockContainer"] {{
                background-color: #FFFFFF;
                border-radius: 16px;
                padding: 30px;
                margin-top: 20px;
                margin-bottom: 20px;
            }}

            /* Sidebar */

            [data-testid="stSidebar"] {{
                background-color: #FFFFFF;
            }}

            /* Sidebar text */

            [data-testid="stSidebar"] * {{
                color: #1F2937;
            }}

            /* Main text */

            .stApp {{
                color: #1F2937;
            }}

            /* Headings */

            h1, h2, h3 {{
                color: #163A5F;
            }}

            /* Buttons */

            .stButton > button {{
                border-radius: 8px;
                font-weight: 600;
            }}

            /* Metrics */

            [data-testid="stMetric"] {{
                background-color: #F1F7FC;
                padding: 15px;
                border-radius: 10px;
            }}

            </style>
            """,
            unsafe_allow_html=True
        )

    else:

        st.warning(
            "Background image not found. "
            "Please add mindoro_background.png "
            "beside app.py."
        )


set_background()


# ==========================================
# FEATURES
# ==========================================

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


# ==========================================
# MINDORO LOCATIONS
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
# FILE DETECTION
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

    df = pd.read_csv(path)

    df.columns = df.columns.str.strip()

    if "date" in df.columns:

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

    return df


# ==========================================
# LOAD MODEL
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
# WEATHER CONDITION
# ==========================================

def get_weather_condition(prediction, values):

    prediction = int(prediction)

    if prediction == 1:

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
        "Welcome to Mindoro Weather Predictions. "
        "This dashboard provides an overview of weather "
        "records across the island of Mindoro."
    )

    total_records = len(df)

    total_locations = df["location"].nunique()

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
        len([
            f for f in FEATURES
            if f in df.columns
        ])
    )

    st.divider()

    # ALGORITHM SECTION

    st.subheader("🤖 Algorithm Used")

    st.markdown("""
    ### Random Forest Classifier

    Random Forest is a supervised machine learning
    algorithm that uses multiple decision trees
    to make predictions.

    It analyzes different weather conditions
    to predict whether rain will occur tomorrow.
    """)

    st.markdown("**Weather Features Used:**")

    feature_col1, feature_col2 = st.columns(2)

    with feature_col1:

        st.markdown("""
        - 🌡️ Average Temperature (T2M)
        - 🌡️ Maximum Temperature (T2M_MAX)
        - 🌡️ Minimum Temperature (T2M_MIN)
        """)

    with feature_col2:

        st.markdown("""
        - 💧 Relative Humidity (RH2M)
        - 🌧️ Precipitation (PRECTOTCORR)
        - 💨 Wind Speed (WS10M)
        """)

    st.markdown("**Prediction Output:**")

    result_col1, result_col2 = st.columns(2)

    with result_col1:

        st.warning("🌧️ Rain")

    with result_col2:

        st.success("☀️ No Rain")

    st.caption(
        "The Random Forest model predicts rain or no rain. "
        "Sunny and Cloudy are additional display categories "
        "estimated using the weather values."
    )

    st.divider()

    # DATASET PREVIEW

    st.subheader("Weather Dataset Preview")

    preview = (
        df.groupby(
            "location",
            group_keys=False
        )
        .head(2)
    )

    st.dataframe(
        preview,
        use_container_width=True,
        hide_index=True
    )

    # WEATHER RECORDS BY LOCATION

    st.subheader("Weather Records by Location")

    location_counts = (
        df["location"]
        .value_counts()
        .sort_values(ascending=False)
    )

    st.bar_chart(location_counts)

    if "date" in df.columns:

        valid_dates = df["date"].dropna()

        if not valid_dates.empty:

            st.caption(
                f"Dataset coverage: "
                f"{valid_dates.min().date()} "
                f"to {valid_dates.max().date()}"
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

    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    if not locations:

        st.error(
            "No locations were found in the dataset."
        )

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
            f"No weather records were found for {selected_location}."
        )

        st.write("Available locations:")

        st.write(locations)

        return

    if "date" in location_data.columns:

        location_data = location_data.sort_values(
            "date"
        )

    latest_record = location_data.iloc[-1]

    st.success(
        f"Found {len(location_data):,} weather records "
        f"for {selected_location}."
    )

    st.subheader(
        f"Weather Information: {selected_location}"
    )

    st.caption(
        "Values are initially taken from the latest "
        "available weather record."
    )

    labels = {
        "T2M": "Average Temperature (°C)",
        "T2M_MAX": "Maximum Temperature (°C)",
        "T2M_MIN": "Minimum Temperature (°C)",
        "RH2M": "Relative Humidity (%)",
        "PRECTOTCORR": "Corrected Precipitation (mm)",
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

            prediction = model.predict(
                input_data
            )[0]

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
                    "The model predicts that rain may occur tomorrow."
                )

            else:

                st.success(
                    "The model predicts that rain is unlikely tomorrow."
                )

            st.caption(
                "Sunny and Cloudy are estimated display categories "
                "based on the entered temperature, humidity, "
                "and precipitation. The trained model itself "
                "only predicts rain or no rain."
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

    st.subheader("Location Comparison")

    location_counts = (
        df["location"]
        .value_counts()
        .sort_values(ascending=False)
    )

    st.bar_chart(location_counts)

    numeric_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    if not numeric_features:

        st.warning("No numeric weather features found.")

        return

    st.divider()

    st.subheader("Weather Feature Analysis")

    selected_feature = st.selectbox(
        "Select Weather Feature",
        numeric_features
    )

    averages = (
        df.groupby("location")[selected_feature]
        .mean()
        .sort_values(ascending=False)
    )

    st.bar_chart(averages)

    st.write("Weather Feature Summary")

    st.dataframe(
        df[numeric_features].describe(),
        use_container_width=True
    )

    if "date" in df.columns:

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
        "View, search, and filter the weather records "
        "stored in the dataset."
    )

    filtered_df = df.copy()

    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    selected_locations = st.multiselect(
        "Select Locations",
        locations,
        default=locations
    )

    filtered_df = filtered_df[
        filtered_df["location"].str.casefold().isin(
            [x.casefold() for x in selected_locations]
        )
    ]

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

    # AUTHENTICATION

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

    # DATASET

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

    # MODEL

    if not MODEL_FILE:

        st.error(
            "Trained weather model not found."
        )

        for path in MODEL_CANDIDATES:

            st.code(path)

        st.stop()

    # LOAD FILES

    try:

        df = load_data(
            selected_data_file
        )

        df = normalize_location_column(
            df
        )

        model = load_model(
            MODEL_FILE
        )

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

    # ======================================
    # SIDEBAR NAVIGATION
    # ======================================

    with st.sidebar:

        st.title(
            "🌦️ Mindoro Weather"
        )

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

    # ======================================
    # PAGE ROUTING
    # ======================================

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
