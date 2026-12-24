import streamlit as st
import yfinance as yf

@st.cache_data(ttl=900, show_spinner=False)
def fetch_market_data(ticker, period="5y"):
    data = yf.Ticker(ticker).history(period=period, interval="1d", auto_adjust=True)
    if data is None or data.empty: return data
    return data[~data.index.duplicated(keep="last")].sort_index().dropna(subset=["Open","High","Low","Close"])

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_fundamentals(ticker):
    try:
        info = yf.Ticker(ticker).info or {}
        keys = ["longName","sector","industry","marketCap","trailingPE","forwardPE","priceToBook","returnOnEquity","profitMargins","revenueGrowth","earningsGrowth","debtToEquity","dividendYield"]
        return {k: info.get(k) for k in keys}
    except Exception:
        return {}

@st.cache_data(ttl=900, show_spinner=False)
def fetch_news(ticker):
    try: return yf.Ticker(ticker).news or []
    except Exception: return []
