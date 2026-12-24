import streamlit as st
import plotly.graph_objects as go
from data.market_data import fetch_market_data, fetch_fundamentals, fetch_news
from agents.technical_agent import analyze_technicals
from agents.ml_agent import train_and_predict
from agents.risk_agent import analyze_risk
from agents.fundamental_agent import analyze_fundamentals
from agents.news_agent import analyze_news
from agents.decision_agent import make_decision

st.set_page_config(page_title="AlphaAgents AI", page_icon="📈", layout="wide")
st.title("📈 AlphaAgents AI")
st.caption("Multi-agent stock research laboratory • Yahoo Finance")

with st.sidebar:
    st.header("Stock research")
    market = st.selectbox("Market", ["Auto-detect ticker", "India — NSE", "India — BSE", "USA"])
    symbol = st.text_input("Stock ticker", "RELIANCE").strip().upper()
    horizon = st.selectbox("Prediction horizon (trading days)", [1, 5, 10, 20], index=1)
    period = st.selectbox("Historical data", ["2y", "5y", "10y"], index=1)
    run = st.button("Analyse stock", type="primary", use_container_width=True)

def resolve_ticker(s, m):
    if not s:
        raise ValueError("Enter a ticker symbol.")
    if m == "India — NSE" and not s.endswith(".NS"): return s + ".NS"
    if m == "India — BSE" and not s.endswith(".BO"): return s + ".BO"
    return s

st.markdown("Search Yahoo Finance symbols such as `RELIANCE.NS`, `TCS.NS`, `AAPL`, `MSFT` or `TSLA`.")
if run:
    try:
        ticker = resolve_ticker(symbol, market)
        with st.spinner(f"Fetching {ticker} and running agents..."):
            prices = fetch_market_data(ticker, period)
            if prices is None or prices.empty or len(prices) < 300:
                st.error("Insufficient price history. Check the ticker or choose a longer period.")
                st.stop()
            technical = analyze_technicals(prices)
            ml = train_and_predict(prices, horizon)
            risk = analyze_risk(prices)
            fundamentals = analyze_fundamentals(fetch_fundamentals(ticker))
            news = analyze_news(fetch_news(ticker))
            decision = make_decision(technical, ml, risk, fundamentals, news)

        st.subheader(f"Research report: {ticker}")
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Latest close", f"{prices.Close.iloc[-1]:,.2f}")
        c2.metric("Up probability", f"{ml['up_probability']:.1f}%")
        c3.metric("Holdout accuracy", f"{ml['accuracy']*100:.1f}%")
        c4.metric("Risk level", risk["risk_level"])
        st.info("Experimental research only. Historical results and model probabilities do not guarantee future performance.")
        left,right = st.columns([1,2])
        with left:
            st.markdown(f"## {decision['signal']}")
            st.write(decision["summary"])
            st.metric("Evidence score", f"{decision['score']:+.1f}/100")
        with right:
            fig = go.Figure(go.Scatter(x=prices.index, y=prices.Close, name="Adjusted close"))
            fig.update_layout(template="plotly_white", height=350, margin=dict(l=8,r=8,t=20,b=8))
            st.plotly_chart(fig, use_container_width=True)
        tabs = st.tabs(["Technical agent","ML agent","Risk agent","Fundamental agent","News agent"])
        with tabs[0]:
            st.write(technical["summary"]); st.json(technical["metrics"])
        with tabs[1]:
            st.write(ml["summary"])
            st.write(f"Train rows: {ml['train_rows']} · Test rows: {ml['test_rows']}")
            st.write(f"Majority baseline accuracy: {ml['baseline_accuracy']*100:.1f}%")
            st.write(f"Up precision: {ml['precision']:.3f} · Up recall: {ml['recall']:.3f}")
            st.caption("Chronological holdout with a horizon-sized purge gap. A fuller walk-forward evaluation is needed.")
        with tabs[2]:
            st.write(risk["summary"]); st.json(risk["metrics"])
        with tabs[3]:
            st.write(fundamentals["summary"]); st.json(fundamentals["metrics"])
        with tabs[4]:
            st.write(news["summary"])
            for headline in news["headlines"]: st.markdown(f"- {headline}")
    except Exception as exc:
        st.error(f"Analysis failed: {exc}")
        st.caption("Yahoo Finance availability can change. Check ticker spelling and internet connection.")
else:
    st.subheader("Your stock research workspace")
    st.write("Choose a ticker and click **Analyse stock**.")
    st.markdown("- Technical indicators: RSI, EMA, MACD and momentum\n- XGBoost price-direction model\n- Risk, fundamentals and news agents\n- Decision agent: BUY / HOLD / AVOID research signal")
