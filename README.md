# AlphaAgents AI 📈

A Vercel-hosted multi-agent stock research application. The browser dashboard is served by FastAPI, while Python agents fetch Yahoo Finance data and calculate technical, ML, risk, fundamental and headline signals.

## Stack
- Vercel Python runtime + FastAPI
- Yahoo Finance via yfinance
- XGBoost + scikit-learn
- Vanilla HTML/CSS/JavaScript dashboard + Plotly chart

## Deploy on Vercel
1. Import `madhav88mehta-byte/AlphaAgents-AI` into Vercel (or keep the existing project connected).
2. Set the project root to the repository root.
3. Framework preset: **FastAPI** (or let Vercel detect it from `main.py` and `requirements.txt`).
4. Deploy. No environment variables are required.
5. Test `/api/health`, then analyse `RELIANCE.NS`, `TCS.NS` or `AAPL`.

Vercel detects the top-level FastAPI object named `app` in `main.py`. The root route serves the dashboard and `POST /api/analyze` runs the agent pipeline.

## Local run
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000.

## Research limitations
This is an educational research prototype, not an automated trading system or personalized investment advice. A 70% accuracy rate is an experimental target, never a guarantee. Yahoo Finance access through yfinance is unofficial; data and fields can be incomplete or change. The holdout score is historical and does not predict future accuracy. News tone is a basic keyword heuristic.
