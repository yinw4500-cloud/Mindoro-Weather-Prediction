
import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report
)
from sklearn.model_selection import train_test_split

DATA_FILE = "data/mindoro_weather_dataset.csv"
MODEL_FILE = "models/weather_model.pkl"

FEATURES = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]

def main():

    print("Loading complete Mindoro weather dataset...")

    data = pd.read_csv(DATA_FILE)

    data = data.dropna(
        subset=FEATURES + ["rain_tomorrow"]
    )

    X = data[FEATURES]
    y = data["rain_tomorrow"].astype(int)

    print("Total records:", len(data))
    print("Total locations:", data["location"].nunique())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("\nTraining Random Forest...")

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    os.makedirs("models", exist_ok=True)

    joblib.dump(model, MODEL_FILE)

    print("\nMODEL TRAINING COMPLETE")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("Model saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
