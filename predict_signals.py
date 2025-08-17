import os
import pandas as pd
import joblib
import json

# Paths to your models and new data
MODEL_DIR = "models"
DATA_DIR = "data_new"  # Put your fresh feature-engineered CSV files here

# Load trained models
model_long = joblib.load(os.path.join(MODEL_DIR, "xgb_long_term.joblib"))
model_short = joblib.load(os.path.join(MODEL_DIR, "xgb_short_term.joblib"))

# Function to load new data for a single stock
def load_latest_features(file_path):
    df = pd.read_csv(file_path, parse_dates=['Date'])
    df = df.dropna()
    # Use only the last row (latest date)
    latest = df.iloc[-1]
    return latest

def predict_signals():
    buy_signals_long = []
    buy_signals_short = []

    for file in os.listdir(DATA_DIR):
        if file.endswith(".csv"):
            symbol = file.replace(".csv", "")
            df = pd.read_csv(os.path.join(DATA_DIR, file))
            df = df.dropna()
            if df.empty:
                continue

            latest = df.iloc[-1]
            # Prepare features (exclude Date and label columns if present)
            features = latest.drop(labels=[col for col in ['Date', 'label_long_term', 'label_short_term'] if col in latest.index])
            features = features.values.reshape(1, -1)

            pred_long = model_long.predict(features)[0]
            pred_short = model_short.predict(features)[0]

            if pred_long == 1:
                buy_signals_long.append(symbol)
            if pred_short == 1:
                buy_signals_short.append(symbol)

    print("Long-Term Buy Signals:")
    print(buy_signals_long)
    print("\nShort-Term Buy Signals:")
    print(buy_signals_short)
    
    signals = {
        "long_term": buy_signals_long,
        "short_term": buy_signals_short
    }

    with open("predictions.json", "w") as f:
        json.dump(signals, f)

if __name__ == "__main__":
    predict_signals()
    
