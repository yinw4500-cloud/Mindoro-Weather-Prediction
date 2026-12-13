
import streamlit as st
import pandas as pd
import joblib
import os

from auth_ui import show_authentication, logout
from auth import change_password


st.set_page_config(
    page_title="Mindoro Weather AI",
    page_icon="🌦️",
    layout="wide"
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(
    BASE_DIR,
    "data",
    "mindoro_weather_dataset.csv"
)

MODEL_FILE = os.path.join(
    BASE_DIR,
    "models",
    "weather_model.pkl"
)


FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


if not show_authentication():
    st.stop()


current_user = st.session_state.current_user


@st.cache_data
def load_data():

    return pd.read_csv(
        DATA_FILE,
        parse_dates=["date"]
    )


@st.cache_resource
def load_model():

    return joblib.load(MODEL_FILE)


if not os.path.exists(DATA_FILE):

    st.error("Weather dataset not found.")

    st.code(DATA_FILE)

    st.stop()


if not os.path.exists(MODEL_FILE):

    st.error("Trained weather model not found.")

    st.code(MODEL_FILE)

    st.stop()


try:

    data = load_data()
    model = load_model()

except Exception as error:

    st.error("Unable to load the weather system.")

    st.code(str(error))

    st.stop()


required_columns = FEATURES + [
    "date",
    "location"
]

missing_columns = [
    column for column in required_columns
    if column not in data.columns
]

if missing_columns:

    st.error("Some required columns are missing.")

    st.write(missing_columns)

    st.stop()


locations = sorted(
    data["location"].dropna().unique().tolist()
)


st.sidebar.title("🌦️ Mindoro Weather AI")

st.sidebar.write(
    f"Welcome, {current_user['username']}!"
)

st.sidebar.caption(
    "Weather Prediction System for Mindoro"
)

st.sidebar.divider()


page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Weather Prediction",
        "Weather Analytics",
        "Weather Records",
        "My Account"
    ]
)


st.sidebar.divider()

st.sidebar.info(
    "Explore historical weather data and "
    "predict possible rainfall in Mindoro."
)


if st.sidebar.button(
    "Log Out",
    use_container_width=True
):

    logout()


# DASHBOARD

if page == "Dashboard":

    st.title("🌦️ Mindoro Weather AI")

    st.write(
        "Welcome! This system helps you understand "
        "weather conditions and rainfall patterns "
        "across Oriental and Occidental Mindoro."
    )

    st.divider()

    st.subheader("System Overview")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Weather Records",
            f"{len(data):,}"
        )

        st.caption("Total daily observations.")

    with col2:

        st.metric(
            "Locations Covered",
            len(locations)
        )

        st.caption("Municipalities and cities.")

    with col3:

        start_year = data["date"].dt.year.min()
        end_year = data["date"].dt.year.max()

        st.metric(
            "Years Covered",
            f"{start_year}–{end_year}"
        )

        st.caption("Historical weather period.")

    st.divider()

    st.subheader("Weather Information by Location")

    selected_location = st.selectbox(
        "Select a municipality or city",
        locations,
        key="dashboard_location"
    )

    location_data = data[
        data["location"] == selected_location
    ].sort_values("date")

    latest = location_data.iloc[-1]

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Temperature",
            f"{latest['T2M']:.1f} °C"
        )

    with col2:

        st.metric(
            "Humidity",
            f"{latest['RH2M']:.1f}%"
        )

    with col3:

        st.metric(
            "Wind Speed",
            f"{latest['WS10M']:.1f} m/s"
        )

    st.caption(
        f"Latest available observation: {latest['date'].date()}"
    )

    st.divider()

    st.subheader("Weather Records Preview")

    st.write(
        "Below are two sample records from each location."
    )

    preview_data = (
        data.groupby(
            "location",
            group_keys=False
        )
        .head(2)
    )

    st.dataframe(
        preview_data,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(preview_data):,} records "
        f"from {len(locations)} locations."
    )


# WEATHER PREDICTION

elif page == "Weather Prediction":

    st.title("🌧️ Weather Prediction")

    st.write(
        "Predict whether rainfall may occur tomorrow "
        "based on historical weather observations."
    )

    st.info(
        "Choose a location. The system will use its "
        "latest available historical weather record "
        "to generate a prediction."
    )

    selected_location = st.selectbox(
        "Select Municipality or City",
        locations,
        key="prediction_location"
    )

    location_data = data[
        data["location"] == selected_location
    ].sort_values("date")

    latest = location_data.iloc[-1]

    st.subheader("Weather Information")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Temperature",
            f"{latest['T2M']:.1f} °C"
        )

    with col2:

        st.metric(
            "Humidity",
            f"{latest['RH2M']:.1f}%"
        )

    with col3:

        st.metric(
            "Wind Speed",
            f"{latest['WS10M']:.1f} m/s"
        )

    st.caption(
        f"Observation date: {latest['date'].date()}"
    )

    st.divider()

    st.subheader("Generate Prediction")

    if st.button(
        "🔍 Predict Rainfall",
        use_container_width=True
    ):

        try:

            input_data = pd.DataFrame(
                [[latest[feature] for feature in FEATURES]],
                columns=FEATURES
            )

            prediction = model.predict(input_data)[0]

            st.subheader("Prediction Result")

            if prediction == 1:

                st.warning(
                    "🌧️ Rainfall is predicted."
                )

                st.write(
                    "The model classified the weather "
                    "conditions as likely to have rainfall."
                )

            else:

                st.success(
                    "☀️ No significant rainfall is predicted."
                )

                st.write(
                    "The model classified the weather "
                    "conditions as unlikely to have rainfall."
                )

            if hasattr(model, "predict_proba"):

                probabilities = model.predict_proba(
                    input_data
                )[0]

                classes = list(model.classes_)

                if 1 in classes:

                    rain_probability = (
                        probabilities[classes.index(1)] * 100
                    )

                    st.metric(
                        "Estimated Rainfall Probability",
                        f"{rain_probability:.2f}%"
                    )

                    st.progress(
                        float(rain_probability / 100)
                    )

                    st.caption(
                        "This is the model's estimated probability, "
                        "not a guaranteed chance of rain."
                    )

        except Exception as error:

            st.error("Prediction failed.")

            st.code(str(error))

    st.divider()

    st.caption(
        "Note: This system uses historical observations "
        "and does not provide live weather forecasts."
    )


# WEATHER ANALYTICS

elif page == "Weather Analytics":

    st.title("📊 Weather Analytics")

    st.write(
        "View charts that explain temperature, humidity, "
        "and rainfall patterns across Mindoro."
    )

    selected_location = st.selectbox(
        "Select Location",
        locations,
        key="analytics_location"
    )

    filtered_data = data[
        data["location"] == selected_location
    ].sort_values("date")

    st.subheader(
        f"Weather Trends in {selected_location}"
    )

    st.write("Average Temperature (°C)")

    st.line_chart(
        filtered_data.set_index("date")["T2M"]
    )

    st.write("Relative Humidity (%)")

    st.line_chart(
        filtered_data.set_index("date")["RH2M"]
    )

    st.write("Recorded Rainfall (mm)")

    st.line_chart(
        filtered_data.set_index("date")["PRECTOTCORR"]
    )

    st.divider()

    st.subheader("Weather Summary")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Average Temperature",
            f"{filtered_data['T2M'].mean():.2f} °C"
        )

    with col2:

        st.metric(
            "Average Humidity",
            f"{filtered_data['RH2M'].mean():.2f}%"
        )

    with col3:

        st.metric(
            "Total Recorded Rainfall",
            f"{filtered_data['PRECTOTCORR'].sum():.2f} mm"
        )

    st.caption(
        "These values summarize the historical records "
        "of the selected location."
    )


# WEATHER RECORDS

elif page == "Weather Records":

    st.title("📁 Historical Weather Records")

    st.write(
        "Browse historical weather observations "
        "from all municipalities and cities in Mindoro."
    )

    selected_location = st.selectbox(
        "Filter by Location",
        ["All Locations"] + locations,
        key="records_location"
    )

    filtered_data = data.copy()

    if selected_location != "All Locations":

        filtered_data = filtered_data[
            filtered_data["location"] == selected_location
        ]

    st.subheader("Search by Date")

    search_date = st.date_input(
        "Select a date",
        value=None,
        key="records_date"
    )

    if search_date is not None:

        filtered_data = filtered_data[
            filtered_data["date"].dt.date == search_date
        ]

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Records Found",
            f"{len(filtered_data):,}"
        )

    with col2:

        st.metric(
            "Locations Shown",
            filtered_data["location"].nunique()
        )

    st.divider()

    st.subheader("Weather Data Table")

    st.dataframe(
        filtered_data,
        use_container_width=True,
        hide_index=True,
        height=500
    )

    csv = filtered_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Weather Records",
        data=csv,
        file_name="mindoro_weather_records.csv",
        mime="text/csv"
    )

    st.caption(
        "Each row represents one daily weather observation."
    )


# MY ACCOUNT

elif page == "My Account":

    st.title("👤 My Account")

    st.write(
        "View your account information and manage your password."
    )

    st.divider()

    st.subheader("Account Information")

    st.text_input(
        "Username",
        value=current_user["username"],
        disabled=True
    )

    st.text_input(
        "Account Type",
        value=current_user["role"].capitalize(),
        disabled=True
    )

    st.success(
        "Your account is currently logged in."
    )

    st.divider()

    st.subheader("🔒 Change Password")

    st.write(
        "You can change your password anytime. "
        "Enter your current password and choose a new one."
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

        update_button = st.form_submit_button(
            "Update Password",
            use_container_width=True
        )

        if update_button:

            if not current_password or not new_password or not confirm_password:

                st.warning(
                    "Please complete all password fields."
                )

            elif new_password != confirm_password:

                st.error(
                    "New passwords do not match."
                )

            elif len(new_password) < 8:

                st.error(
                    "Your new password must contain at least 8 characters."
                )

            elif current_password == new_password:

                st.warning(
                    "Your new password must be different from your current password."
                )

            else:

                success, message = change_password(
                    current_user["id"],
                    current_password,
                    new_password
                )

                if success:

                    st.success(message)

                    st.info(
                        "You can now use your new password "
                        "the next time you log in."
                    )

                else:

                    st.error(message)

    st.divider()

    st.caption(
        "Mindoro Weather AI | Weather Prediction System"
    )
