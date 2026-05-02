from __future__ import annotations

import pandas as pd


def load_company_financials(path_or_buffer) -> pd.DataFrame:
    frame = _read_table(path_or_buffer)
    period_col = next((c for c in frame.columns if str(c).lower() in {"period", "date", "quarter", "month"}), frame.columns[0])
    frame[period_col] = pd.to_datetime(frame[period_col], errors="coerce")
    frame = frame.dropna(subset=[period_col]).set_index(period_col).sort_index()
    return frame.apply(pd.to_numeric, errors="coerce").fillna(0.0)


def load_bank_statement(path_or_buffer) -> pd.DataFrame:
    frame = _read_table(path_or_buffer)
    cols = {str(c).strip().lower(): c for c in frame.columns}
    date_col = cols.get("date") or cols.get("transaction_date") or frame.columns[0]
    desc_col = cols.get("description") or cols.get("narration") or cols.get("memo")
    amount_col = cols.get("amount") or cols.get("debit") or cols.get("withdrawal")
    credit_col = cols.get("credit") or cols.get("deposit")
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    if amount_col:
        amount = pd.to_numeric(frame[amount_col], errors="coerce").fillna(0.0)
    else:
        amount = pd.Series(0.0, index=frame.index)
    if credit_col:
        amount += pd.to_numeric(frame[credit_col], errors="coerce").fillna(0.0)
    out = pd.DataFrame(
        {
            "date": frame[date_col],
            "description": frame[desc_col].astype(str) if desc_col else "",
            "amount": amount,
        }
    )
    return out.dropna(subset=["date"])


def load_expenses(path_or_buffer) -> pd.DataFrame:
    frame = _read_table(path_or_buffer)
    cols = {str(c).strip().lower(): c for c in frame.columns}
    date_col = cols.get("date") or cols.get("period") or frame.columns[0]
    category_col = cols.get("category") or cols.get("expense_category") or cols.get("vendor") or cols.get("description")
    amount_col = cols.get("amount") or cols.get("cost") or cols.get("expense") or frame.columns[-1]
    vendor_col = cols.get("vendor") or cols.get("supplier") or category_col
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    return pd.DataFrame(
        {
            "date": frame[date_col],
            "category": frame[category_col].astype(str),
            "vendor": frame[vendor_col].astype(str),
            "amount": pd.to_numeric(frame[amount_col], errors="coerce").fillna(0.0).abs(),
        }
    ).dropna(subset=["date"])


def profitability_diagnostics(financials: pd.DataFrame) -> pd.DataFrame:
    revenue = _col(financials, "revenue")
    cogs = _col(financials, "cogs")
    opex = _col(financials, "opex")
    cash = _col(financials, "operating_cash_flow")
    gross_margin = (revenue - cogs) / revenue.replace(0, pd.NA)
    operating_margin = (revenue - cogs - opex) / revenue.replace(0, pd.NA)
    cash_conversion = cash / revenue.replace(0, pd.NA)
    result = pd.DataFrame(
        {
            "revenue": revenue,
            "gross_margin": gross_margin.astype(float),
            "operating_margin": operating_margin.astype(float),
            "cash_conversion": cash_conversion.astype(float),
            "cost_ratio": ((cogs + opex) / revenue.replace(0, pd.NA)).astype(float),
        }
    )
    return result.fillna(0.0)


def industry_benchmark_gaps(financials: pd.DataFrame, benchmark: dict[str, float] | None = None) -> dict[str, float]:
    benchmark = benchmark or {
        "gross_margin": 0.45,
        "operating_margin": 0.18,
        "cash_conversion": 0.12,
        "cost_ratio": 0.78,
    }
    latest = profitability_diagnostics(financials).iloc[-1]
    return {metric: float(latest.get(metric, 0.0) - target) for metric, target in benchmark.items()}


def expense_breakdown(expenses: pd.DataFrame) -> pd.DataFrame:
    if expenses.empty:
        return pd.DataFrame(columns=["category", "amount", "share"])
    grouped = expenses.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    grouped["share"] = grouped["amount"] / grouped["amount"].sum()
    return grouped


def plain_english_insights(
    financials: pd.DataFrame,
    expenses: pd.DataFrame | None = None,
    benchmark: dict[str, float] | None = None,
) -> list[str]:
    diag = profitability_diagnostics(financials)
    latest = diag.iloc[-1]
    insights = []
    for metric, plain in {
        "gross_margin": "profit made after direct costs",
        "operating_margin": "profit left after running expenses",
        "cash_conversion": "cash collected from sales",
    }.items():
        history = diag[metric].median()
        if latest[metric] < history:
            drop = _pct_gap(history, latest[metric])
            insights.append(f"Your {plain} is down {drop:.0f}% versus recent history.")
    if latest["cost_ratio"] > diag["cost_ratio"].median():
        rise = _pct_gap(latest["cost_ratio"], diag["cost_ratio"].median())
        insights.append(f"You are spending {rise:.0f}% more of revenue on costs than usual.")

    for metric, gap in industry_benchmark_gaps(financials, benchmark).items():
        if metric == "cost_ratio" and gap > 0:
            insights.append(f"Your cost level is {gap * 100:.1f} points above industry average.")
        elif metric != "cost_ratio" and gap < 0:
            insights.append(f"Your {metric.replace('_', ' ')} is {-gap * 100:.1f} points below industry average.")

    if expenses is not None and not expenses.empty:
        breakdown = expense_breakdown(expenses)
        top = breakdown.iloc[0]
        insights.append(f"You are overspending most in {top['category']}: {top['share'] * 100:.0f}% of tracked expenses.")

    forecast = cash_flow_forecast(financials, periods=2)
    if (forecast["forecast_operating_cash_flow"] < 0).any() or latest["cash_conversion"] < 0.08:
        insights.append("Cash flow risk likely within 2 months if collection speed does not improve.")
    return insights or ["Business health stable. Biggest opportunity: test pricing, vendor terms, and budget reallocation."]


def efficiency_recommendations(
    financials: pd.DataFrame,
    expenses: pd.DataFrame | None = None,
    benchmark: dict[str, float] | None = None,
) -> list[str]:
    diag = profitability_diagnostics(financials)
    latest = diag.iloc[-1]
    recs = []
    if latest["gross_margin"] < diag["gross_margin"].median():
        recs.append("Reduce vendor or production costs. Start with suppliers tied to lowest-margin products.")
    if latest["operating_margin"] < diag["operating_margin"].median():
        recs.append("Cut or pause low-ROI operating spend: ads, tools, contractors, rent, cloud.")
    if latest["cash_conversion"] < 0.08:
        recs.append("Improve cash collection: shorter invoice terms, upfront deposits, follow-up workflow.")
    if latest["cost_ratio"] > 0.85:
        recs.append("Move budget from admin/general spend into sales channels with measurable payback.")
    if expenses is not None and not expenses.empty:
        top = expense_breakdown(expenses).iloc[0]
        recs.append(f"Renegotiate {top['category']} vendors first; this bucket has biggest savings impact.")
    gaps = industry_benchmark_gaps(financials, benchmark)
    if gaps.get("operating_margin", 0) < 0:
        recs.append("Raise prices or bundle higher-margin offers until operating margin closes benchmark gap.")
    return recs or ["Maintain current cost discipline. Next action: run growth scenario before hiring or capex."]


def cash_flow_forecast(financials: pd.DataFrame, periods: int = 4) -> pd.DataFrame:
    cash = _col(financials, "operating_cash_flow")
    growth = cash.pct_change().replace([float("inf"), -float("inf")], 0).fillna(0).tail(4).mean()
    last = cash.iloc[-1]
    index = pd.date_range(financials.index[-1], periods=periods + 1, freq="QE")[1:]
    values = [last * ((1 + growth) ** step) for step in range(1, periods + 1)]
    return pd.DataFrame({"forecast_operating_cash_flow": values}, index=index)


def profit_efficiency_score(financials: pd.DataFrame, benchmark: dict[str, float] | None = None) -> int:
    latest = profitability_diagnostics(financials).iloc[-1]
    benchmark = benchmark or {"gross_margin": 0.45, "operating_margin": 0.18, "cash_conversion": 0.12, "cost_ratio": 0.78}
    score = 50
    score += (latest["gross_margin"] - benchmark["gross_margin"]) * 50
    score += (latest["operating_margin"] - benchmark["operating_margin"]) * 80
    score += (latest["cash_conversion"] - benchmark["cash_conversion"]) * 60
    score -= max(0.0, latest["cost_ratio"] - benchmark["cost_ratio"]) * 50
    return int(max(0, min(100, round(score))))


def _read_table(path_or_buffer) -> pd.DataFrame:
    name = str(getattr(path_or_buffer, "name", path_or_buffer)).lower()
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(path_or_buffer)
    return pd.read_csv(path_or_buffer)


def _col(frame: pd.DataFrame, name: str) -> pd.Series:
    matches = [c for c in frame.columns if str(c).lower() == name]
    if matches:
        return frame[matches[0]]
    return pd.Series(0.0, index=frame.index)


def _pct_gap(value: float, baseline: float) -> float:
    if baseline == 0:
        return 0.0
    return abs((value - baseline) / baseline * 100)
