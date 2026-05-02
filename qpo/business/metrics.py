from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BusinessMetrics:
    """Current business metrics used by scores, decisions, forecasts, and reports."""

    revenue: float
    cogs: float
    opex: float
    net_profit: float
    operating_cash_flow: float
    bank_balance: float
    gross_margin: float
    operating_margin: float
    net_margin: float
    expense_ratio: float
    cash_conversion: float
    revenue_growth: float
    cogs_growth: float
    opex_growth: float
    fixed_cost_burden: float


def calculate_metrics(financials: pd.DataFrame, expenses: pd.DataFrame | None = None) -> BusinessMetrics:
    """Calculate latest-period business metrics with safe defaults."""
    if financials.empty:
        raise ValueError("No financial data available.")
    frame = financials.copy().fillna(0.0)
    latest = frame.iloc[-1]
    revenue = float(latest.get("revenue", 0.0))
    cogs = float(latest.get("cogs", 0.0))
    opex = float(latest.get("opex", 0.0))
    net_profit = float(latest.get("net_profit", 0.0))
    if abs(net_profit) < 1e-9:
        net_profit = revenue - cogs - opex
    ocf = float(latest.get("operating_cash_flow", 0.0))
    balance = float(latest.get("bank_balance", 0.0))
    revenue_growth = _growth(frame.get("revenue", pd.Series(dtype=float)))
    cogs_growth = _growth(frame.get("cogs", pd.Series(dtype=float)))
    opex_growth = _growth(frame.get("opex", pd.Series(dtype=float)))
    fixed_cost = _fixed_cost_estimate(expenses) if expenses is not None else opex
    return BusinessMetrics(
        revenue=revenue,
        cogs=cogs,
        opex=opex,
        net_profit=net_profit,
        operating_cash_flow=ocf,
        bank_balance=balance,
        gross_margin=_safe_ratio(revenue - cogs, revenue),
        operating_margin=_safe_ratio(revenue - cogs - opex, revenue),
        net_margin=_safe_ratio(net_profit, revenue),
        expense_ratio=_safe_ratio(cogs + opex, revenue),
        cash_conversion=_safe_ratio(ocf, revenue),
        revenue_growth=revenue_growth,
        cogs_growth=cogs_growth,
        opex_growth=opex_growth,
        fixed_cost_burden=_safe_ratio(fixed_cost, revenue),
    )


def monthly_average(frame: pd.DataFrame, column: str) -> float:
    """Return trailing monthly average for a financial column."""
    if column not in frame or frame.empty:
        return 0.0
    return float(frame[column].tail(3).mean())


def _growth(series: pd.Series) -> float:
    series = pd.to_numeric(series, errors="coerce").dropna()
    if len(series) < 2 or abs(series.iloc[-2]) < 1e-9:
        return 0.0
    return float((series.iloc[-1] - series.iloc[-2]) / abs(series.iloc[-2]))


def _safe_ratio(num: float, den: float) -> float:
    return float(num / den) if abs(den) > 1e-9 else 0.0


def _fixed_cost_estimate(expenses: pd.DataFrame) -> float:
    if expenses is None or expenses.empty:
        return 0.0
    recurring = expenses.groupby("category")["amount"].agg(["count", "mean"])
    return float(recurring[recurring["count"] >= 2]["mean"].sum())
