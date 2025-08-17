import os
import pandas as pd
import ta

INPUT_DIR = "data/open_close_data"
OUTPUT_DIR = "data_processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_and_prepare_df(file_path):
    # Skip first two rows, read from row 3 onward (index 2)
    df = pd.read_csv(file_path, skiprows=2)
    
    # Fix columns if not named properly
    expected_cols = ["Date", "Close", "High", "Low", "Open", "Volume"]
    df.columns = expected_cols
    
    # Drop rows with missing or malformed dates
    df = df[df["Date"].notna()]
    
    # Convert date
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")
    df = df.dropna()
    
    return df

def add_indicators(df):
    df['rsi_14'] = ta.momentum.RSIIndicator(df['Close'], window=14).rsi()
    df['roc_10'] = ta.momentum.ROCIndicator(df['Close'], window=10).roc()
    df['ema_20'] = ta.trend.EMAIndicator(df['Close'], window=20).ema_indicator()
    df['ema_50'] = ta.trend.EMAIndicator(df['Close'], window=50).ema_indicator()
    df['atr_14'] = ta.volatility.AverageTrueRange(df['High'], df['Low'], df['Close']).average_true_range()
    bb = ta.volatility.BollingerBands(df['Close'], window=20)
    df['bb_width'] = bb.bollinger_hband() - bb.bollinger_lband()
    df['vol_avg_20'] = df['Volume'].rolling(20).mean()
    df['return_5d'] = df['Close'].pct_change(5)
    df['return_20d'] = df['Close'].pct_change(20)
    
    return df.dropna()

def process_all_files():
    for file in os.listdir(INPUT_DIR):
        if file.endswith(".csv"):
            symbol = file.replace(".csv", "")
            path = os.path.join(INPUT_DIR, file)
            
            try:
                df = clean_and_prepare_df(path)
                df = add_indicators(df)
                output_path = os.path.join(OUTPUT_DIR, f"{symbol}.csv")
                df.to_csv(output_path, index=False)
                print(f"✅ Processed: {symbol}")
            except Exception as e:
                print(f"❌ Failed to process {symbol}: {e}")

if __name__ == "__main__":
    process_all_files()
