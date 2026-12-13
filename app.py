import streamlit as st
import pandas as pd
import joblib
import os


st.set_page_config(
    page_title="Mindoro Weather Prediction",
    page_icon="🌦️",
    layout="wide"
)

from auth_ui import show_authentication, logout

if not show_authentication():
    st.stop()

current_user = st.session_state.current_user

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(
    BASE_DIR,
    "mindoro_weather_dataset.csv"
)

MODEL_FILE = os.path.join(
    BASE_DIR,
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



@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE, parse_dates=["date"])


@st.cache_resource
def load_model():
    return joblib.load(MODEL_FILE)


# CHECK DATASET
if not os.path.isfile(DATA_FILE):
    st.error("Weather dataset not found.")

    st.write("Expected location:")
    st.code(DATA_FILE)

    st.write("Available project files:")

    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [
            d for d in dirs
            if d not in ["venv", "__pycache__"]
        ]

        for file in files:
            st.write(os.path.relpath(
                os.path.join(root, file),
                BASE_DIR
            ))

    st.stop()


# CHECK MODEL
if not os.path.isfile(MODEL_FILE):
    st.error("Trained model not found.")
    st.code(MODEL_FILE)
    st.stop()


# LOAD DATA AND MODEL
try:
    data = load_data()
    model = load_model()

    st.success("Weather dataset and model loaded successfully!")

except Exception as e:
    st.error("Error loading application files.")
    st.exception(e)
    st.stop()




st.sidebar.title("🌦️ Mindoro Weather AI")
st.sidebar.write("Machine Learning-Based Rainfall Prediction")

st.sidebar.divider()

st.sidebar.write("Logged in as:")
st.sidebar.write(f"👤 {current_user['full_name']}")

st.sidebar.write(f"Role: {current_user['role'].upper()}")

if st.sidebar.button("Logout", use_container_width=True):
    logout()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Rainfall Prediction",
        "Historical Records",
        "Model Information"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Coverage: Oriental and Occidental Mindoro")
st.sidebar.caption("Dataset: NASA POWER")



if page == "Dashboard":

    st.title("🌦️ Mindoro Weather Dashboard")

    st.write(
        "Analyze historical weather conditions "
        "and rainfall patterns across Mindoro."
    )

    total_records = len(data)
    locations = data["location"].nunique()
    avg_temp = data["T2M"].mean()
    avg_rain = data["PRECTOTCORR"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Weather Records", f"{total_records:,}")
    col2.metric("Locations", locations)
    col3.metric("Average Temperature", f"{avg_temp:.1f} °C")
    col4.metric("Average Daily Rainfall", f"{avg_rain:.2f} mm")

    st.divider()

    st.subheader("Weather Data by Location")

    location = st.selectbox(
        "Select Location",
        sorted(data["location"].unique())
    )

    filtered = data[data["location"] == location]

    st.line_chart(
        filtered.set_index("date")["PRECTOTCORR"],
        height=350
    )

    st.subheader("Average Temperature by Location")

    temperature = (
        data.groupby("location")["T2M"]
        .mean()
    )

    st.bar_chart(temperature)

    st.subheader("Recent Weather Records")

    st.dataframe(
        data.sort_values("date", ascending=False).head(20),
        use_container_width=True
    )


elif page == "Rainfall Prediction":

    st.title("🌧️ Rainfall Prediction")

    st.write(
        "Enter today's weather measurements to estimate "
        "whether tomorrow will be rainy."
    )

    location = st.selectbox(
        "Select Mindoro Location",
        [
            "San Jose, Occidental Mindoro",
            "Calapan, Oriental Mindoro"
        ]
    )

    st.subheader("Weather Measurements")

    col1, col2 = st.columns(2)

    with col1:
        temperature = st.number_input(
            "Average Temperature (°C)",
            min_value=-10.0,
            max_value=50.0,
            value=28.0
        )

        max_temp = st.number_input(
            "Maximum Temperature (°C)",
            min_value=-10.0,
            max_value=55.0,
            value=32.0
        )

        min_temp = st.number_input(
            "Minimum Temperature (°C)",
            min_value=-10.0,
            max_value=50.0,
            value=24.0
        )

    with col2:
        humidity = st.number_input(
            "Relative Humidity (%)",
            min_value=0.0,
            max_value=100.0,
            value=80.0
        )

        rainfall = st.number_input(
            "Today's Rainfall (mm)",
            min_value=0.0,
            max_value=500.0,
            value=5.0
        )

        wind = st.number_input(
            "Wind Speed (m/s)",
            min_value=0.0,
            max_value=100.0,
            value=2.0
        )

    if st.button("Predict Tomorrow's Weather", type="primary"):

        if min_temp > temperature or temperature > max_temp:
            st.error("Please check your temperature measurements.")
        else:
            input_data = pd.DataFrame(
                [[
                    temperature,
                    max_temp,
                    min_temp,
                    humidity,
                    rainfall,
                    wind
                ]],
                columns=FEATURES
            )

            prediction = model.predict(input_data)[0]
            probability = model.predict_proba(input_data)[0]

            st.divider()

            st.subheader("Prediction Result")

            if prediction == 1:
                st.success("🌧️ Prediction: Rainy Tomorrow")
            else:
                st.info("☀️ Prediction: Non-Rainy Tomorrow")

            st.metric(
                "Model Confidence for Predicted Class",
                f"{max(probability) * 100:.2f}%"
            )

            st.write("Prediction probabilities:")

            st.write(
                f"Non-rainy: {probability[0] * 100:.2f}%"
            )

            st.write(
                f"Rainy: {probability[1] * 100:.2f}%"
            )

            st.caption(
                "This is a machine learning estimate, not an official "
                "weather forecast. Results depend on the quality and "
                "representativeness of the historical data."
            )


elif page == "Historical Records":

    st.title("📊 Historical Weather Records")

    location = st.selectbox(
        "Choose Location",
        ["All Locations"] + sorted(data["location"].unique())
    )

    if location != "All Locations":
        filtered = data[data["location"] == location]
    else:
        filtered = data.copy()

    st.write("Total records:", len(filtered))

    st.dataframe(
        filtered,
        use_container_width=True
    )

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Weather Records",
        data=csv,
        file_name="mindoro_weather_records.csv",
        mime="text/csv"
    )


elif page == "Model Information":

    st.title("🤖 Machine Learning Model")

    st.write("Algorithm: Random Forest Classifier")
    st.write("Number of Decision Trees: 100")
    st.write("Dataset: NASA POWER")
    st.write("Total Records:", f"{len(data):,}")

    st.divider()

    st.subheader("Chronological Model Evaluation")

    st.metric("Accuracy", "78.92%")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Rainy F1-Score", "0.86")
        st.metric("Rainy Recall", "0.85")

    with col2:
        st.metric("Non-Rainy F1-Score", "0.60")
        st.metric("Non-Rainy Recall", "0.61")

    st.subheader("Confusion Matrix")

    if os.path.exists("reports/confusion_matrix.png"):
        st.image(
            "reports/confusion_matrix.png",
            caption="Chronological Test Evaluation"
        )
    else:
        st.warning("Evaluation graph not found.")

    st.info(
        "The model estimates next-day rainfall categories "
        "based on historical weather patterns. It is not "
        "a substitute for official weather forecasts."
    )
