from __future__ import annotations

from dataclasses import dataclass

from qpo.business.metrics import BusinessMetrics


@dataclass(frozen=True)
class ImpactEstimate:
    """Financial impact estimate for a recommendation."""

    monthly_impact: float
    annual_impact: float
    conservative_case: float
    realistic_case: float
    best_case: float


def estimate_expense_savings(metrics: BusinessMetrics, benchmark: dict[str, float]) -> ImpactEstimate:
    """Estimate savings from reducing expense ratio to benchmark."""
    excess_ratio = max(0.0, metrics.expense_ratio - benchmark["expense_ratio"])
    realistic = metrics.revenue * excess_ratio
    return _cases(realistic)


def estimate_cogs_savings(metrics: BusinessMetrics, benchmark: dict[str, float]) -> ImpactEstimate:
    """Estimate profit gain from improving gross margin to benchmark."""
    gross_gap = max(0.0, benchmark["gross_margin"] - metrics.gross_margin)
    realistic = metrics.revenue * gross_gap
    return _cases(realistic)


def estimate_cash_unlocked(metrics: BusinessMetrics, benchmark: dict[str, float]) -> ImpactEstimate:
    """Estimate monthly cash unlocked from improving collections."""
    gap = max(0.0, benchmark.get("cash_conversion", 0.12) - metrics.cash_conversion)
    realistic = metrics.revenue * gap
    return _cases(realistic)


def price_increase_scenarios(metrics: BusinessMetrics) -> dict[str, ImpactEstimate]:
    """Estimate extra revenue from price increases, before demand elasticity."""
    return {f"{pct}%": _cases(metrics.revenue * pct / 100) for pct in (3, 5, 10)}


def _cases(realistic: float) -> ImpactEstimate:
    return ImpactEstimate(
        monthly_impact=float(realistic),
        annual_impact=float(realistic * 12),
        conservative_case=float(realistic * 0.5),
        realistic_case=float(realistic),
        best_case=float(realistic * 1.5),
    )
