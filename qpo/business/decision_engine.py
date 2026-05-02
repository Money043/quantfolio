from __future__ import annotations

from dataclasses import asdict, dataclass

from qpo.business.metrics import BusinessMetrics
from qpo.business.recommendations import (
    ImpactEstimate,
    estimate_cash_unlocked,
    estimate_cogs_savings,
    estimate_expense_savings,
)


@dataclass(frozen=True)
class Decision:
    """Concrete business decision with impact, priority, confidence, and explanation."""

    issue_detected: str
    recommended_action: str
    financial_impact_estimate: ImpactEstimate
    priority: str
    difficulty: str
    timeline: str
    confidence_score: float
    affected_metric: str
    explanation: str

    def to_dict(self) -> dict:
        data = asdict(self)
        return data


def build_decisions(metrics: BusinessMetrics, benchmark: dict[str, float]) -> list[Decision]:
    """Convert benchmark gaps into decision-grade recommendations."""
    decisions: list[Decision] = []
    if metrics.expense_ratio > benchmark["expense_ratio"]:
        excess = metrics.expense_ratio - benchmark["expense_ratio"]
        decisions.append(
            Decision(
                issue_detected="Costs are above industry benchmark.",
                recommended_action=f"Reduce admin and operating expenses by {excess * 100:.1f}% of revenue.",
                financial_impact_estimate=estimate_expense_savings(metrics, benchmark),
                priority="High" if excess > 0.08 else "Medium",
                difficulty="Medium",
                timeline="30-60 days",
                confidence_score=0.82,
                affected_metric="expense_ratio",
                explanation="Bringing costs closer to benchmark directly improves operating profit.",
            )
        )
    if metrics.gross_margin < benchmark["gross_margin"]:
        gap = benchmark["gross_margin"] - metrics.gross_margin
        decisions.append(
            Decision(
                issue_detected="Gross margin is below industry benchmark.",
                recommended_action=f"Reduce vendor/direct costs by {gap * 100:.1f}% of revenue or raise prices.",
                financial_impact_estimate=estimate_cogs_savings(metrics, benchmark),
                priority="High",
                difficulty="Medium",
                timeline="30-90 days",
                confidence_score=0.78,
                affected_metric="gross_margin",
                explanation="Direct cost improvement lifts profit without requiring more sales.",
            )
        )
    if metrics.cash_conversion < benchmark.get("cash_conversion", 0.12):
        gap = benchmark.get("cash_conversion", 0.12) - metrics.cash_conversion
        decisions.append(
            Decision(
                issue_detected="Cash collection is weak.",
                recommended_action=f"Improve collections by {gap * 100:.1f}% of revenue through faster invoices and deposits.",
                financial_impact_estimate=estimate_cash_unlocked(metrics, benchmark),
                priority="High",
                difficulty="Low",
                timeline="14-45 days",
                confidence_score=0.74,
                affected_metric="cash_conversion",
                explanation="Better collections unlock cash without new financing.",
            )
        )
    if metrics.revenue_growth < benchmark["revenue_growth"] and metrics.operating_margin > 0:
        impact = ImpactEstimate(metrics.revenue * 0.03, metrics.revenue * 0.36, metrics.revenue * 0.015, metrics.revenue * 0.03, metrics.revenue * 0.05)
        decisions.append(
            Decision(
                issue_detected="Revenue growth is below benchmark.",
                recommended_action="Test 3-5% pricing increase or higher-margin bundles.",
                financial_impact_estimate=impact,
                priority="Medium",
                difficulty="Medium",
                timeline="30 days",
                confidence_score=0.65,
                affected_metric="revenue_growth",
                explanation="Small price tests can increase revenue if demand stays stable.",
            )
        )
    return sorted(decisions, key=lambda item: {"High": 0, "Medium": 1, "Low": 2}[item.priority])
