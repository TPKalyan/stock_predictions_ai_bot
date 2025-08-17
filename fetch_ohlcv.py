# fetch_ohlcv.py
import yfinance as yf
import pandas as pd
import os
import json

TICKERS_FILE = "NSE_smallcap_250.json"

def fetch_and_save(symbol, start="2015-01-01", interval="1d", out_dir="data"):
    """Fetch historical data for a symbol and save as CSV."""
    os.makedirs(out_dir, exist_ok=True)
    ticker = f"{symbol}.NS"
    try:
        df = yf.download(ticker, start=start, interval=interval, auto_adjust=True)
        if df.empty:
            print(f"No data for {symbol}")
            return
        csv_path = os.path.join(out_dir, f"{symbol}.csv")
        df.to_csv(csv_path)
        print(f"Saved {symbol} to {csv_path}")
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")

def load_tickers():
    with open(TICKERS_FILE, "r") as f:
        symbols = json.load(f)
    # Add '.NS' suffix for Yahoo Finance
    return [sym + ".NS" for sym in symbols]

def main():
    # Example list of small-cap tickers (replace with actual list)
    tickers = load_tickers()
    for sym in tickers:
        fetch_and_save(sym, start="2000-01-01", interval="1d", out_dir="data/open_close_data")

if __name__ == "__main__":
    main()
