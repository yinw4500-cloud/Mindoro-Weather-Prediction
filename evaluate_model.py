
import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

DATA_FILE = "data/mindoro_weather_dataset.csv"
MODEL_FILE = "models/weather_model.pkl"

def main():
    print("Loading dataset and trained model...")

    data = pd.read_csv(DATA_FILE)
    data["date"] = pd.to_datetime(data["date"])

    features = [
        "T2M",
        "T2M_MAX",
        "T2M_MIN",
        "RH2M",
        "PRECTOTCORR",
        "WS10M"
    ]

    # Use the final 20% of dates for testing.
    dates = sorted(data["date"].unique())
    cutoff = dates[int(len(dates) * 0.80)]

    train = data[data["date"] < cutoff]
    test = data[data["date"] >= cutoff]

    X_test = test[features]
    y_test = test["rain_tomorrow"].astype(int)

    # Retrain on earlier dates only.
    X_train = train[features]
    y_train = train["rain_tomorrow"].astype(int)

    model = joblib.load(MODEL_FILE)

    from sklearn.ensemble import RandomForestClassifier

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\nCHRONOLOGICAL EVALUATION")
    print("Training records:", len(train))
    print("Testing records:", len(test))
    print("Test period:", test["date"].min(), "to", test["date"].max())
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    os.makedirs("reports", exist_ok=True)

    matrix = confusion_matrix(y_test, predictions)

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["Non-Rainy", "Rainy"]
    )

    display.plot(cmap="Blues")
    plt.title("Mindoro Rainfall Prediction - Confusion Matrix")
    plt.tight_layout()
    plt.savefig("reports/confusion_matrix.png")
    plt.close()

    # Save the model trained on earlier dates.
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    print("\nEvaluation graph saved:")
    print("reports/confusion_matrix.png")

    print("Updated model saved:", MODEL_FILE)


if __name__ == "__main__":
    main()
