from __future__ import annotations

from dataclasses import dataclass, asdict

import pandas as pd

from qpo.business.metrics import BusinessMetrics


@dataclass(frozen=True)
class ProfitLeak:
    """Detected money leak with estimated loss and fix."""

    leak_category: str
    severity: str
    estimated_loss: float
    suggested_fix: str

    def to_dict(self) -> dict:
        return asdict(self)


def detect_profit_leaks(financials: pd.DataFrame, expenses: pd.DataFrame, metrics: BusinessMetrics) -> list[ProfitLeak]:
    """Detect common profit leaks from financial statements and expenses."""
    leaks: list[ProfitLeak] = []
    if metrics.cogs_growth > metrics.revenue_growth + 0.05:
        leaks.append(ProfitLeak("COGS rising faster than revenue", "High", metrics.revenue * 0.03, "Renegotiate suppliers and review product mix."))
    if metrics.opex_growth > metrics.revenue_growth + 0.05:
        leaks.append(ProfitLeak("Admin expenses too high", "Medium", metrics.revenue * 0.02, "Freeze nonessential tools, contractors, and admin spend."))
    if not expenses.empty:
        grouped = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
        if not grouped.empty and grouped.iloc[0] / grouped.sum() > 0.35:
            leaks.append(ProfitLeak("Vendor/category concentration risk", "Medium", float(grouped.iloc[0] * 0.08), f"Renegotiate {grouped.index[0]} and add alternatives."))
        recurring = expenses.groupby(["vendor", "category"])["amount"].agg(["count", "sum"]).reset_index()
        recurring = recurring[recurring["count"] >= 3]
        if not recurring.empty:
            row = recurring.sort_values("sum", ascending=False).iloc[0]
            leaks.append(ProfitLeak("Recurring unnecessary expenses", "Low", float(row["sum"] * 0.15), f"Audit recurring spend with {row['vendor']}."))
        marketing = expenses[expenses["category"].str.contains("marketing|ads|ad", case=False, na=False)]["amount"].sum()
        if marketing > 0 and metrics.revenue_growth <= 0:
            leaks.append(ProfitLeak("Marketing not producing revenue growth", "High", float(marketing * 0.25), "Shift budget to measurable campaigns only."))
    if (financials.get("operating_cash_flow", pd.Series(dtype=float)) < 0).any():
        leaks.append(ProfitLeak("Negative cash flow months", "High", abs(float(financials["operating_cash_flow"].min())), "Cut cash outflows and accelerate collections."))
    if metrics.fixed_cost_burden > 0.45:
        leaks.append(ProfitLeak("High fixed cost burden", "Medium", metrics.revenue * 0.03, "Convert fixed costs to variable where possible."))
    return leaks or [ProfitLeak("No major leak detected", "Low", 0.0, "Keep monthly reviews active.")]
