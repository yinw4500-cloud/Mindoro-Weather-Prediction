
import os
import joblib
import pandas as pd

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline


# FILE LOCATIONS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(
    BASE_DIR, "data", "mindoro_weather_dataset.csv"
)

MODEL_FILE = os.path.join(
    BASE_DIR, "models", "weather_model.pkl"
)


# WEATHER INFORMATION
features = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


def main():

    print("Loading weather records...")

    data = pd.read_csv(DATA_FILE)

    data.columns = data.columns.str.strip()

    # Clean location names
    data["location"] = data["location"].astype(str).str.strip()

    # Remove incomplete records
    data = data.dropna(
        subset=["location"] + features + ["rain_tomorrow"]
    )

    # Prepare information for training
    X = data[["location"] + features]

    y = data["rain_tomorrow"].astype(int)

    print("Total records:", len(data))
    print("Total locations:", data["location"].nunique())

    # Teach the model to recognize locations
    location_encoder = ColumnTransformer(
        transformers=[
            (
                "location",
                OneHotEncoder(handle_unknown="ignore"),
                ["location"]
            )
        ],
        remainder="passthrough"
    )

    # Create the prediction algorithm
    model = Pipeline([
        ("location_encoder", location_encoder),
        (
            "decision_tree",
            DecisionTreeClassifier(
                max_depth=8,
                random_state=42,
                class_weight="balanced"
            )
        )
    ])

    # Divide records for training and testing
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("Training weather prediction model...")

    # Train the model
    model.fit(X_train, y_train)

    # Test the model
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    # Save the model
    os.makedirs(
        os.path.dirname(MODEL_FILE),
        exist_ok=True
    )

    joblib.dump(model, MODEL_FILE)

    print("\nTRAINING COMPLETE")
    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Model saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
