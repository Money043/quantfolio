# QuantFolio Decision Intelligence

Financial Decision Intelligence Engine for businesses, plus advanced portfolio/quant research lab.

Main promise:

> Upload business financial data and instantly get a profit improvement plan with estimated Rs impact.

QPO compares:

- Classical mean-variance baseline with CVXPY.
- Quantum-style QUBO formulation with Qiskit QAOA when installed.
- Deterministic exact/sampled QUBO fallback so experiments still run without quantum dependencies.
- Risk parity proxy via inverse volatility.
- Black-Litterman lite posterior return model.

It also includes:

- Business financial statement parser for messy CSV/Excel files.
- Decision engine with priority, difficulty, confidence, timeline, and impact.
- Business health scoring system.
- Profit leak detection.
- Scenario simulator.
- Forecasting for revenue, expenses, profit, and cash flow.
- Editable industry benchmark data.
- Executive summary HTML report.

## Quickstart

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run qpo/app/streamlit_app.py
```

## Streamlit Community Cloud Deploy

Use these settings on [Streamlit Community Cloud](https://streamlit.io/cloud):

- Repository: `Money043/quantfolio`
- Branch: `main`
- Main file path: `streamlit_app.py`
- Python version: default `3.12`

Notes:

- `streamlit_app.py` is a root wrapper for `qpo/app/streamlit_app.py`.
- Dependencies are declared in root `requirements.txt`.
- The full business app works on Streamlit Cloud.
- The separate Next.js landing page in `frontend/` should be deployed on Vercel/Netlify/GitHub Pages if you want a standalone marketing site. Streamlit Community Cloud only hosts Streamlit apps.

## Landing Page

The investor/customer landing page lives in `frontend/`.

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

Connect CTA buttons to the Streamlit app with:

```bash
NEXT_PUBLIC_APP_URL=http://127.0.0.1:8501
NEXT_PUBLIC_SAMPLE_REPORT_URL=/sample-report.html
```

Production build:

```bash
cd frontend
npm run build
npm run start
```

Demo flow:

1. Open the app.
2. Click `One-click demo mode`.
3. Review `Overview`, `Recommendations`, `Scenario Simulator`, and `Reports`.
4. Click `Download executive report HTML`.

For Qiskit:

```bash
pip install -r requirements-quantum.txt
```

Docker:

```bash
docker build -t quantfolio-qpo .
docker run --rm -p 8501:8501 quantfolio-qpo
```

## CSV Format

Use wide price data:

```csv
date,RELIANCE,TCS,HDFCBANK,INFY,ICICIBANK
2025-01-01,1200,3500,1500,1400,900
```

First column may be `date`, `datetime`, `timestamp`, or any date-like first column.

## Reproducible Experiment

```bash
python -m qpo.experiment
```

Outputs:

- `experiments/qpo_<timestamp>.json`
- `experiments/qpo_<timestamp>.html`

## Architecture

- `qpo/data`: CSV ingestion, returns, covariance, risk metrics.
- `qpo/solvers/base.py`: common `OptimizationResult` and solver protocol.
- `qpo/solvers/classical.py`: CVXPY mean-variance baseline plus fallback.
- `qpo/solvers/quantum.py`: QUBO/QAOA adapter plus exact/sampled fallback.
- `qpo/portfolio_models.py`: risk parity, Black-Litterman lite, factor exposure estimation.
- `qpo/constraints.py`: sector caps, turnover blending, liquidity filters, lot-size rounding.
- `qpo/company_finance.py`: company finance diagnostics, recommendations, cash-flow forecast.
- `qpo/business/parser.py`: messy statement, bank, and expense parsing.
- `qpo/business/metrics.py`: normalized business metrics.
- `qpo/business/scores.py`: Profit Efficiency, Cost Discipline, Cash Health, Revenue Stability, Margin Quality, Growth Readiness, Overall Business Health.
- `qpo/business/decision_engine.py`: turns issues into concrete decisions with Rs impact.
- `qpo/business/recommendations.py`: impact estimation and pricing scenarios.
- `qpo/business/scenarios.py`: before/after business simulation.
- `qpo/business/forecasting.py`: rolling average and linear trend forecast.
- `qpo/business/benchmarks.py`: editable industry benchmark layer.
- `qpo/business/profit_leaks.py`: profit leak detection.
- `qpo/business/report.py`: one-page executive report.
- `benchmarks/industry_benchmarks.json`: editable benchmark values.
- `qpo/backtest.py`: static allocation backtest and solver comparison.
- `qpo/reports/html.py`: quant-readable comparison report.
- `qpo/app/streamlit_app.py`: Streamlit UI.

## Demo Screenshots

Add screenshots to `docs/screenshots/` after running demo mode:

```text
docs/screenshots/01-overview.png
docs/screenshots/02-health-scores.png
docs/screenshots/03-profit-leaks.png
docs/screenshots/04-recommendations.png
docs/screenshots/05-scenario-simulator.png
docs/screenshots/06-executive-report.png
```

Suggested README preview layout:

| Screen | What to show |
| --- | --- |
| Overview | Overall Business Health, Profit Efficiency, Top Problems, Top Actions |
| Recommendations | Priority, timeline, confidence, estimated Rs impact |
| Scenario Simulator | Before vs after revenue, costs, profit, cash, margin |
| Reports | One-page executive report and download button |

## MVP Scope

This is credible experimentation software, not a claim of live quantum advantage. Current quantum path benchmarks QAOA/QUBO workflows against classical baselines and records backend metadata for inspection.

## Real-World Constraint Metadata

Optional asset metadata CSV:

```csv
asset,sector,liquidity
RELIANCE,Energy,850000000
TCS,IT,720000000
```

## Company Financials

Optional company finance CSV:

```csv
period,revenue,cogs,opex,operating_cash_flow
2026-03-31,15700000,8320000,4520000,1210000
```
