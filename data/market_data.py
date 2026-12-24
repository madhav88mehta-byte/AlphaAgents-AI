import yfinance as yf

def fetch_market_data(ticker, period="5y"):
    data = yf.Ticker(ticker).history(period=period, interval="1d", auto_adjust=True)
    if data is None or data.empty:
        return data
    return data[~data.index.duplicated(keep="last")].sort_index().dropna(subset=["Open", "High", "Low", "Close"])

def fetch_fundamentals(ticker):
    try:
        info = yf.Ticker(ticker).info or {}
        keys = ["longName", "sector", "industry", "marketCap", "trailingPE", "forwardPE", "priceToBook", "returnOnEquity", "profitMargins", "revenueGrowth", "earningsGrowth", "debtToEquity", "dividendYield"]
        return {key: info.get(key) for key in keys}
    except Exception:
        return {}

def fetch_news(ticker):
    try:
        return yf.Ticker(ticker).news or []
    except Exception:
        return []
