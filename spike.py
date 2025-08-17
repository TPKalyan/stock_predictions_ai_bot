import yfinance as yf

ticker = "SAGILITY.NS"
df = yf.Ticker(ticker).history(period="6mo", interval="1d", auto_adjust=True)

# Clean column names just in case
df.columns = [col.capitalize() for col in df.columns]

print(df.head())
print(df.columns)
