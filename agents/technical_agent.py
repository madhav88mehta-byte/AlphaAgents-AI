import pandas as pd

def analyze_technicals(prices):
    close = prices["Close"].astype(float)
    delta = close.diff()
    gain, loss = delta.clip(lower=0).rolling(14).mean(), (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi = 100 - 100/(1+rs)
    ema20, ema50 = close.ewm(span=20, adjust=False).mean(), close.ewm(span=50, adjust=False).mean()
    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    signal = macd.ewm(span=9, adjust=False).mean()
    ret20 = float(close.pct_change(20).iloc[-1])
    last_rsi = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else 50.0
    bullish = int(close.iloc[-1] > ema20.iloc[-1]) + int(ema20.iloc[-1] > ema50.iloc[-1]) + int(macd.iloc[-1] > signal.iloc[-1])
    direction = "bullish" if bullish >= 2 else "bearish"
    return {"direction":direction,"score":(bullish-1.5)/1.5,
      "summary":f"Technical trend is {direction}. RSI: {last_rsi:.1f}; 20-session return: {ret20*100:.2f}%.",
      "metrics":{"RSI_14":round(last_rsi,2),"EMA_20":round(float(ema20.iloc[-1]),2),"EMA_50":round(float(ema50.iloc[-1]),2),"MACD":round(float(macd.iloc[-1]),4),"MACD_signal":round(float(signal.iloc[-1]),4),"return_20d_pct":round(ret20*100,2)}}
