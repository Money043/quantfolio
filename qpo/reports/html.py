from __future__ import annotations

import json
from html import escape

import pandas as pd
import plotly.graph_objects as go
from plotly.io import to_html

from qpo.backtest import run_static_backtest
from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs
from qpo.solvers.base import OptimizationResult


def build_comparison_report(
    market: MarketInputs,
    results: list[OptimizationResult],
    summary: pd.DataFrame,
    config: OptimizationConfig,
) -> str:
    allocations = _allocation_chart(results)
    equity = _equity_chart(market, results, config)
    metadata = {
        "config": config.__dict__,
        "assets": list(market.expected_returns.index),
        "observations": len(market.returns),
        "solvers": [r.metadata for r in results],
    }
    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>QuantFolio QPO Report</title>
  <style>
    body {{ font-family: Inter, system-ui, -apple-system, Segoe UI, sans-serif; margin: 32px; color: #17202a; }}
    h1, h2 {{ margin-bottom: 8px; }}
    table {{ border-collapse: collapse; width: 100%; margin: 18px 0; }}
    th, td {{ border: 1px solid #d6dee6; padding: 8px 10px; text-align: right; }}
    th:first-child, td:first-child {{ text-align: left; }}
    th {{ background: #eef3f7; }}
    code, pre {{ background: #f5f7fa; padding: 12px; display: block; overflow: auto; }}
  </style>
</head>
<body>
  <h1>QuantFolio QPO Classical vs Quantum Report</h1>
  <p>Run compares constrained classical mean-variance optimizer with QUBO/QAOA portfolio search.</p>
  <h2>Solver Metrics</h2>
  {summary.round(6).to_html()}
  <h2>Allocations</h2>
  {allocations}
  <h2>Static Backtest Equity Curves</h2>
  {equity}
  <h2>Reproducibility Metadata</h2>
  <pre>{escape(json.dumps(metadata, indent=2, default=str))}</pre>
</body>
</html>"""


def _allocation_chart(results: list[OptimizationResult]) -> str:
    fig = go.Figure()
    for result in results:
        fig.add_bar(x=result.weights.index, y=result.weights.values, name=result.solver_name)
    fig.update_layout(barmode="group", yaxis_title="Weight", xaxis_title="Asset", height=430)
    return to_html(fig, include_plotlyjs="cdn", full_html=False)


def _equity_chart(market: MarketInputs, results: list[OptimizationResult], config: OptimizationConfig) -> str:
    fig = go.Figure()
    for result in results:
        backtest = run_static_backtest(market, result.weights, config)
        fig.add_scatter(
            x=backtest.index,
            y=backtest["equity_curve"],
            mode="lines",
            name=result.solver_name,
        )
    fig.update_layout(yaxis_title="Equity", xaxis_title="Date", height=430)
    return to_html(fig, include_plotlyjs=False, full_html=False)
