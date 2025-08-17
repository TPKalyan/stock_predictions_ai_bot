import yfinance as yf
import pandas as pd
import os
import json

def fetch_and_save(symbol, start="2015-01-01", interval="1d", out_dir="data"):
    """Fetch historical and fundamental data for a symbol and save to files."""
    os.makedirs(out_dir, exist_ok=True)
    try:
        ticker = yf.Ticker(f"{symbol}.NS")

        # Fetch fundamental info
        info = ticker.info
        fundamentals = {
            "symbol": symbol,
            "marketCap": info.get("marketCap"),
            "trailingPE": info.get("trailingPE"),
            "priceToBook": info.get("priceToBook"),
            "debtToEquity": info.get("debtToEquity"),
            "returnOnEquity": info.get("returnOnEquity")
        }

        # Save fundamentals to JSON
        fundamentals_path = os.path.join(out_dir, f"{symbol}_fundamentals.json")
        with open(fundamentals_path, "w") as f:
            json.dump(fundamentals, f, indent=4)
        print(f"Saved fundamentals for {symbol} to {fundamentals_path}")

        # Fetch historical price data
        df = yf.download(f"{symbol}.NS", start=start, interval=interval, auto_adjust=True)
        if df.empty:
            print(f"No historical data for {symbol}")
            return

        # Save historical data to CSV
        csv_path = os.path.join(out_dir, f"{symbol}_history.csv")
        df.to_csv(csv_path)
        print(f"Saved historical data for {symbol} to {csv_path}")

    except Exception as e:
        print(f"Error fetching data for {symbol}: {e}")

TICKERS_FILE = "NSE_smallcap_250.json"

def load_tickers():
    with open(TICKERS_FILE, "r") as f:
        symbols = json.load(f)
    # Add '.NS' suffix for Yahoo Finance
    return [sym + ".NS" for sym in symbols]

def main():
    # Example list of small-cap tickers (replace with actual list)
    tickers = load_tickers()
    for sym in tickers:
        fetch_and_save(sym, start="2000-01-01", interval="1d", out_dir="data/fundamental_data")

if __name__ == "__main__":
    main()
