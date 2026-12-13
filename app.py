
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
    "T2M": "Average Temperature",
    "T2M_MAX": "Highest Temperature",
    "T2M_MIN": "Lowest Temperature",
    "RH2M": "Humidity",
    "PRECTOTCORR": "Rainfall",
    "WS10M": "Wind Speed"
}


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
# FIND DATASET
# ==========================================

def find_dataset():

    possible_files = [
        os.path.join(BASE_DIR, "data", "mindoro_weather_dataset.csv"),
        os.path.join(BASE_DIR, "mindoro_weather_dataset.csv"),
        os.path.join(BASE_DIR, "datasets", "mindoro_weather_dataset.csv"),
        os.path.join(BASE_DIR, "data", "mindoro_weather_dataset.csv.gz"),
        os.path.join(BASE_DIR, "mindoro_weather_dataset.csv.gz")
    ]

    for file in possible_files:

        if os.path.isfile(file):
            return file

    # Search project folders
    for root, folders, files in os.walk(BASE_DIR):

        folders[:] = [
            folder for folder in folders
            if folder not in [
                ".git",
                ".venv",
                "venv",
                "__pycache__"
            ]
        ]

        for file in files:

            if file.lower() in [
                "mindoro_weather_dataset.csv",
                "mindoro_weather_dataset.csv.gz"
            ]:

                return os.path.join(root, file)

    return None


DATA_FILE = find_dataset()


# ==========================================
# FIND MODEL
# ==========================================

def find_model():

    for path in MODEL_CANDIDATES:

        if os.path.isfile(path):
            return path

    return None


MODEL_FILE = find_model()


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

    # Find location column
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

    # Convert date
    if "date" in df.columns:

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

    # Convert weather information
    for feature in FEATURES:

        if feature in df.columns:

            df[feature] = pd.to_numeric(
                df[feature],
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
# WEATHER CONDITION
# ==========================================

def get_weather_condition(prediction, values):

    if int(prediction) == 1:

        return "🌧️ Rainy"

    rainfall = values["PRECTOTCORR"]
    humidity = values["RH2M"]
    temperature = values["T2M"]

    if rainfall > 0.5 or humidity >= 85:

        return "☁️ Cloudy"

    elif temperature >= 30 and humidity < 75:

        return "☀️ Sunny"

    return "☁️ Cloudy"


# ==========================================
# WEATHER DESCRIPTION
# ==========================================

def get_weather_description(condition):

    descriptions = {

        "🌧️ Rainy":
            "Rain is expected. Bring an umbrella when going outside.",

        "☀️ Sunny":
            "Sunny weather is expected. Enjoy your day and stay hydrated!",

        "☁️ Cloudy":
            "Cloudy skies are expected. There may be a chance of rain."

    }

    return descriptions.get(
        condition,
        "Weather prediction is available."
    )


# ==========================================
# CHANGE PASSWORD
# ==========================================

def show_change_password(user):

    st.subheader("Change Password")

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
        "Welcome to Mindoro Weather Predictions. "
        "Explore weather records across Mindoro."
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Weather Records",
        f"{len(df):,}"
    )

    col2.metric(
        "Total Locations",
        f"{df['location'].nunique():,}"
    )

    st.divider()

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
        "Select your location and let the system "
        "predict the expected weather."
    )

    # Check required features
    missing_features = [
        feature for feature in FEATURES
        if feature not in df.columns
    ]

    if missing_features:

        st.error(
            "Missing dataset information: "
            + ", ".join(missing_features)
        )

        return

    # Get available locations
    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    if not locations:

        st.error("No locations found in the dataset.")

        return

    # Default location
    default_index = next(
        (
            i for i, location in enumerate(locations)
            if location.casefold() == "san jose"
        ),
        0
    )

    selected_location = st.selectbox(
        "Select your location",
        locations,
        index=default_index
    )

    # Filter selected location
    location_data = df[
        df["location"].str.casefold()
        == selected_location.strip().casefold()
    ].copy()

    if location_data.empty:

        st.error(
            f"No weather records found for {selected_location}."
        )

        return

    # Sort records by date
    if "date" in location_data.columns:

        location_data = location_data.sort_values("date")

    # Get latest complete record
    complete_records = location_data.dropna(
        subset=FEATURES
    )

    if complete_records.empty:

        st.error(
            "No complete weather records found for this location."
        )

        return

    latest_record = complete_records.iloc[-1]

    st.divider()

    st.subheader(
        f"Weather Forecast for {selected_location}"
    )

    st.write(
        "Click the button below to see the weather prediction."
    )

    if st.button(
        "🌦️ Predict Weather",
        use_container_width=True,
        type="primary"
    ):

        try:

            # Prepare location and weather information
            input_data = pd.DataFrame(
                [{
                    "location": selected_location,
                    **{
                        feature: float(latest_record[feature])
                        for feature in FEATURES
                    }
                }],
                columns=["location"] + FEATURES
            )

            # Run prediction
            prediction = model.predict(input_data)[0]

            values = {
                feature: float(latest_record[feature])
                for feature in FEATURES
            }

            # Get weather condition
            condition = get_weather_condition(
                prediction,
                values
            )

            description = get_weather_description(
                condition
            )

            st.session_state["weather_result"] = {
                "location": selected_location,
                "condition": condition,
                "description": description
            }

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )

    # Display result
    result = st.session_state.get("weather_result")

    if result and result["location"] == selected_location:

        st.divider()

        st.subheader("Your Weather Prediction")

        st.markdown(
            f"<h1 style='text-align:center;'>{result['condition']}</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<p style='text-align:center;font-size:18px;'>"
            f"{result['description']}</p>",
            unsafe_allow_html=True
        )

        st.info(
            "This prediction is generated by the "
            "Mindoro Weather Prediction machine learning model."
        )


# ==========================================
# ANALYTICS
# ==========================================

def show_analytics(df):

    st.title("📊 Weather Analytics")

    st.subheader("Weather Records by Location")

    st.bar_chart(
        df["location"].value_counts()
    )

    available_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    st.divider()

    st.subheader("Weather Information Analysis")

    selected_feature = st.selectbox(
        "Select Weather Information",
        available_features,
        format_func=lambda x: WEATHER_LABELS[x]
    )

    averages = (
        df.groupby("location")[selected_feature]
        .mean()
        .dropna()
        .sort_values(ascending=False)
    )

    st.bar_chart(averages)


# ==========================================
# WEATHER RECORDS
# ==========================================

def show_weather_records(df):

    st.title("📋 Weather Records")

    st.write(
        "View and filter weather records from the dataset."
    )

    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    selected_locations = st.multiselect(
        "Select Locations",
        locations,
        default=locations
    )

    filtered_df = df[
        df["location"].str.casefold().isin(
            [location.casefold() for location in selected_locations]
        )
    ].copy()

    st.metric(
        "Total Weather Records",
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
        "Manage your account information."
    )

    st.text_input(
        "Username",
        value=user.get("username", ""),
        disabled=True
    )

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

    # Check login
    if not show_authentication():

        st.stop()

    user = st.session_state.get("current_user")

    if not user:

        st.error(
            "User information not found. Please log in again."
        )

        logout()
        st.stop()

    # Check dataset
    if DATA_FILE is None:

        st.error(
            "Weather dataset not found."
        )

        st.write(
            "Please make sure your CSV file is uploaded "
            "to your GitHub repository."
        )

        st.write("Expected file locations:")

        st.code(
            "data/mindoro_weather_dataset.csv"
        )

        st.code(
            "mindoro_weather_dataset.csv"
        )

        st.stop()

    # Check model
    if MODEL_FILE is None:

        st.error(
            "Trained weather model not found."
        )

        st.write(
            "Please train your model using model.py."
        )

        st.stop()

    # Load dataset and model
    try:

        df = load_data(DATA_FILE)

        model = load_model(MODEL_FILE)

    except Exception as error:

        st.error(
            "Unable to load the weather system."
        )

        st.exception(error)
        st.stop()

    if df.empty:

        st.error(
            "The weather dataset is empty."
        )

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
    # DISPLAY PAGES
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
