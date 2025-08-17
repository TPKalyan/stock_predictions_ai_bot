import yfinance as yf

ticker = yf.Ticker("AEGISLOG.NS")
info = ticker.info
print({
    "marketCap": info.get("marketCap"),
    "trailingPE": info.get("trailingPE"),
    "priceToBook": info.get("priceToBook"),
    "debtToEquity": info.get("debtToEquity"),
    "returnOnEquity": info.get("returnOnEquity")
})

