from dataclasses import dataclass


@dataclass(frozen=True)
class OptimizationConfig:
    risk_aversion: float = 0.7
    cardinality: int = 5
    budget: float = 1.0
    long_only: bool = True
    max_weight: float = 0.35
    transaction_cost_bps: float = 10.0
    rebalance_frequency: str = "M"
    random_seed: int = 7
    qaoa_reps: int = 2
    quantum_samples: int = 512
    min_liquidity: float = 0.0
    turnover_limit: float | None = None
    min_lot_size: float = 0.0
    sector_max_weight: float | None = None

    def validate(self, asset_count: int) -> None:
        if asset_count < 2:
            raise ValueError("Need at least two assets.")
        if not 0 < self.risk_aversion:
            raise ValueError("risk_aversion must be positive.")
        if not 1 <= self.cardinality <= asset_count:
            raise ValueError("cardinality must be between 1 and asset_count.")
        if not 0 < self.max_weight <= 1:
            raise ValueError("max_weight must be in (0, 1].")
        if self.cardinality * self.max_weight < self.budget:
            raise ValueError("cardinality * max_weight must cover budget.")
