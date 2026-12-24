from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from data.market_data import fetch_market_data, fetch_fundamentals, fetch_news
from agents.technical_agent import analyze_technicals
from agents.ml_agent import train_and_predict
from agents.risk_agent import analyze_risk
from agents.fundamental_agent import analyze_fundamentals
from agents.news_agent import analyze_news
from agents.decision_agent import make_decision

app = FastAPI(title="AlphaAgents AI", version="2.0.0")

class AnalysisRequest(BaseModel):
    ticker: str = Field(min_length=1, max_length=30)
    horizon: int = Field(default=5, pattern=None)
    period: str = "5y"

@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse(PAGE)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AlphaAgents AI"}

@app.post("/api/analyze")
def analyze(request: AnalysisRequest):
    ticker = request.ticker.strip().upper()
    if not all(c.isalnum() or c in ".-^=" for c in ticker):
        raise HTTPException(status_code=400, detail="Invalid ticker format.")
    if request.horizon not in (1, 5, 10, 20):
        raise HTTPException(status_code=400, detail="Horizon must be 1, 5, 10, or 20 trading days.")
    if request.period not in ("2y", "5y", "10y"):
        raise HTTPException(status_code=400, detail="Period must be 2y, 5y, or 10y.")
    try:
        prices = fetch_market_data(ticker, request.period)
        if prices is None or prices.empty or len(prices) < 300:
            raise HTTPException(status_code=422, detail="Insufficient price history. Check the ticker or select a longer period.")
        technical = analyze_technicals(prices)
        ml = train_and_predict(prices, request.horizon)
        risk = analyze_risk(prices)
        fundamentals = analyze_fundamentals(fetch_fundamentals(ticker))
        news = analyze_news(fetch_news(ticker))
        decision = make_decision(technical, ml, risk, fundamentals, news)
        history = [{"date": idx.strftime("%Y-%m-%d"), "close": round(float(row.Close), 4)}
                   for idx, row in prices.tail(180).iterrows()]
        return {
            "ticker": ticker, "currency_note": "Prices are shown in the ticker's Yahoo Finance trading currency.",
            "latest_close": round(float(prices.Close.iloc[-1]), 4),
            "date": prices.index[-1].strftime("%Y-%m-%d"),
            "horizon": request.horizon, "history": history,
            "technical": technical, "ml": ml, "risk": risk,
            "fundamentals": fundamentals, "news": news, "decision": decision
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Analysis failed: {str(exc)[:300]}")

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AlphaAgents AI — Market Intelligence</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
:root{--bg:#080d18;--panel:#111a2b;--panel2:#0d1524;--line:#22304a;--muted:#8fa2bf;--text:#eef4ff;--cyan:#4de1d2;--blue:#7597ff;--green:#4de0a1;--red:#ff7185;--gold:#ffc66d}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 80% -20%,#183052 0,transparent 42%),var(--bg);color:var(--text);font:15px Inter,ui-sans-serif,system-ui,Arial}
.wrap{max-width:1240px;margin:auto;padding:34px 24px 70px}.top{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:36px}.brand{display:flex;align-items:center;gap:13px}.logo{width:44px;height:44px;border-radius:14px;background:linear-gradient(135deg,#4de1d2,#6487ff);display:grid;place-items:center;color:#06111c;font-size:24px;font-weight:900}.brand h1{font-size:21px;margin:0;letter-spacing:-.5px}.brand p{margin:3px 0 0;color:var(--muted);font-size:12px}.tag{border:1px solid #2a4560;color:#9deee5;padding:8px 12px;border-radius:30px;font-size:11px;letter-spacing:1px}
.hero{margin-bottom:25px}.eyebrow{color:var(--cyan);font-size:11px;letter-spacing:2px;font-weight:800}.hero h2{font-size:clamp(28px,4vw,43px);letter-spacing:-1.5px;margin:10px 0}.hero p{color:var(--muted);max-width:680px;line-height:1.65;margin:0}
.panel{background:linear-gradient(145deg,rgba(20,31,50,.96),rgba(13,21,36,.96));border:1px solid var(--line);border-radius:18px;padding:22px;box-shadow:0 18px 60px #0002}
.controls{display:grid;grid-template-columns:2fr 1fr 1fr auto;gap:13px;align-items:end}.field label{display:block;color:var(--muted);font-size:12px;margin:0 0 8px}.field input,.field select{width:100%;background:#0a1220;border:1px solid #2a3a55;border-radius:10px;padding:13px;color:var(--text);outline:none}.field input:focus,.field select:focus{border-color:var(--cyan)}button{border:0;border-radius:10px;padding:14px 22px;font-weight:800;background:linear-gradient(110deg,var(--cyan),#91a8ff);color:#07131e;cursor:pointer;min-height:45px}button:disabled{opacity:.55;cursor:wait}
.hint{font-size:11px;color:var(--muted);margin:12px 0 0}.status{margin-top:16px;color:var(--cyan);font-size:13px;min-height:18px}.hidden{display:none!important}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin:20px 0}.metric{background:var(--panel2);border:1px solid var(--line);padding:18px;border-radius:14px}.metric small{color:var(--muted);display:block;margin-bottom:9px}.metric strong{font-size:23px;letter-spacing:-.6px}.metric em{display:block;color:var(--muted);font-size:11px;font-style:normal;margin-top:6px}
.grid{display:grid;grid-template-columns:1.1fr 2fr;gap:15px}.signal{font-size:36px;font-weight:900;letter-spacing:-1px;margin:14px 0}.signal.BUY{color:var(--green)}.signal.HOLD{color:var(--gold)}.signal.AVOID{color:var(--red)}.muted{color:var(--muted);line-height:1.6}.score{font-size:28px;font-weight:800;margin-top:22px}.section-title{font-size:14px;letter-spacing:.5px;margin:0 0 16px}.chart{min-height:320px}.agents{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:15px}.agent{background:var(--panel2);border:1px solid var(--line);border-radius:14px;padding:18px}.agent h3{margin:0 0 9px;font-size:14px}.agent p{font-size:13px;color:var(--muted);line-height:1.55}.agent pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#b9c9e1;font-size:11px;max-height:180px;overflow:auto}.headlines{padding-left:18px;color:#bdcce1;font-size:13px;line-height:1.8}.notice{margin-top:18px;padding:13px 15px;border:1px solid #66512d;background:#33281955;border-radius:12px;color:#d8c49d;font-size:12px;line-height:1.55}
@media(max-width:760px){.wrap{padding:22px 14px}.controls{grid-template-columns:1fr 1fr}.controls .field:first-child{grid-column:1/-1}.controls button{grid-column:1/-1}.metrics{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.agents{grid-template-columns:1fr}.top{align-items:flex-start}.tag{display:none}}
</style></head><body><main class="wrap">
<header class="top"><div class="brand"><div class="logo">α</div><div><h1>AlphaAgents AI</h1><p>MULTI-AGENT MARKET INTELLIGENCE</p></div></div><div class="tag">RESEARCH LAB · BETA</div></header>
<section class="hero"><div class="eyebrow">SIX SPECIALIST AGENTS. ONE RESEARCH VIEW.</div><h2>See the market from <span style="color:var(--cyan)">every angle.</span></h2><p>Explore stocks across Indian and US markets with technical analysis, XGBoost predictions, risk metrics, fundamentals and news signals — brought together in one workspace.</p></section>
<section class="panel"><div class="controls">
<div class="field"><label>STOCK SYMBOL</label><input id="ticker" value="RELIANCE.NS" placeholder="e.g. RELIANCE.NS, TCS.NS, AAPL"></div>
<div class="field"><label>FORECAST HORIZON</label><select id="horizon"><option value="1">1 trading day</option><option value="5" selected>5 trading days</option><option value="10">10 trading days</option><option value="20">20 trading days</option></select></div>
<div class="field"><label>HISTORY</label><select id="period"><option>2y</option><option selected>5y</option><option>10y</option></select></div>
<button id="run" onclick="analyse()">Analyse stock ↗</button></div>
<p class="hint">Try RELIANCE.NS · TCS.NS · INFY.NS · AAPL · MSFT · TSLA. Use Yahoo Finance ticker symbols.</p><div id="status" class="status"></div></section>
<section id="results" class="hidden">
<div class="metrics">
<div class="metric"><small>LAST CLOSE</small><strong id="close">—</strong><em id="asof">—</em></div>
<div class="metric"><small>MODEL UP PROBABILITY</small><strong id="prob">—</strong><em id="pred">—</em></div>
<div class="metric"><small>HISTORICAL HOLDOUT ACCURACY</small><strong id="accuracy">—</strong><em id="baseline">—</em></div>
<div class="metric"><small>RISK PROFILE</small><strong id="risk">—</strong><em>Based on loaded history</em></div></div>
<div class="grid"><div class="panel"><div class="eyebrow">AGGREGATED RESEARCH SIGNAL</div><div id="signal" class="signal">—</div><p id="summary" class="muted"></p><div class="score" id="score">—</div><small class="muted">Evidence score · heuristic, not a probability</small></div>
<div class="panel"><h3 class="section-title">PRICE HISTORY · LAST 180 SESSIONS</h3><div id="chart" class="chart"></div></div></div>
<h3 class="section-title" style="margin:25px 0 13px">AGENT INTELLIGENCE</h3><div class="agents">
<div class="agent"><h3>01 / Technical Agent</h3><p id="technical"></p><pre id="technicalData"></pre></div>
<div class="agent"><h3>02 / XGBoost ML Agent</h3><p id="ml"></p><pre id="mlData"></pre></div>
<div class="agent"><h3>03 / Risk Agent</h3><p id="riskText"></p><pre id="riskData"></pre></div>
<div class="agent"><h3>04 / Fundamental Agent</h3><p id="fundamentals"></p><pre id="fundamentalsData"></pre></div>
<div class="agent"><h3>05 / News Agent</h3><p id="news"></p><ul id="headlines" class="headlines"></ul></div>
<div class="agent"><h3>06 / Decision Agent</h3><p id="decisionText"></p><pre id="decisionData"></pre></div>
</div><div class="notice">Educational research prototype only — not financial advice or an automated trading system. Model probabilities and historical accuracy do not guarantee future results. Yahoo Finance data is unofficial and may be incomplete or delayed. The 70% accuracy goal is experimental, not guaranteed.</div></section>
</main><script>
const $=id=>document.getElementById(id);
function pretty(obj){return JSON.stringify(obj,null,2)}
async function analyse(){
 const ticker=$('ticker').value.trim().toUpperCase();if(!ticker){$('status').textContent='Enter a ticker symbol first.';return}
 $('run').disabled=true;$('status').textContent='Running market data retrieval and six-agent analysis…';$('results').classList.add('hidden');
 try{
 const response=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ticker,horizon:Number($('horizon').value),period:$('period').value})});
 const data=await response.json();if(!response.ok)throw new Error(data.detail||'Request failed');
 $('results').classList.remove('hidden');$('status').textContent='Analysis complete · '+data.ticker;
 $('close').textContent=Number(data.latest_close).toLocaleString(undefined,{maximumFractionDigits:2});$('asof').textContent='As of '+data.date;
 $('prob').textContent=data.ml.up_probability.toFixed(1)+'%';$('pred').textContent=data.ml.prediction+' over '+data.horizon+' sessions';
 $('accuracy').textContent=(data.ml.accuracy*100).toFixed(1)+'%';$('baseline').textContent='Majority baseline: '+(data.ml.baseline_accuracy*100).toFixed(1)+'%';
 $('risk').textContent=data.risk.risk_level;$('signal').textContent=data.decision.signal;$('signal').className='signal '+data.decision.signal;
 $('summary').textContent=data.decision.summary;$('score').textContent=(data.decision.score>0?'+':'')+data.decision.score.toFixed(1)+'/100';
 $('technical').textContent=data.technical.summary;$('technicalData').textContent=pretty(data.technical.metrics);
 $('ml').textContent=data.ml.summary;$('mlData').textContent=pretty({train_rows:data.ml.train_rows,test_rows:data.ml.test_rows,precision:data.ml.precision,recall:data.ml.recall});
 $('riskText').textContent=data.risk.summary;$('riskData').textContent=pretty(data.risk.metrics);
 $('fundamentals').textContent=data.fundamentals.summary;$('fundamentalsData').textContent=pretty(data.fundamentals.metrics);
 $('news').textContent=data.news.summary;$('headlines').innerHTML='';data.news.headlines.forEach(h=>{const li=document.createElement('li');li.textContent=h;$('headlines').appendChild(li)});
 $('decisionText').textContent='The decision agent combines technical, ML, risk, fundamental and headline evidence using a transparent heuristic.';$('decisionData').textContent=pretty({signal:data.decision.signal,evidence_score:data.decision.score});
 Plotly.newPlot('chart',[{x:data.history.map(x=>x.date),y:data.history.map(x=>x.close),type:'scatter',mode:'lines',line:{color:'#4de1d2',width:2},fill:'tozeroy',fillcolor:'rgba(77,225,210,.07)'}],{paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',margin:{l:48,r:12,t:10,b:35},font:{color:'#8fa2bf'},xaxis:{gridcolor:'#22304a'},yaxis:{gridcolor:'#22304a'},showlegend:false},{displayModeBar:false,responsive:true});
 }catch(e){$('status').textContent='Could not analyse: '+e.message}
 finally{$('run').disabled=false}
}
$('ticker').addEventListener('keydown',e=>{if(e.key==='Enter')analyse()});
</script></body></html>"""
