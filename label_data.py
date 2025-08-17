import os
import pandas as pd

INPUT_DIR = "data_processed"
OUTPUT_DIR = "data_labeled"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def add_labels(df):
    df = df.copy()

    # Long-Term Label: +50% in next 250–500 days
    df['future_max_500d'] = df['Close'].shift(-250).rolling(250).max()
    df['long_term_return'] = (df['future_max_500d'] - df['Close']) / df['Close']
    df['label_long_term'] = (df['long_term_return'] >= 0.5).astype(int)

    # Short-Term Label: +15% in next 60 days
    df['future_max_60d'] = df['Close'].shift(-1).rolling(60).max()
    df['short_term_return'] = (df['future_max_60d'] - df['Close']) / df['Close']
    df['label_short_term'] = (df['short_term_return'] >= 0.15).astype(int)

    # Clean extra columns
    df.drop(columns=['future_max_500d', 'long_term_return', 'future_max_60d', 'short_term_return'], inplace=True)

    return df.dropna()

def process_all_files():
    for file in os.listdir(INPUT_DIR):
        if file.endswith(".csv"):
            symbol = file.replace(".csv", "")
            path = os.path.join(INPUT_DIR, file)
            
            try:
                df = pd.read_csv(path, parse_dates=['Date'])
                df = add_labels(df)
                output_path = os.path.join(OUTPUT_DIR, file)
                df.to_csv(output_path, index=False)
                print(f"✅ Labeled: {symbol}")
            except Exception as e:
                print(f"❌ Failed to label {symbol}: {e}")

if __name__ == "__main__":
    process_all_files()
