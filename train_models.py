import os
import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from sklearn.metrics import classification_report
import joblib

LABELED_DIR = "data_labeled"
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# Step 1: Merge all labeled files
def load_all_data():
    dfs = []
    for file in os.listdir(LABELED_DIR):
        if file.endswith(".csv"):
            df = pd.read_csv(os.path.join(LABELED_DIR, file))
            dfs.append(df)
    data = pd.concat(dfs, ignore_index=True)
    return data.dropna()

data = load_all_data()
print(f"Total records: {len(data)}")

# Step 2: Prepare features and labels
feature_cols = [col for col in data.columns if col not in ['Date', 'label_long_term', 'label_short_term']]
X = data[feature_cols]

# Train/test split helper function
def train_and_evaluate(label_col, model_name):
    y = data[label_col]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_jobs=-1)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    print(f"\nClassification report for {label_col}:\n")
    print(classification_report(y_test, preds))

    # Save model
    joblib.dump(model, os.path.join(MODEL_DIR, f"{model_name}.joblib"))
    print(f"Model saved: {model_name}.joblib")

# Step 3: Train long-term model
train_and_evaluate('label_long_term', 'xgb_long_term')

# Step 4: Train short-term model
train_and_evaluate('label_short_term', 'xgb_short_term')
