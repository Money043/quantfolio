from pathlib import Path

from qpo.backtest import compare_solvers
from qpo.company_finance import (
    cash_flow_forecast,
    efficiency_recommendations,
    expense_breakdown,
    load_bank_statement,
    load_company_financials,
    load_expenses,
    plain_english_insights,
    profitability_diagnostics,
    profit_efficiency_score,
)
from qpo.config import OptimizationConfig
from qpo.constraints import apply_real_world_constraints, load_asset_metadata
from qpo.data import compute_market_inputs, load_price_csv
from qpo.portfolio_models import BlackLittermanSolver, RiskParitySolver
from qpo.solvers import ClassicalMeanVarianceSolver, QuantumQAOASolver


def test_market_inputs_and_solver_contracts():
    prices = load_price_csv(Path("sample_data/nse_prices_sample.csv"))
    market = compute_market_inputs(prices)
    config = OptimizationConfig(cardinality=3, quantum_samples=128)
    results, summary = compare_solvers(
        market,
        config,
        [ClassicalMeanVarianceSolver(), QuantumQAOASolver()],
    )

    assert len(results) == 2
    assert set(summary.index) == {"classical_cvxpy_mean_variance", "quantum_qaoa_qubo"}
    for result in results:
        assert abs(result.weights.sum() - 1.0) < 1e-8
        assert (result.weights >= 0).all()
        assert result.weights.gt(1e-8).sum() <= config.cardinality
        assert "sharpe" in result.metrics
        assert "sortino" in result.metrics


def test_advanced_models_constraints_and_company_finance():
    prices = load_price_csv(Path("sample_data/nse_prices_sample.csv"))
    market = compute_market_inputs(prices)
    config = OptimizationConfig(cardinality=4, max_weight=0.35, sector_max_weight=0.6, min_liquidity=0)
    metadata = load_asset_metadata(Path("sample_data/asset_metadata_sample.csv"), list(market.expected_returns.index))

    for solver in [RiskParitySolver(), BlackLittermanSolver()]:
        result = solver.solve(market, config)
        constrained = apply_real_world_constraints(result.weights, config, metadata)
        assert abs(constrained.sum() - 1.0) < 1e-8
        assert (constrained >= 0).all()

    financials = load_company_financials(Path("sample_data/company_financials_sample.csv"))
    expenses = load_expenses(Path("sample_data/expenses_sample.csv"))
    bank = load_bank_statement(Path("sample_data/bank_statement_sample.csv"))
    diagnostics = profitability_diagnostics(financials)
    forecast = cash_flow_forecast(financials)
    assert {"gross_margin", "operating_margin", "cash_conversion"}.issubset(diagnostics.columns)
    assert len(forecast) == 4
    assert efficiency_recommendations(financials, expenses)
    assert plain_english_insights(financials, expenses)
    assert not expense_breakdown(expenses).empty
    assert not bank.empty
    assert 0 <= profit_efficiency_score(financials) <= 100
