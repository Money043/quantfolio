from __future__ import annotations

import numpy as np
import pandas as pd


def build_forecast(financials: pd.DataFrame, periods: int = 6, method: str = "linear_trend") -> pd.DataFrame:
    """Forecast revenue, expenses, profit, and cash flow with simple robust methods."""
    frame = financials.copy().fillna(0.0)
    freq = "ME"
    if len(frame.index) > 1:
        diffs = frame.index.to_series().diff().dropna()
        if not diffs.empty and diffs.median().days > 45:
            freq = "QE"
    index = pd.date_range(frame.index[-1], periods=periods + 1, freq=freq)[1:]
    out = pd.DataFrame(index=index)
    out["revenue"] = _forecast_series(frame["revenue"], periods, method)
    out["expenses"] = _forecast_series(frame["cogs"] + frame["opex"], periods, method)
    profit_series = frame.get("net_profit", frame["revenue"] - frame["cogs"] - frame["opex"])
    if profit_series.abs().sum() < 1e-9:
        profit_series = frame["revenue"] - frame["cogs"] - frame["opex"]
    out["profit"] = _forecast_series(profit_series, periods, method)
    out["cash_flow"] = _forecast_series(frame.get("operating_cash_flow", pd.Series(0.0, index=frame.index)), periods, method)
    return out


def detect_forecast_risks(forecast: pd.DataFrame) -> list[str]:
    """Detect cash, profit, and cost risks in forecast."""
    risks = []
    if (forecast["cash_flow"] < 0).any():
        risks.append("Cash flow risk: forecast shows negative cash flow.")
    if len(forecast) >= 2 and forecast["profit"].iloc[-1] < forecast["profit"].iloc[0]:
        risks.append("Profit decline risk: forecast profit is trending down.")
    if (forecast["expenses"].pct_change().fillna(0) > forecast["revenue"].pct_change().fillna(0) + 0.05).any():
        risks.append("Cost overrun risk: expenses may grow faster than revenue.")
    return risks or ["No major forecast risk detected."]


def _forecast_series(series: pd.Series, periods: int, method: str) -> np.ndarray:
    values = pd.to_numeric(series, errors="coerce").fillna(0.0).to_numpy(dtype=float)
    if len(values) == 0:
        return np.zeros(periods)
    if method == "rolling_average" or len(values) < 3:
        return np.full(periods, values[-min(3, len(values)) :].mean())
    x = np.arange(len(values))
    slope, intercept = np.polyfit(x, values, 1)
    future_x = np.arange(len(values), len(values) + periods)
    forecast = intercept + slope * future_x
    return np.maximum(forecast, 0.0)
