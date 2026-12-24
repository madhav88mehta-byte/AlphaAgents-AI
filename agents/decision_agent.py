def make_decision(technical, ml, risk, fundamentals, news):
    ml_score = (ml["up_probability"]-50)/50
    score = sum(v*w for v,w in [(technical["score"],.20),(ml_score,.40),(risk["score"],.20),(fundamentals["score"],.10),(news["score"],.10)])
    if score >= .25 and risk["risk_level"] != "High":
        signal, summary = "BUY", "Evidence is more positive than negative, but uncertainty and downside risk remain."
    elif score <= -.25:
        signal, summary = "AVOID", "Evidence is more negative than positive. Reassess if conditions change."
    else:
        signal, summary = "HOLD", "Evidence is mixed or insufficient for a stronger research signal."
    return {"signal":signal,"score":score*100,"summary":summary}
