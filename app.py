
import os
import joblib
import streamlit as st
import pandas as pd
import json
from datetime import date, timedelta
from urllib.parse import urlencode
from urllib.request import urlopen

from auth_ui import show_authentication, logout
from auth import change_password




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

WEATHER_LABELS = {
    "T2M": "Average Temperature (°C)",
    "T2M_MAX": "Highest Temperature (°C)",
    "T2M_MIN": "Lowest Temperature (°C)",
    "RH2M": "Humidity (%)",
    "PRECTOTCORR": "Rainfall (mm)",
    "WS10M": "Wind Speed (m/s)"
}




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



@st.cache_resource
def load_model(path):

    return joblib.load(path)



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




def get_location_data(df, location):

    return df[
        df["location"].str.casefold()
        == location.strip().casefold()
    ].copy()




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



@st.cache_data(ttl=86400)
def get_location_coordinates(location):
    """Find the coordinates of a Mindoro municipality using Open-Meteo."""
    import json
    from urllib.parse import urlencode
    from urllib.request import urlopen

    params = urlencode({
        "name": location,
        "count": 10,
        "language": "en",
        "format": "json"
    })

    url = f"https://geocoding-api.open-meteo.com/v1/search?{params}"

    with urlopen(url, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))

    places = result.get("results", [])

    for place in places:
        if (
            place.get("country_code") == "PH"
            and place.get("name", "").casefold() == location.casefold()
        ):
            return place["latitude"], place["longitude"]

    for place in places:
        if place.get("country_code") == "PH":
            return place["latitude"], place["longitude"]

    raise ValueError(f"Coordinates not found for {location}, Philippines.")


@st.cache_data(ttl=1800)
def get_weekly_forecast(location):
    """Get the next complete Monday-to-Sunday forecast for a location."""
    import json
    from datetime import timedelta
    from zoneinfo import ZoneInfo
    from datetime import datetime
    from urllib.parse import urlencode
    from urllib.request import urlopen

    latitude, longitude = get_location_coordinates(location)

    today = datetime.now(ZoneInfo("Asia/Manila")).date()
    days_until_monday = (7 - today.weekday()) % 7
    monday = today + timedelta(days=days_until_monday)
    sunday = monday + timedelta(days=6)

    params = urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_sum,precipitation_probability_max,"
            "wind_speed_10m_max"
        ),
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
        "timezone": "Asia/Manila",
        "forecast_days": 16
    })

    url = f"https://api.open-meteo.com/v1/forecast?{params}"

    with urlopen(url, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    daily = result.get("daily", {})
    forecast = pd.DataFrame(daily)

    if forecast.empty or "time" not in forecast.columns:
        raise ValueError("The weather service returned no forecast data.")

    forecast["time"] = pd.to_datetime(forecast["time"]).dt.date
    forecast = forecast[
        (forecast["time"] >= monday) & (forecast["time"] <= sunday)
    ].copy()

    if len(forecast) != 7:
        raise ValueError("The complete Monday-to-Sunday forecast is not available.")

    return forecast



@st.cache_data(ttl=86400, show_spinner=False)
def fetch_nasa_power_location(location, start_date, end_date):
    """Download new daily weather records for one Mindoro location."""
    latitude, longitude = get_location_coordinates(location)

    params = urlencode({
        "parameters": ",".join(FEATURES),
        "community": "AG",
        "longitude": longitude,
        "latitude": latitude,
        "start": start_date.strftime("%Y%m%d"),
        "end": end_date.strftime("%Y%m%d"),
        "format": "JSON",
        "time-standard": "UTC"
    })

    url = f"https://power.larc.nasa.gov/api/temporal/daily/point?{params}"

    with urlopen(url, timeout=45) as response:
        result = json.loads(response.read().decode("utf-8"))

    parameters = result.get("properties", {}).get("parameter", {})
    if not parameters:
        raise ValueError("NASA POWER returned no weather records.")

    records = pd.DataFrame(parameters)
    records.index.name = "date"
    records = records.reset_index()
    records["date"] = pd.to_datetime(records["date"], format="%Y%m%d", errors="coerce")
    records["location"] = location

    for feature in FEATURES:
        if feature not in records.columns:
            records[feature] = pd.NA
        records[feature] = pd.to_numeric(records[feature], errors="coerce")
        records[feature] = records[feature].replace(-999, pd.NA)

    return records[["date", "location"] + FEATURES].dropna(subset=["date"])


def update_historical_dataset(df, dataset_path):
    """Append the latest available NASA POWER daily weather data."""
    if "date" not in df.columns:
        return df, "Dataset update skipped: no date column was found.", False

    working = df.copy()
    working["date"] = pd.to_datetime(working["date"], errors="coerce")

    # NASA POWER daily meteorological data is near real-time, usually
    # available about 2-3 days behind the current date.
    from datetime import datetime
    from zoneinfo import ZoneInfo

    latest_available_date = (
        datetime.now(ZoneInfo("Asia/Manila")).date() - timedelta(days=3)
    )

    valid_dates = working["date"].dropna()
    if valid_dates.empty:
        return df, "Dataset update skipped: no valid dates were found.", False

    new_records = []
    errors = []
    updated_locations = 0

    # Check every municipality separately. One location having recent data
    # must not prevent the other locations from being updated.
    for location in MINDORO_LOCATIONS:
        location_rows = working[
            working["location"].astype(str).str.strip().str.casefold()
            == location.casefold()
        ]

        if location_rows.empty:
            start_date = date(2001, 1, 1)
        else:
            location_dates = pd.to_datetime(
                location_rows["date"], errors="coerce"
            ).dropna()
            start_date = (
                location_dates.max().date() + timedelta(days=1)
                if not location_dates.empty else date(2001, 1, 1)
            )

        if start_date > latest_available_date:
            continue

        try:
            downloaded = fetch_nasa_power_location(
                location, start_date, latest_available_date
            )
            if not downloaded.empty:
                new_records.append(downloaded)
                updated_locations += 1
        except Exception as error:
            errors.append(f"{location}: {error}")

    if not new_records:
        latest_date = valid_dates.max().date()
        message = (
            f"No new NASA POWER records were added. Dataset currently ends "
            f"on {latest_date}; NASA POWER data is usually available about "
            f"2-3 days behind real time (requested through "
            f"{latest_available_date})."
        )
        if errors:
            message += " Update errors: " + "; ".join(errors[:3])
        return working, message, False

    additions = pd.concat(new_records, ignore_index=True)

    # Keep the existing dataset structure. Columns such as rain_tomorrow
    # are left blank for newly downloaded rows because their label rule
    # must match the rule used when the original model was trained.
    for column in working.columns:
        if column not in additions.columns:
            additions[column] = pd.NA
    additions = additions[working.columns]

    combined = pd.concat([working, additions], ignore_index=True)
    combined = combined.drop_duplicates(
        subset=["location", "date"], keep="last"
    )
    combined = combined.sort_values(
        ["location", "date"]
    ).reset_index(drop=True)

    os.makedirs(os.path.dirname(dataset_path) or ".", exist_ok=True)
    combined.to_csv(dataset_path, index=False)
    load_data.clear()

    new_latest = pd.to_datetime(combined["date"], errors="coerce").max().date()
    message = (
        f"Dataset updated: added {len(additions):,} records across "
        f"{updated_locations} locations. Latest available date in the "
        f"dataset is {new_latest}."
    )
    if errors:
        message += " Some locations could not be updated: " + "; ".join(errors[:3])

    return combined, message, True


def get_forecast_condition(weather_code):
    """Convert the weather service code into a readable condition."""
    code = int(weather_code)

    if code == 0:
        return "☀️ Sunny"
    elif code in [1, 2]:
        return "🌤️ Partly Cloudy"
    elif code == 3:
        return "☁️ Cloudy"
    elif code in [45, 48]:
        return "🌫️ Foggy"
    elif code in [51, 53, 55, 56, 57]:
        return "🌦️ Drizzle"
    elif code in [61, 63, 65, 66, 67, 80, 81, 82]:
        return "🌧️ Rainy"
    elif code in [95, 96, 99]:
        return "⛈️ Thunderstorm"
    else:
        return "☁️ Cloudy"


def show_prediction(df, model):
    st.title("🌤️ Weekly Weather Prediction")

    st.write(
        "Select a Mindoro location to view its weather forecast "
        "from Monday to Sunday."
    )

    selected_location = st.selectbox(
        "Select Mindoro Location",
        MINDORO_LOCATIONS,
        index=MINDORO_LOCATIONS.index("San Jose")
    )

    if st.button("Get Weekly Forecast", use_container_width=True):
        try:
            with st.spinner("Getting the weekly weather forecast..."):
                forecast = get_weekly_forecast(selected_location)

            st.success(f"Weekly forecast for {selected_location}")

            st.caption(
                f"Forecast period: {forecast['time'].iloc[0]} "
                f"to {forecast['time'].iloc[-1]}"
            )

            st.subheader("Monday to Sunday")

            day_columns = st.columns(7)

            for index, (_, day) in enumerate(forecast.iterrows()):
                day_name = day["time"].strftime("%A")

                condition = get_forecast_condition(day["weather_code"])

                with day_columns[index]:
                    st.markdown(f"**{day_name}**")
                    st.markdown(f"## {condition.split()[0]}")
                    st.write(condition.split(" ", 1)[1])
                    st.caption(
                        f"🌡️ {day['temperature_2m_min']:.1f}°C – "
                        f"{day['temperature_2m_max']:.1f}°C"
                    )

            st.divider()
            st.subheader("Daily Weather Details")

            details = []

            for _, day in forecast.iterrows():
                details.append({
                    "Day": day["time"].strftime("%A, %B %d"),
                    "Weather": get_forecast_condition(day["weather_code"]),
                    "Min Temp (°C)": round(day["temperature_2m_min"], 1),
                    "Max Temp (°C)": round(day["temperature_2m_max"], 1),
                    "Rainfall (mm)": round(day["precipitation_sum"], 1),
                    "Rain Chance (%)": round(
                        day["precipitation_probability_max"]
                    ),
                    "Wind Speed (km/h)": round(day["wind_speed_10m_max"], 1)
                })

            st.dataframe(
                pd.DataFrame(details),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Forecast data provided by Open-Meteo. Weather forecasts "
                "are estimates and may change."
            )

        except Exception as error:
            st.error(f"Unable to get the weekly forecast: {error}")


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



def show_data_references(df):

    st.title("📚 Data References")

    st.write(
        "View the external weather data provider, "
        "official documentation, and weather parameters "
        "used by the Mindoro Weather Prediction System."
    )

    st.divider()

   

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

    

    st.subheader("5. Dataset Information")

    update_message = st.session_state.get("dataset_update_message")
    if update_message:
        st.info(update_message)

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

   


   
    try:

        df = load_data(selected_data_file)

        df = normalize_location_column(df)

        dataset_save_path = (
            DATA_FILE if DATA_FILE else DATA_CANDIDATES[0]
        )
        df, update_message, dataset_was_updated = update_historical_dataset(
            df, dataset_save_path
        )
        st.session_state["dataset_update_message"] = update_message

        model = load_model(MODEL_FILE) if MODEL_FILE else None

    except Exception as error:

        st.error(
            "Unable to load the weather dataset or model."
        )

        st.exception(error)
        st.stop()

    if df.empty:

        st.error("The weather dataset is empty.")
        st.stop()

 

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



if __name__ == "__main__":

    main()
