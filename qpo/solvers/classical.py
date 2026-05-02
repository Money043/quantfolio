from __future__ import annotations

import numpy as np
import pandas as pd

from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs
from qpo.solvers.base import TimedSolver


class ClassicalMeanVarianceSolver(TimedSolver):
    name = "classical_cvxpy_mean_variance"

    def _solve(self, market: MarketInputs, config: OptimizationConfig):
        try:
            return self._solve_cvxpy(market, config)
        except Exception as exc:
            weights = _greedy_cardinality_weights(market.expected_returns, market.covariance, config)
            objective = _objective(weights, market.expected_returns, market.covariance, config.risk_aversion)
            return (
                "fallback_greedy",
                weights,
                objective,
                {"backend": "greedy", "reason": str(exc)},
            )

    def _solve_cvxpy(self, market: MarketInputs, config: OptimizationConfig):
        import cvxpy as cp

        assets = list(market.expected_returns.index)
        n = len(assets)
        mu = market.expected_returns.to_numpy(dtype=float)
        sigma = _positive_semidefinite(market.covariance.to_numpy(dtype=float))

        w = cp.Variable(n)
        objective = cp.Maximize(mu @ w - config.risk_aversion * cp.quad_form(w, sigma))
        constraints = [cp.sum(w) == config.budget, w >= 0, w <= config.max_weight]
        problem = cp.Problem(objective, constraints)
        problem.solve(solver=cp.CLARABEL, verbose=False)

        if w.value is None:
            raise RuntimeError(f"CVXPY failed with status {problem.status}")

        raw = pd.Series(np.maximum(w.value, 0.0), index=assets)
        weights = _enforce_cardinality(raw, market.expected_returns, config)
        objective_value = _objective(weights, market.expected_returns, market.covariance, config.risk_aversion)
        return problem.status, weights, objective_value, {"backend": "cvxpy", "cvxpy_status": problem.status}


def _positive_semidefinite(matrix: np.ndarray) -> np.ndarray:
    matrix = (matrix + matrix.T) / 2
    eigvals, eigvecs = np.linalg.eigh(matrix)
    eigvals = np.clip(eigvals, 1e-8, None)
    return eigvecs @ np.diag(eigvals) @ eigvecs.T


def _enforce_cardinality(weights: pd.Series, mu: pd.Series, config: OptimizationConfig) -> pd.Series:
    selected = weights.sort_values(ascending=False).head(config.cardinality).index
    capped = weights.loc[selected].clip(lower=0.0, upper=config.max_weight)
    if capped.sum() <= 0:
        capped = mu.loc[selected].clip(lower=0.0)
    if capped.sum() <= 0:
        capped = pd.Series(1.0, index=selected)
    capped = _normalize_with_cap(capped, config.budget, config.max_weight)
    result = pd.Series(0.0, index=weights.index)
    result.loc[selected] = capped
    return result


def _greedy_cardinality_weights(mu: pd.Series, cov: pd.DataFrame, config: OptimizationConfig) -> pd.Series:
    vol = np.sqrt(np.maximum(np.diag(cov.to_numpy(dtype=float)), 1e-12))
    score = pd.Series(mu.to_numpy() / vol, index=mu.index)
    selected = score.sort_values(ascending=False).head(config.cardinality).index
    raw = mu.loc[selected].clip(lower=0.0)
    if raw.sum() <= 0:
        raw = pd.Series(1.0, index=selected)
    weights = pd.Series(0.0, index=mu.index)
    weights.loc[selected] = _normalize_with_cap(raw, config.budget, config.max_weight)
    return weights


def _objective(weights: pd.Series, mu: pd.Series, cov: pd.DataFrame, risk_aversion: float) -> float:
    w = weights.reindex(mu.index).fillna(0.0).to_numpy(dtype=float)
    return float(mu.to_numpy(dtype=float) @ w - risk_aversion * (w @ cov.to_numpy(dtype=float) @ w))


def _normalize_with_cap(raw: pd.Series, budget: float, max_weight: float) -> pd.Series:
    weights = raw.clip(lower=0.0).astype(float)
    if weights.sum() <= 0:
        weights = pd.Series(1.0, index=raw.index)
    weights = weights / weights.sum() * budget
    capped = pd.Series(0.0, index=weights.index)
    free = set(weights.index)
    remaining_budget = budget
    while free:
        free_weights = weights.loc[list(free)]
        scaled = free_weights / free_weights.sum() * remaining_budget
        over = scaled[scaled > max_weight].index
        if over.empty:
            capped.loc[scaled.index] = scaled
            break
        capped.loc[over] = max_weight
        remaining_budget -= max_weight * len(over)
        free.difference_update(over)
    return capped
