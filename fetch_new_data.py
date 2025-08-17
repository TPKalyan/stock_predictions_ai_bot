import os
import shutil
from datetime import datetime
import yfinance as yf
import pandas as pd
import ta
import json

DATA_NEW_DIR = "data_new"
ARCHIVE_DIR = "archived"
TICKERS_FILE = "NSE_smallcap_250.json"

def load_tickers():
    with open(TICKERS_FILE, "r") as f:
        symbols = json.load(f)
    # Add '.NS' suffix for Yahoo Finance
    return [sym + ".NS" for sym in symbols]

def archive_old_files():
    if not os.path.exists(DATA_NEW_DIR):
        print(f"{DATA_NEW_DIR} folder does not exist, nothing to archive.")
        return

    files = os.listdir(DATA_NEW_DIR)
    if not files:
        print(f"No files in {DATA_NEW_DIR} to archive.")
        return

    if not os.path.exists(ARCHIVE_DIR):
        os.makedirs(ARCHIVE_DIR)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_subfolder = os.path.join(ARCHIVE_DIR, f"archive_{timestamp}")
    os.makedirs(archive_subfolder)

    for filename in files:
        src = os.path.join(DATA_NEW_DIR, filename)
        dst = os.path.join(archive_subfolder, filename)
        shutil.move(src, dst)
        print(f"Moved {filename} to {archive_subfolder}")

    print("Archiving complete. data_new folder is now empty.")

def fetch_and_process(ticker):
    print(f"Fetching data for {ticker}...")
    df = yf.Ticker(ticker).history(period="6mo", interval="1d", auto_adjust=True)

    if df.empty:
        print(f"No data for {ticker}, skipping.")
        return

    df.columns = [col.capitalize() for col in df.columns]

    # Filter out unwanted columns
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

    # Check for required columns
    required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"Missing columns {missing_cols} in {ticker}, skipping.")
        return

    df['Volume'] = pd.to_numeric(df['Volume'], errors='coerce')

    # Calculate indicators
    df['rsi_14'] = ta.momentum.RSIIndicator(df['Close'], window=14).rsi()
    df['roc_10'] = ta.momentum.ROCIndicator(df['Close'], window=10).roc()
    df['ema_20'] = ta.trend.EMAIndicator(df['Close'], window=20).ema_indicator()
    df['ema_50'] = ta.trend.EMAIndicator(df['Close'], window=50).ema_indicator()
    df['atr_14'] = ta.volatility.AverageTrueRange(df['High'], df['Low'], df['Close'], window=14).average_true_range()
    bb = ta.volatility.BollingerBands(df['Close'], window=20, window_dev=2)
    df['bb_width'] = (bb.bollinger_hband() - bb.bollinger_lband()) / bb.bollinger_mavg()
    df['vol_avg_20'] = df['Volume'].rolling(window=20).mean()
    df['return_5d'] = df['Close'].pct_change(5)
    df['return_20d'] = df['Close'].pct_change(20)

    df = df.dropna()
    df.reset_index(inplace=True)

    out_path = os.path.join(DATA_NEW_DIR, ticker.replace(".NS", "") + ".csv")
    df.to_csv(out_path, index=False)
    print(f"Saved processed data to {out_path}")

def main():
    tickers = load_tickers()
    archive_old_files()

    if not os.path.exists(DATA_NEW_DIR):
        os.makedirs(DATA_NEW_DIR)

    for ticker in tickers:
        try:
            fetch_and_process(ticker)
        except Exception as e:
            print(f"Error processing {ticker}: {e}")

if __name__ == "__main__":
    main()
