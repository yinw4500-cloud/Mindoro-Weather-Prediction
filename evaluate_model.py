
import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


DATA_FILE = "data/mindoro_weather_dataset.csv"
MODEL_FILE = "models/weather_model.pkl"

features = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "PRECTOTCORR",
    "WS10M"
]


def main():

    print("Loading weather dataset...")

    data = pd.read_csv(DATA_FILE)

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=features + ["rain_tomorrow", "date"]
    )

    data = data.sort_values("date")

    # Separate older and newer records
    dates = sorted(data["date"].unique())

    cutoff = dates[int(len(dates) * 0.80)]

    train = data[data["date"] < cutoff]
    test = data[data["date"] >= cutoff]

    X_train = train[features]
    y_train = train["rain_tomorrow"].astype(int)

    X_test = test[features]
    y_test = test["rain_tomorrow"].astype(int)

    print("Training records:", len(train))
    print("Testing records:", len(test))

    # Create Decision Tree
    model = DecisionTreeClassifier(
        max_depth=8,
        random_state=42,
        class_weight="balanced"
    )

    print("\nTraining Decision Tree...")

    model.fit(X_train, y_train)

    # Test the model
    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print("\nMODEL EVALUATION")
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")

    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    # Create confusion matrix
    os.makedirs("reports", exist_ok=True)

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["Non-Rainy", "Rainy"]
    )

    display.plot(cmap="Blues")

    plt.title("Decision Tree - Mindoro Weather Prediction")
    plt.tight_layout()

    plt.savefig("reports/confusion_matrix.png")

    plt.close()

    # Retrain using all available records for the dashboard
    print("\nTraining final model using all records...")

    X = data[features]
    y = data["rain_tomorrow"].astype(int)

    model.fit(X, y)

    os.makedirs("models", exist_ok=True)

    joblib.dump(model, MODEL_FILE)

    print("\nEVALUATION COMPLETE")
    print("Confusion matrix saved in reports folder.")
    print("Final model saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
