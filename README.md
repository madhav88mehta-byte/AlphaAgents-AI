# AlphaAgents AI 📈

Multi-agent stock research dashboard powered by Yahoo Finance data.

## Features
- Search Yahoo Finance tickers: NSE (e.g. `RELIANCE.NS`), BSE (e.g. `RELIANCE.BO`) and US (e.g. `AAPL`).
- Daily historical prices and interactive chart.
- XGBoost direction classifier for 1, 5, 10 or 20 trading days.
- Technical, ML, risk, fundamental and headline-analysis agents.
- Evidence aggregation into experimental BUY / HOLD / AVOID labels.

## Run locally
Python 3.11 or 3.12 is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Deploy on Streamlit Community Cloud by selecting this repository, branch `main`, and main file `app.py`. Install dependencies from `requirements.txt`.

## Important
This is an educational research prototype, not an automated trading system or personalized investment advice. A 70% accuracy rate is not guaranteed. Yahoo Finance access is unofficial through yfinance; data and fields may be incomplete or change. The holdout score is historical and does not predict future accuracy. Fundamental fields and news may be unavailable. News tone uses a basic keyword heuristic.
