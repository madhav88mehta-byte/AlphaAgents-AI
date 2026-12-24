def analyze_fundamentals(info):
    usable = {k:v for k,v in (info or {}).items() if v is not None}
    score, notes = 0.0, []
    pe, roe, margin = usable.get("trailingPE"), usable.get("returnOnEquity"), usable.get("profitMargins")
    if pe is not None:
        notes.append(f"Trailing P/E: {pe:.2f}")
        if 0 < pe < 25: score += .25
        elif pe > 60: score -= .25
    if roe is not None:
        notes.append(f"ROE: {roe*100:.1f}%")
        if roe > .15: score += .25
        elif roe < 0: score -= .25
    if margin is not None:
        notes.append(f"Profit margin: {margin*100:.1f}%")
        if margin > .10: score += .25
        elif margin < 0: score -= .25
    summary = ("Available snapshot: " + "; ".join(notes) + ". Simple indicators, not a full valuation.") if notes else "Fundamental data unavailable; neutral score used."
    return {"score":max(-1,min(1,score)),"summary":summary,"metrics":usable}
