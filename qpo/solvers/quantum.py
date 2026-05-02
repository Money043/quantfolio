from __future__ import annotations

import itertools
import math

import numpy as np
import pandas as pd

from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs
from qpo.solvers.base import TimedSolver


class QuantumQAOASolver(TimedSolver):
    name = "quantum_qaoa_qubo"

    def _solve(self, market: MarketInputs, config: OptimizationConfig):
        assets = list(market.expected_returns.index)
        if len(assets) > 24:
            weights, meta = _sampled_qubo_search(market, config)
            return "sampled_qubo_large_universe", weights, _objective(weights, market, config), meta

        try:
            weights, meta = _qiskit_qaoa(market, config)
            return "qiskit_qaoa", weights, _objective(weights, market, config), meta
        except Exception as exc:
            weights, meta = _exact_or_sampled_qubo_search(market, config)
            meta["fallback_reason"] = str(exc)
            return "fallback_qubo_search", weights, _objective(weights, market, config), meta


def _qiskit_qaoa(market: MarketInputs, config: OptimizationConfig):
    from qiskit.primitives import Sampler
    from qiskit_algorithms import QAOA
    from qiskit_algorithms.optimizers import COBYLA
    from qiskit_optimization.algorithms import MinimumEigenOptimizer
    from qiskit_optimization import QuadraticProgram

    assets = list(market.expected_returns.index)
    qp = _build_quadratic_program(market, config)
    qaoa = QAOA(sampler=Sampler(), optimizer=COBYLA(maxiter=80), reps=config.qaoa_reps)
    result = MinimumEigenOptimizer(qaoa).solve(qp)
    bitstring = np.array(result.x, dtype=int)
    weights = _bits_to_weights(bitstring, assets, config)
    return weights, {"backend": "qiskit", "qaoa_reps": config.qaoa_reps, "raw_fval": float(result.fval)}


def _build_quadratic_program(market: MarketInputs, config: OptimizationConfig):
    from qiskit_optimization import QuadraticProgram

    assets = list(market.expected_returns.index)
    mu = market.expected_returns.to_numpy(dtype=float)
    cov = market.covariance.to_numpy(dtype=float)
    qp = QuadraticProgram("portfolio_qubo")
    for asset in assets:
        qp.binary_var(asset)
    linear = {asset: -float(mu[i]) for i, asset in enumerate(assets)}
    quadratic = {}
    for i, left in enumerate(assets):
        for j, right in enumerate(assets):
            quadratic[(left, right)] = float(config.risk_aversion * cov[i, j])
    qp.minimize(linear=linear, quadratic=quadratic)
    qp.linear_constraint(
        linear={asset: 1 for asset in assets},
        sense="==",
        rhs=config.cardinality,
        name="cardinality",
    )
    return qp


def _exact_or_sampled_qubo_search(market: MarketInputs, config: OptimizationConfig):
    n = len(market.expected_returns)
    if n <= 22 and math.comb(n, config.cardinality) <= 200_000:
        return _exact_qubo_search(market, config)
    return _sampled_qubo_search(market, config)


def _exact_qubo_search(market: MarketInputs, config: OptimizationConfig):
    assets = list(market.expected_returns.index)
    best_bits = None
    best_value = np.inf
    for chosen in itertools.combinations(range(len(assets)), config.cardinality):
        bits = np.zeros(len(assets), dtype=int)
        bits[list(chosen)] = 1
        value = _qubo_value(bits, market, config)
        if value < best_value:
            best_value = value
            best_bits = bits
    weights = _bits_to_weights(best_bits, assets, config)
    return weights, {"backend": "exact_binary_qubo", "searched": "combinations"}


def _sampled_qubo_search(market: MarketInputs, config: OptimizationConfig):
    rng = np.random.default_rng(config.random_seed)
    assets = list(market.expected_returns.index)
    n = len(assets)
    best_bits = None
    best_value = np.inf
    for _ in range(config.quantum_samples):
        chosen = rng.choice(n, size=config.cardinality, replace=False)
        bits = np.zeros(n, dtype=int)
        bits[chosen] = 1
        value = _qubo_value(bits, market, config)
        if value < best_value:
            best_bits = bits
            best_value = value
    weights = _bits_to_weights(best_bits, assets, config)
    return weights, {"backend": "seeded_sampled_qubo", "samples": config.quantum_samples}


def _qubo_value(bits: np.ndarray, market: MarketInputs, config: OptimizationConfig) -> float:
    mu = market.expected_returns.to_numpy(dtype=float)
    cov = market.covariance.to_numpy(dtype=float)
    k = max(bits.sum(), 1)
    w = bits / k
    return float(config.risk_aversion * (w @ cov @ w) - mu @ w)


def _bits_to_weights(bits: np.ndarray, assets: list[str], config: OptimizationConfig) -> pd.Series:
    weights = pd.Series(0.0, index=assets)
    selected = [asset for bit, asset in zip(bits, assets, strict=True) if bit]
    if selected:
        weights.loc[selected] = config.budget / len(selected)
    return weights


def _objective(weights: pd.Series, market: MarketInputs, config: OptimizationConfig) -> float:
    w = weights.reindex(market.expected_returns.index).fillna(0.0).to_numpy(dtype=float)
    mu = market.expected_returns.to_numpy(dtype=float)
    cov = market.covariance.to_numpy(dtype=float)
    return float(mu @ w - config.risk_aversion * (w @ cov @ w))
