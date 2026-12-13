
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

DATA_FILE = os.path.join(
    BASE_DIR, "data", "mindoro_weather_dataset.csv"
)

MODEL_FILE = os.path.join(
    BASE_DIR, "models", "weather_model.pkl"
)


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
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():

    if not os.path.isfile(DATA_FILE):
        raise FileNotFoundError("Weather dataset not found.")

    df = pd.read_csv(DATA_FILE)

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
            df = df.rename(columns={name: "location"})
            break

    if "location" not in df.columns:
        raise ValueError("Location column not found.")

    df["location"] = df["location"].astype("string").str.strip()

    df = df.dropna(subset=["location"]).copy()

    if "date" in df.columns:
        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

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
def load_model():

    if not os.path.isfile(MODEL_FILE):
        raise FileNotFoundError("Weather model not found.")

    return joblib.load(MODEL_FILE)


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
        "🌧️ Rainy": (
            "Rain is expected. "
            "Bring an umbrella when going outside."
        ),

        "☀️ Sunny": (
            "The weather is expected to be sunny. "
            "Enjoy your day and stay hydrated!"
        ),

        "☁️ Cloudy": (
            "Clouds are expected throughout the day. "
            "There may be a chance of rain."
        )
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
        "Welcome to Mindoro Weather Predictions. "
        "Explore weather records from different locations "
        "across Mindoro."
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

    location_counts = df["location"].value_counts()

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
        "Choose your location to see the predicted weather. "
        "No need to enter weather measurements."
    )

    # Check model and dataset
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
    available_locations = df["location"].dropna().unique().tolist()

    # Match names without assuming every listed municipality exists
    locations = sorted(
        available_locations,
        key=str.casefold
    )

    if not locations:
        st.error("No locations found.")
        return

    # Location selection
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

    # Get only selected location's records
    location_data = df[
        df["location"].str.casefold()
        == selected_location.strip().casefold()
    ].copy()

    if location_data.empty:
        st.error("No weather records found for this location.")
        return

    # Sort records by date
    if "date" in location_data.columns:

        location_data = location_data.sort_values(
            "date"
        )

    # Use the latest complete record
    complete_records = location_data.dropna(
        subset=FEATURES
    )

    if complete_records.empty:
        st.error(
            "No complete weather records are available "
            "for this location."
        )
        return

    latest_record = complete_records.iloc[-1]

    st.divider()

    st.subheader(
        f"Weather Forecast for {selected_location}"
    )

    st.write(
        "Click below to generate your weather prediction."
    )

    # Predict button
    if st.button(
        "🌦️ Predict Weather",
        use_container_width=True,
        type="primary"
    ):

        try:

            # Get selected location and its weather information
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

            # Make prediction
            prediction = model.predict(input_data)[0]

            # Prepare weather information for display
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

            # Save result
            st.session_state["weather_result"] = {
                "location": selected_location,
                "condition": condition,
                "description": description
            }

        except Exception as error:

            st.error(
                f"Unable to generate prediction: {error}"
            )

    # Display prediction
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
            "This is a machine learning prediction based "
            "on the latest available weather record."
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

    st.subheader("Weather Information")

    available_features = [
        feature for feature in FEATURES
        if feature in df.columns
    ]

    selected_feature = st.selectbox(
        "Choose weather information",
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

    locations = sorted(
        df["location"].dropna().unique().tolist(),
        key=str.casefold
    )

    selected_locations = st.multiselect(
        "Select locations",
        locations,
        default=locations
    )

    filtered_df = df[
        df["location"].str.casefold().isin(
            [location.casefold() for location in selected_locations]
        )
    ].copy()

    st.metric(
        "Total Records",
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
        "Download Records",
        data=csv_data,
        file_name="mindoro_weather_records.csv",
        mime="text/csv"
    )


# ==========================================
# MY ACCOUNT
# ==========================================

def show_account(user):

    st.title("👤 My Account")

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
        st.error("Please log in again.")
        logout()
        st.stop()

    # Load dataset
    try:

        df = load_data()
        model = load_model()

    except Exception as error:

        st.error("Unable to load the weather system.")
        st.exception(error)
        st.stop()

    if df.empty:
        st.error("The weather dataset is empty.")
        st.stop()

    # Sidebar
    with st.sidebar:

        st.title("🌦️ Mindoro Weather")

        st.write(
            f"Welcome, **{user.get('username', 'User')}**!"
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

        if st.button(
            "Logout",
            use_container_width=True
        ):
            logout()

    # Display pages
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
