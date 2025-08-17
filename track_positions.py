import os
import pandas as pd
from datetime import datetime, timedelta
import json

POSITIONS_FILE = "positions.csv"
DATA_DIR = "data_new"

def load_predictions():
    with open("predictions.json", "r") as f:
        data = json.load(f)
    return data.get("long_term", []), data.get("short_term", [])

def load_positions():
    if os.path.exists(POSITIONS_FILE):
        return pd.read_csv(POSITIONS_FILE, parse_dates=['entry_date'])
    else:
        return pd.DataFrame(columns=[
            'symbol', 'entry_date', 'entry_price', 'horizon', 'status', 'holding_days'
        ])

def get_latest_price(symbol):
    filepath = os.path.join(DATA_DIR, f"{symbol}.csv")
    if not os.path.exists(filepath):
        return None
    df = pd.read_csv(filepath)
    if df.empty:
        return None
    return df.iloc[-1]['Close']

def update_positions():
    # Inside update_positions():
    long_term_buys, short_term_buys = load_predictions()
    
    today = datetime.now().date()
    positions = load_positions()
    updated_positions = []

    # Combine buy lists
    new_buys = [(sym, 'long_term') for sym in long_term_buys] + \
               [(sym, 'short_term') for sym in short_term_buys]

    current_symbols = set(positions[positions['status'] == 'open']['symbol'])

    # Add new buys
    for symbol, horizon in new_buys:
        if symbol in current_symbols:
            continue  # Already in open positions

        price = get_latest_price(symbol)
        if price is None:
            continue

        updated_positions.append({
            'symbol': symbol,
            'entry_date': today,
            'entry_price': price,
            'horizon': horizon,
            'status': 'open',
            'holding_days': 0
        })

    # Update existing positions
    for _, row in positions.iterrows():
        if row['status'] == 'closed':
            updated_positions.append(row)
            continue

        price = get_latest_price(row['symbol'])
        if price is None:
            updated_positions.append(row)
            continue

        entry_price = row['entry_price']
        change_pct = (price - entry_price) / entry_price * 100
        days_held = (today - row['entry_date'].date()).days

        status = 'open'
        if row['horizon'] == 'short_term':
            if change_pct >= 10 or change_pct <= -5 or days_held >= 15:
                status = 'closed'
        else:  # long_term
            if change_pct >= 25 or change_pct <= -10 or days_held >= 90:
                status = 'closed'

        updated_positions.append({
            **row,
            'holding_days': days_held,
            'status': status
        })

    # Save updated file
    pd.DataFrame(updated_positions).to_csv(POSITIONS_FILE, index=False)
    print("✅ positions.csv updated.")

if __name__ == "__main__":
    update_positions()
