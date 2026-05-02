from __future__ import annotations

import pandas as pd

from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs, portfolio_metrics
from qpo.solvers.base import PortfolioSolver


def run_static_backtest(market: MarketInputs, weights: pd.Series, config: OptimizationConfig) -> pd.DataFrame:
    aligned = weights.reindex(market.returns.columns).fillna(0.0)
    gross = market.returns @ aligned
    cost = config.transaction_cost_bps / 10_000
    net = gross.copy()
    if len(net):
        net.iloc[0] -= cost * aligned.abs().sum()
    return pd.DataFrame(
        {
            "gross_return": gross,
            "net_return": net,
            "equity_curve": (1 + net).cumprod(),
        }
    )


def compare_solvers(
    market: MarketInputs,
    config: OptimizationConfig,
    solvers: list[PortfolioSolver],
) -> tuple[list, pd.DataFrame]:
    results = [solver.solve(market, config) for solver in solvers]
    rows = []
    for result in results:
        row = {
            "solver": result.solver_name,
            "status": result.status,
            "objective": result.objective_value,
            "elapsed_seconds": result.elapsed_seconds,
            **result.metrics,
        }
        rows.append(row)
    return results, pd.DataFrame(rows).set_index("solver")
