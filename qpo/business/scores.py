from __future__ import annotations

from dataclasses import dataclass

from qpo.business.metrics import BusinessMetrics


@dataclass(frozen=True)
class BusinessScore:
    """Score with grade and action guidance."""

    score: int
    grade: str
    explanation: str
    improvement_actions: list[str]


def build_business_scores(metrics: BusinessMetrics, benchmark: dict[str, float]) -> dict[str, BusinessScore]:
    """Build DVM-style business financial health scores."""
    scores = {
        "Profit Efficiency Score": _score(
            100 - _gap_penalty(benchmark["operating_margin"] - metrics.operating_margin, 220),
            "Measures how much revenue becomes operating profit.",
            ["Reduce admin expenses.", "Improve pricing.", "Cut low-margin work."],
        ),
        "Cost Discipline Score": _score(
            100 - _gap_penalty(metrics.expense_ratio - benchmark["expense_ratio"], 180),
            "Measures how controlled direct and operating costs are.",
            ["Renegotiate vendors.", "Review recurring expenses.", "Set budget owners."],
        ),
        "Cash Health Score": _score(
            100 - _gap_penalty(benchmark.get("cash_conversion", 0.12) - metrics.cash_conversion, 220),
            "Measures how well profit turns into cash.",
            ["Shorten payment terms.", "Collect overdue invoices.", "Use deposits."],
        ),
        "Revenue Stability Score": _score(
            70 + min(30, max(-40, metrics.revenue_growth * 250)),
            "Measures recent sales direction and stability.",
            ["Diversify channels.", "Track repeat revenue.", "Reduce customer concentration."],
        ),
        "Margin Quality Score": _score(
            100 - _gap_penalty(benchmark["gross_margin"] - metrics.gross_margin, 180),
            "Measures whether product/service economics are healthy.",
            ["Reduce COGS.", "Improve product mix.", "Stop discount leakage."],
        ),
        "Growth Readiness Score": _score(
            50
            + min(25, metrics.operating_margin * 120)
            + min(25, metrics.cash_conversion * 120)
            - max(0, metrics.fixed_cost_burden - 0.45) * 80,
            "Measures ability to grow without creating cash stress.",
            ["Grow only profitable channels.", "Keep fixed costs flexible.", "Model hiring payback."],
        ),
    }
    overall = round(sum(item.score for item in scores.values()) / len(scores))
    scores["Overall Business Health Score"] = _score(
        overall,
        "Combined view of profit, cost, cash, stability, and readiness.",
        ["Focus on highest-priority recommendations first.", "Review score monthly."],
    )
    return scores


def _score(value: float, explanation: str, actions: list[str]) -> BusinessScore:
    score = int(max(0, min(100, round(value))))
    return BusinessScore(score=score, grade=_grade(score), explanation=explanation, improvement_actions=actions)


def _grade(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 50:
        return "Average"
    if score >= 30:
        return "Weak"
    return "Critical"


def _gap_penalty(gap: float, multiplier: float) -> float:
    return max(0.0, gap) * multiplier
