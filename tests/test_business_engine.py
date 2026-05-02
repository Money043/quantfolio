from io import StringIO

from qpo.business.benchmarks import compare_to_benchmark, get_benchmark
from qpo.business.decision_engine import build_decisions
from qpo.business.forecasting import build_forecast, detect_forecast_risks
from qpo.business.metrics import calculate_metrics
from qpo.business.parser import parse_expenses, parse_financials
from qpo.business.profit_leaks import detect_profit_leaks
from qpo.business.recommendations import estimate_expense_savings
from qpo.business.scenarios import ScenarioInputs, simulate_scenario
from qpo.business.scores import build_business_scores


def _messy_financials():
    return StringIO(
        """Month,Sales,Direct Cost,Admin Cost,Cash Inflow,Cash Outflow,Bank Balance
2026-01-31,1000000,540000,260000,800000,720000,300000
2026-02-28,1100000,610000,280000,760000,790000,270000
2026-03-31,1050000,660000,330000,650000,820000,100000
"""
    )


def _expenses():
    return StringIO(
        """date,category,vendor,amount
2026-01-05,Marketing,AdCo,100000
2026-02-05,Marketing,AdCo,140000
2026-03-05,Marketing,AdCo,180000
2026-03-08,Software,SaaS,90000
"""
    )


def test_messy_column_mapping_and_validation():
    parsed = parse_financials(_messy_financials())
    assert not parsed.data.empty
    assert parsed.mapping["revenue"] == "Sales"
    assert parsed.mapping["cogs"] == "Direct Cost"
    assert parsed.mapping["opex"] == "Admin Cost"


def test_business_scores_decisions_impact_scenario_forecast_leaks_benchmarks():
    financials = parse_financials(_messy_financials()).data
    expenses = parse_expenses(_expenses()).data
    benchmark = get_benchmark("services")
    metrics = calculate_metrics(financials, expenses)

    scores = build_business_scores(metrics, benchmark)
    assert 0 <= scores["Overall Business Health Score"].score <= 100
    assert scores["Overall Business Health Score"].grade in {"Excellent", "Good", "Average", "Weak", "Critical"}

    decisions = build_decisions(metrics, benchmark)
    assert decisions
    assert decisions[0].financial_impact_estimate.annual_impact >= 0
    assert decisions[0].priority in {"High", "Medium", "Low"}

    impact = estimate_expense_savings(metrics, benchmark)
    assert impact.best_case >= impact.realistic_case >= impact.conservative_case

    scenario = simulate_scenario(metrics, ScenarioInputs(reduce_expenses_pct=10, increase_revenue_pct=5))
    assert scenario["projected_profit"] > scenario["before_profit"]

    forecast = build_forecast(financials, periods=3)
    assert {"revenue", "expenses", "profit", "cash_flow"}.issubset(forecast.columns)
    assert len(forecast) == 3
    assert detect_forecast_risks(forecast)

    leaks = detect_profit_leaks(financials, expenses, metrics)
    assert leaks
    assert leaks[0].leak_category

    gaps = compare_to_benchmark(metrics, benchmark)
    assert "operating_margin" in gaps
