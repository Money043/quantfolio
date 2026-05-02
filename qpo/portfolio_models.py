from __future__ import annotations

import numpy as np
import pandas as pd

from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs, portfolio_metrics
from qpo.solvers.base import OptimizationResult, TimedSolver


class RiskParitySolver(TimedSolver):
    name = "risk_parity_inverse_vol"

    def _solve(self, market: MarketInputs, config: OptimizationConfig):
        vol = pd.Series(np.sqrt(np.diag(market.covariance)), index=market.expected_returns.index)
        inv = 1 / vol.replace(0, np.nan)
        selected = inv.sort_values(ascending=False).head(config.cardinality).index
        weights = _allocate_with_cap(inv.loc[selected], market.expected_returns.index, config)
        objective = _utility(weights, market, config)
        return "inverse_vol_closed_form", weights, objective, {"model": "risk_parity_proxy"}


class BlackLittermanSolver(TimedSolver):
    name = "black_litterman_lite"

    def __init__(self, market_caps: pd.Series | None = None, views: pd.Series | None = None, tau: float = 0.05):
        self.market_caps = market_caps
        self.views = views
        self.tau = tau

    def _solve(self, market: MarketInputs, config: OptimizationConfig):
        caps = self.market_caps.reindex(market.expected_returns.index) if self.market_caps is not None else None
        prior_weights = caps / caps.sum() if caps is not None and caps.sum() > 0 else pd.Series(
            1 / len(market.expected_returns), index=market.expected_returns.index
        )
        prior_returns = config.risk_aversion * (market.covariance @ prior_weights)
        views = self.views.reindex(prior_returns.index).fillna(0.0) if self.views is not None else market.expected_returns
        posterior = (1 - self.tau) * prior_returns + self.tau * views
        score = posterior / pd.Series(np.sqrt(np.diag(market.covariance)), index=posterior.index).replace(0, np.nan)
        selected = score.sort_values(ascending=False).head(config.cardinality).index
        raw = posterior.loc[selected].clip(lower=0.0)
        if raw.sum() <= 0:
            raw = pd.Series(1.0, index=selected)
        weights = _allocate_with_cap(raw, posterior.index, config)
        objective = _utility(weights, market, config)
        return "posterior_return_rank", weights, objective, {"model": "black_litterman_lite", "tau": self.tau}


def factor_exposures(returns: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    aligned = returns.join(factors, how="inner", rsuffix="_factor")
    y = aligned[returns.columns]
    x = aligned[factors.columns]
    x = (x - x.mean()) / x.std(ddof=1).replace(0, np.nan)
    x = x.fillna(0.0)
    design = np.column_stack([np.ones(len(x)), x.to_numpy()])
    rows = {}
    for asset in y.columns:
        beta, *_ = np.linalg.lstsq(design, y[asset].to_numpy(), rcond=None)
        rows[asset] = dict(zip(["alpha", *factors.columns], beta, strict=True))
    return pd.DataFrame.from_dict(rows, orient="index")


def summarize_portfolio_model(weights: pd.Series, market: MarketInputs) -> dict[str, float]:
    return portfolio_metrics(weights, market.returns)


def _utility(weights: pd.Series, market: MarketInputs, config: OptimizationConfig) -> float:
    w = weights.reindex(market.expected_returns.index).fillna(0.0).to_numpy()
    return float(market.expected_returns.to_numpy() @ w - config.risk_aversion * (w @ market.covariance.to_numpy() @ w))


def _allocate_with_cap(raw: pd.Series, full_index: pd.Index, config: OptimizationConfig) -> pd.Series:
    selected = raw.clip(lower=0.0).astype(float)
    if selected.sum() <= 0:
        selected = pd.Series(1.0, index=raw.index)
    selected = selected / selected.sum()
    capped = pd.Series(0.0, index=selected.index)
    free = set(selected.index)
    remaining = config.budget
    while free:
        free_weights = selected.loc[list(free)]
        scaled = free_weights / free_weights.sum() * remaining
        over = scaled[scaled > config.max_weight].index
        if over.empty:
            capped.loc[scaled.index] = scaled
            break
        capped.loc[over] = config.max_weight
        remaining -= config.max_weight * len(over)
        free.difference_update(over)
    weights = pd.Series(0.0, index=full_index)
    weights.loc[capped.index] = capped
    return weights / weights.sum()
