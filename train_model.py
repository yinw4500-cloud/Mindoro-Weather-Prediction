import os
import joblib
import pandas as pd

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(BASE_DIR, "data", "mindoro_weather_dataset.csv")
MODEL_FILE = os.path.join(BASE_DIR, "models", "weather_model.pkl")

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


def main():
    print("Loading weather dataset...")

    if not os.path.isfile(DATA_FILE):
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    data = pd.read_csv(DATA_FILE)
    data.columns = data.columns.str.strip()

    required_columns = ["location"] + FEATURES + ["rain_tomorrow"]
    missing_columns = [column for column in required_columns if column not in data.columns]

    if missing_columns:
        raise ValueError("Missing required dataset columns: " + ", ".join(missing_columns))

    data["location"] = data["location"].astype("string").str.strip()

    for feature in FEATURES + ["rain_tomorrow"]:
        data[feature] = pd.to_numeric(data[feature], errors="coerce")

    data = data.dropna(subset=required_columns).copy()
    data = data[data["rain_tomorrow"].isin([0, 1])]

    if data.empty:
        raise ValueError("No valid labeled records are available for training.")

    if data["rain_tomorrow"].nunique() < 2:
        raise ValueError("Training requires both rain (1) and no-rain (0) records.")

    X = data[["location"] + FEATURES]
    y = data["rain_tomorrow"].astype(int)

    print(f"Labeled records used for training: {len(data):,}")
    print("Note: newly downloaded rows without rain_tomorrow labels are not used.")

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

    model = Pipeline([
        ("encoder", location_encoder),
        (
            "classifier",
            DecisionTreeClassifier(
                max_depth=8,
                random_state=42,
                class_weight="balanced"
            )
        )
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("Training model...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    os.makedirs(os.path.dirname(MODEL_FILE), exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    print("Training complete!")
    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Model saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
