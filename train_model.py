
import os
import joblib
import pandas as pd

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


# FILE LOCATIONS
DATA_FILE = "data/mindoro_weather_dataset.csv"
MODEL_FILE = "models/weather_model.pkl"

# WEATHER INFORMATION USED FOR PREDICTION
features = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


def main():

    print("Loading Mindoro weather dataset...")

    # Read the dataset
    data = pd.read_csv(DATA_FILE)

    # Remove incomplete records
    data = data.dropna(
        subset=features + ["rain_tomorrow"]
    )

    # Separate weather information and answers
    X = data[features]
    y = data["rain_tomorrow"].astype(int)

    print("Total records:", len(data))
    print("Total locations:", data["location"].nunique())

    # Divide data into training and testing
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("\nTraining Decision Tree...")

    # Create the Decision Tree
    model = DecisionTreeClassifier(
        max_depth=8,
        random_state=42,
        class_weight="balanced"
    )

    # Teach the model using weather records
    model.fit(X_train, y_train)

    # Test the model
    predictions = model.predict(X_test)

    # Calculate accuracy
    accuracy = accuracy_score(y_test, predictions)

    # Save the trained model
    os.makedirs("models", exist_ok=True)

    joblib.dump(model, MODEL_FILE)

    print("\nTRAINING COMPLETE")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("\nModel saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
