from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


TRADING_DAYS = 252


@dataclass(frozen=True)
class MarketInputs:
    prices: pd.DataFrame
    returns: pd.DataFrame
    expected_returns: pd.Series
    covariance: pd.DataFrame
    correlation: pd.DataFrame


def compute_market_inputs(prices: pd.DataFrame) -> MarketInputs:
    returns = prices.pct_change().replace([np.inf, -np.inf], np.nan).dropna(how="any")
    if len(returns) < 5:
        raise ValueError("Need at least 6 price rows to estimate returns.")
    expected_returns = returns.mean() * TRADING_DAYS
    covariance = returns.cov() * TRADING_DAYS
    correlation = returns.corr()
    return MarketInputs(
        prices=prices,
        returns=returns,
        expected_returns=expected_returns,
        covariance=covariance,
        correlation=correlation,
    )


def portfolio_metrics(weights: pd.Series, returns: pd.DataFrame, risk_free_rate: float = 0.0) -> dict[str, float]:
    weights = weights.reindex(returns.columns).fillna(0.0)
    portfolio_returns = returns @ weights
    annual_return = float(portfolio_returns.mean() * TRADING_DAYS)
    annual_vol = float(portfolio_returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
    sharpe = (annual_return - risk_free_rate) / annual_vol if annual_vol > 0 else 0.0
    cumulative = (1 + portfolio_returns).cumprod()
    drawdown = cumulative / cumulative.cummax() - 1
    downside = portfolio_returns[portfolio_returns < 0]
    downside_vol = float(downside.std(ddof=1) * np.sqrt(TRADING_DAYS)) if len(downside) > 1 else 0.0
    sortino = (annual_return - risk_free_rate) / downside_vol if downside_vol > 0 else 0.0
    return {
        "annual_return": annual_return,
        "annual_volatility": annual_vol,
        "sharpe": float(sharpe),
        "sortino": float(sortino),
        "max_drawdown": float(drawdown.min()),
    }
