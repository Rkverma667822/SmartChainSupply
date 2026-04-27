import json
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# FIX 1: Use .parent if this script is in your main project folder.
# (If you moved it into a 'src' folder, you can change this back to .parents[1])
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "delays.csv"
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = MODEL_DIR / "delay_model.pkl"
META_PATH = MODEL_DIR / "delay_model_meta.json"

def load_and_prepare(path=DATA_PATH):
    df = pd.read_csv(path)
    
    # Basic cleaning: drop rows with missing target
    df = df.dropna(subset=["delay_minutes"]).copy()

    # Map categorical to numeric (consistent mapping)
    traffic_map = {"Low": 1, "Medium": 2, "High": 3}
    weather_map = {"Clear": 0, "Rain": 1, "Fog": 2}

    df["traffic"] = df["traffic"].map(traffic_map).fillna(1).astype(int)
    df["weather"] = df["weather"].map(weather_map).fillna(0).astype(int)

    # FIX 2: Removed 'severity' to prevent Target Leakage.
    features = ["traffic", "weather"]

    X = df[features].astype(float)
    y = df["delay_minutes"].astype(float)
    
    return X, y, features, {"traffic_map": traffic_map, "weather_map": weather_map}

def train_and_save(random_state=42, n_estimators=200):
    X, y, feature_names, maps = load_and_prepare()

    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state
    )

    # Model
    model = RandomForestRegressor(n_estimators=n_estimators, random_state=random_state, n_jobs=-1)
    model.fit(X_train, y_train)

    # Evaluation
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = mean_squared_error(y_test, y_pred) ** 0.5
    r2 = r2_score(y_test, y_pred)

    # Cross validation (optional quick check)
    cv_scores = cross_val_score(model, X, y, cv=5, scoring="neg_mean_absolute_error", n_jobs=-1)
    cv_mae = -np.mean(cv_scores)

    # Save model and metadata
    joblib.dump(model, MODEL_PATH)
    meta = {
        "feature_names": feature_names,
        "mappings": maps,
        "random_state": random_state,
        "n_estimators": n_estimators,
        "metrics": {"mae": mae, "rmse": rmse, "r2": r2, "cv_mae": cv_mae},
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print("Model trained and saved to", MODEL_PATH)
    print("Metadata saved to", META_PATH)
    print(f"Evaluation MAE: {mae:.3f}, RMSE: {rmse:.3f}, R2: {r2:.3f}, CV MAE: {cv_mae:.3f}")

if __name__ == "__main__":
    train_and_save()