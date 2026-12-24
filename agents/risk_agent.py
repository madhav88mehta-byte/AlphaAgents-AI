def analyze_risk(prices):
    close = prices["Close"].astype(float)
    returns = close.pct_change().dropna()
    vol = float(returns.tail(20).std() * (252**0.5))
    drawdown = close / close.cummax() - 1
    max_dd = float(drawdown.min())
    if vol > .55 or max_dd < -.45: level, score = "High", -1.0
    elif vol > .30 or max_dd < -.25: level, score = "Medium", -.35
    else: level, score = "Lower", .25
    recent = float(close.pct_change(20).iloc[-1])
    return {"risk_level":level,"score":score,
      "summary":f"Annualised 20-session volatility: {vol*100:.1f}%; maximum drawdown in loaded history: {max_dd*100:.1f}%.",
      "metrics":{"annualized_volatility_pct":round(vol*100,2),"max_drawdown_pct":round(max_dd*100,2),"20_session_return_pct":round(recent*100,2)}}
