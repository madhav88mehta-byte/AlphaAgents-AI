def analyze_news(items):
    headlines = []
    for item in (items or [])[:8]:
        content = item.get("content",{}) if isinstance(item,dict) else {}
        title = content.get("title") or item.get("title") or ""
        if title: headlines.append(title)
    positive = ["beats","growth","record","surge","profit","upgrade","strong","rises"]
    negative = ["miss","loss","falls","drop","fraud","downgrade","weak","probe"]
    score = 0
    for headline in headlines:
        text = headline.lower()
        score += sum(w in text for w in positive) - sum(w in text for w in negative)
    score = max(-1.0,min(1.0,score/max(4,len(headlines))))
    tone = "positive" if score > .15 else "negative" if score < -.15 else "mixed/neutral"
    summary = f"Headline keyword scan suggests {tone} tone; this is a simple heuristic." if headlines else "No recent headlines available; sentiment neutral."
    return {"score":score,"summary":summary,"headlines":headlines}
