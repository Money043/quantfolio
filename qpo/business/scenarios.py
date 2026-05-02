from __future__ import annotations

from dataclasses import dataclass

from qpo.business.metrics import BusinessMetrics


@dataclass(frozen=True)
class ScenarioInputs:
    """Scenario changes expressed as percentages or days."""

    reduce_expenses_pct: float = 0.0
    increase_revenue_pct: float = 0.0
    improve_collections_days: float = 0.0
    increase_price_pct: float = 0.0
    reduce_vendor_costs_pct: float = 0.0
    increase_marketing_spend_pct: float = 0.0


def simulate_scenario(metrics: BusinessMetrics, scenario: ScenarioInputs) -> dict[str, float]:
    """Simulate before/after revenue, costs, profit, cash, and margin."""
    revenue = metrics.revenue * (1 + scenario.increase_revenue_pct / 100) * (1 + scenario.increase_price_pct / 100)
    cogs = metrics.cogs * (1 - scenario.reduce_vendor_costs_pct / 100)
    opex = metrics.opex * (1 - scenario.reduce_expenses_pct / 100)
    marketing_added = metrics.opex * scenario.increase_marketing_spend_pct / 100
    opex += marketing_added
    profit = revenue - cogs - opex
    cash_boost = revenue * min(0.2, scenario.improve_collections_days / 90)
    cash_balance = metrics.bank_balance + metrics.operating_cash_flow + cash_boost + (profit - metrics.net_profit)
    return {
        "before_revenue": metrics.revenue,
        "projected_revenue": float(revenue),
        "before_costs": metrics.cogs + metrics.opex,
        "projected_costs": float(cogs + opex),
        "before_profit": metrics.net_profit,
        "projected_profit": float(profit),
        "before_cash_balance": metrics.bank_balance,
        "projected_cash_balance": float(cash_balance),
        "before_margin": metrics.net_margin,
        "projected_margin": float(profit / revenue) if revenue else 0.0,
    }
