from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Protocol

import pandas as pd

from qpo.config import OptimizationConfig
from qpo.data.metrics import MarketInputs, portfolio_metrics


@dataclass(frozen=True)
class OptimizationResult:
    solver_name: str
    status: str
    weights: pd.Series
    objective_value: float
    elapsed_seconds: float
    metrics: dict[str, float]
    metadata: dict[str, object] = field(default_factory=dict)

    def allocations(self) -> pd.DataFrame:
        frame = self.weights.rename("weight").to_frame()
        return frame[frame["weight"].abs() > 1e-8].sort_values("weight", ascending=False)


class PortfolioSolver(Protocol):
    name: str

    def solve(self, market: MarketInputs, config: OptimizationConfig) -> OptimizationResult:
        ...


class TimedSolver:
    name: str

    def solve(self, market: MarketInputs, config: OptimizationConfig) -> OptimizationResult:
        config.validate(len(market.expected_returns))
        start = perf_counter()
        status, weights, objective, metadata = self._solve(market, config)
        elapsed = perf_counter() - start
        metrics = portfolio_metrics(weights, market.returns)
        return OptimizationResult(
            solver_name=self.name,
            status=status,
            weights=weights,
            objective_value=float(objective),
            elapsed_seconds=elapsed,
            metrics=metrics,
            metadata=metadata,
        )

    def _solve(self, market: MarketInputs, config: OptimizationConfig):
        raise NotImplementedError
