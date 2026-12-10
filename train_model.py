"""Train a demonstration binary classifier on reproducible synthetic sensor data."""
from pathlib import Path
import os
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

FEATURES = ["temperature", "vibration", "pressure", "rpm", "current"]


def make_training_data(n=12000, seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.normal(68, 13, n).clip(25, 125)
    vibration = rng.normal(3.2, 1.5, n).clip(0.1, 12)
    pressure = rng.normal(7.0, 1.4, n).clip(1, 14)
    rpm = rng.normal(1500, 260, n).clip(500, 2600)
    current = rng.normal(18, 5, n).clip(3, 40)
    # Synthetic teaching label: 1 means the simulated machine is likely to fail
    # within the next 24 hours. This is not a validated industrial failure model.
    risk_score = (
        (temperature > 88) * 1.25
        + (vibration > 5.5) * 1.55
        + (pressure < 4.3) * 0.9
        + (rpm > 2050) * 0.7
        + (current > 28) * 0.85
        + rng.normal(0, 0.45, n)
    )
    labels = (risk_score > 1.65).astype(int)
    X = np.column_stack([temperature, vibration, pressure, rpm, current])
    return X, labels


def train_and_save(path=None):
    X, y = make_training_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=180, max_depth=12, min_samples_leaf=3,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print("Validation accuracy:", round(accuracy_score(y_test, predictions), 3))
    print(classification_report(y_test, predictions, zero_division=0))
    destination = Path(path or os.getenv("MODEL_PATH", "models/failure_model.joblib"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": FEATURES}, destination)
    print(f"Saved model to {destination}")
    return model


if __name__ == "__main__":
    train_and_save()
