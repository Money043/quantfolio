from __future__ import annotations

import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from qpo.backtest import compare_solvers, run_static_backtest
from qpo.business.benchmarks import compare_to_benchmark, get_benchmark, load_benchmarks
from qpo.business.decision_engine import build_decisions
from qpo.business.forecasting import build_forecast, detect_forecast_risks
from qpo.business.metrics import calculate_metrics
from qpo.business.parser import FINANCIAL_ALIASES, infer_column_mapping, parse_bank_statement, parse_expenses, parse_financials
from qpo.business.profit_leaks import detect_profit_leaks
from qpo.business.recommendations import price_increase_scenarios
from qpo.business.report import build_executive_report
from qpo.business.scenarios import ScenarioInputs, simulate_scenario
from qpo.business.scores import build_business_scores
from qpo.config import OptimizationConfig
from qpo.constraints import apply_real_world_constraints, load_asset_metadata
from qpo.data import compute_market_inputs, load_price_csv
from qpo.portfolio_models import BlackLittermanSolver, RiskParitySolver, factor_exposures
from qpo.reports import build_comparison_report
from qpo.solvers import ClassicalMeanVarianceSolver, QuantumQAOASolver


st.set_page_config(page_title="QuantFolio Decision Intelligence", layout="wide")
benchmarks = load_benchmarks()

st.markdown(
    """
    <style>
    .hero {
      padding: 28px 30px;
      border: 1px solid #dde5ef;
      border-radius: 14px;
      background: linear-gradient(135deg, #10283c 0%, #176b5b 100%);
      margin-bottom: 18px;
      box-shadow: 0 10px 28px rgba(26, 47, 68, 0.08);
    }
    .hero h1 { margin: 0 0 8px 0; font-size: 2.1rem; }
    .hero h1 { color: #ffffff; }
    .hero p { margin: 0; color: #ffffff; font-size: 1.05rem; font-weight: 700; }
    .pill {
      display: inline-block;
      padding: 6px 10px;
      margin: 10px 8px 0 0;
      border-radius: 999px;
      background: #ffffff;
      border: 1px solid #d9e4ee;
      color: #263746;
      font-size: 0.86rem;
    }
    .empty {
      border: 1px dashed #c5d2df;
      border-radius: 12px;
      padding: 18px;
      color: #526577;
      background: #fbfdff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "use_sample_data" not in st.session_state:
    st.session_state.use_sample_data = True
if "demo_mode" not in st.session_state:
    st.session_state.demo_mode = False

st.markdown(
    """
    <div class="hero">
      <h1>Financial Decision Intelligence Engine</h1>
      <p>Upload financials, expenses, and bank data. Get an investor-ready profit improvement plan with estimated Rs impact.</p>
      <span class="pill">Profit leaks</span>
      <span class="pill">Business health scores</span>
      <span class="pill">30-day action plan</span>
      <span class="pill">Executive report</span>
    </div>
    """,
    unsafe_allow_html=True,
)

c_demo, c_sample, c_hint = st.columns([1, 1, 3])
if c_demo.button("One-click demo mode", type="primary"):
    st.session_state.demo_mode = True
    st.session_state.use_sample_data = True
if c_sample.button("Use sample data"):
    st.session_state.use_sample_data = True
    st.session_state.demo_mode = False
c_hint.caption("Demo mode loads a realistic sample business with rising costs, slowing collections, and clear action items.")

with st.sidebar:
    st.header("Guided Upload")
    st.markdown("**Step 1** Choose industry")
    industry = st.selectbox("Industry", sorted(benchmarks.keys()), index=sorted(benchmarks.keys()).index("general_sme"))
    st.markdown("**Step 2** Upload business files or use sample data")
    st.toggle("Use sample data", key="use_sample_data")
    financials_upload = st.file_uploader("Company financials CSV/Excel", type=["csv", "xlsx", "xls"])
    bank_upload = st.file_uploader("Bank statement CSV/Excel", type=["csv", "xlsx", "xls"])
    expense_upload = st.file_uploader("Expense CSV/Excel", type=["csv", "xlsx", "xls"])
    if st.session_state.demo_mode:
        st.success("Demo mode active. Sample business data loaded.")
    elif st.session_state.use_sample_data:
        st.info("Sample data active. Upload files to replace it.")
    else:
        st.info("Upload at least company financials to start.")

    st.header("Advanced Quant Lab")
    uploaded = st.file_uploader("Stock price CSV", type=["csv"])
    metadata_upload = st.file_uploader("Asset metadata CSV", type=["csv"])
    risk_aversion = st.slider("Risk level preference", 0.05, 3.0, 0.7, 0.05)
    cardinality = st.number_input("Number of holdings", min_value=1, max_value=100, value=5)
    max_weight = st.slider("Max holding size", 0.05, 1.0, 0.35, 0.05)
    sector_max = st.slider("Sector max size", 0.10, 1.0, 0.60, 0.05)
    min_liquidity = st.number_input("Min trading liquidity", min_value=0.0, value=0.0, step=1000000.0)
    turnover_limit = st.slider("Max portfolio change", 0.05, 1.0, 0.50, 0.05)
    min_lot_size = st.slider("Minimum holding step", 0.0, 0.10, 0.0, 0.01)
    transaction_cost_bps = st.number_input("Trading cost bps", min_value=0.0, value=10.0)
    qaoa_reps = st.number_input("Experimental quantum depth", min_value=1, max_value=8, value=2)
    samples = st.number_input("Experimental search samples", min_value=64, value=512, step=64)


def _financial_source():
    if st.session_state.use_sample_data or st.session_state.demo_mode:
        return "sample_data/company_financials_sample.csv"
    return financials_upload


def _expense_source():
    if st.session_state.use_sample_data or st.session_state.demo_mode:
        return "sample_data/expenses_sample.csv"
    return expense_upload


def _bank_source():
    if st.session_state.use_sample_data or st.session_state.demo_mode:
        return "sample_data/bank_statement_sample.csv"
    return bank_upload


if _financial_source() is None:
    st.markdown(
        """
        <div class="empty">
          <b>No business files loaded yet.</b><br>
          Upload company financials in the sidebar, or click <b>Use sample data</b> / <b>One-click demo mode</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

try:
    financial_parse = parse_financials(_financial_source())
except Exception as exc:
    st.error(f"Could not read company financials. Please upload CSV/XLSX with date and revenue columns. Details: {exc}")
    st.stop()
if any("Missing required fields" in warning for warning in financial_parse.warnings):
    st.warning("Some financial columns were not detected. Map them below.")
    try:
        raw_source = _financial_source()
        if hasattr(raw_source, "seek"):
            raw_source.seek(0)
        raw = pd.read_excel(raw_source) if str(getattr(raw_source, "name", raw_source)).lower().endswith((".xlsx", ".xls")) else pd.read_csv(raw_source)
    except Exception as exc:
        st.error(f"Could not open file for column mapping. Details: {exc}")
        st.stop()
    detected = infer_column_mapping(raw, FINANCIAL_ALIASES)
    mapping = {}
    for field, aliases in FINANCIAL_ALIASES.items():
        default = detected.get(field)
        options = ["Not available", *list(raw.columns)]
        index = options.index(default) if default in options else 0
        choice = st.selectbox(f"Map {field.replace('_', ' ')}", options, index=index)
        if choice != "Not available":
            mapping[field] = choice
    try:
        financial_parse = parse_financials(_financial_source(), mapping)
    except Exception as exc:
        st.error(f"Column mapping failed. Details: {exc}")
        st.stop()

try:
    expenses_parse = parse_expenses(_expense_source()) if _expense_source() is not None else None
except Exception as exc:
    st.warning(f"Expense file skipped. Could not read it: {exc}")
    expenses_parse = None

try:
    bank_parse = parse_bank_statement(_bank_source()) if _bank_source() is not None else None
except Exception as exc:
    st.warning(f"Bank statement skipped. Could not read it: {exc}")
    bank_parse = None

all_warnings = financial_parse.warnings
if expenses_parse is not None:
    all_warnings += expenses_parse.warnings
if bank_parse is not None:
    all_warnings += bank_parse.warnings
for warning in all_warnings:
    st.warning(warning)

if financial_parse.data.empty:
    st.error("Financial file needs at least date and revenue columns.")
    st.stop()

financials = financial_parse.data
expenses = expenses_parse.data if expenses_parse is not None else pd.DataFrame(columns=["date", "category", "vendor", "amount"])
bank = bank_parse.data if bank_parse is not None else pd.DataFrame(columns=["date", "description", "amount", "balance"])
benchmark = get_benchmark(industry)
metrics = calculate_metrics(financials, expenses)
scores = build_business_scores(metrics, benchmark)
decisions = build_decisions(metrics, benchmark)
leaks = detect_profit_leaks(financials, expenses, metrics)
forecast = build_forecast(financials, periods=6)
forecast_risks = detect_forecast_risks(forecast)
benchmark_gaps = compare_to_benchmark(metrics, benchmark)
report_html = build_executive_report(scores, decisions, leaks, benchmark_gaps, forecast_risks)

tabs = st.tabs(
    [
        "Overview",
        "Financial Health Scores",
        "Profit Leaks",
        "Recommendations",
        "Scenario Simulator",
        "Forecasting",
        "Benchmarking",
        "Reports",
        "Advanced Quant/Portfolio Lab",
    ]
)

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall Business Health", f"{scores['Overall Business Health Score'].score}/100", scores["Overall Business Health Score"].grade)
    c2.metric("Profit Efficiency", f"{scores['Profit Efficiency Score'].score}/100", scores["Profit Efficiency Score"].grade)
    c3.metric("Monthly Profit", f"Rs {metrics.net_profit:,.0f}")
    c4.metric("Cash Health", f"{scores['Cash Health Score'].score}/100", scores["Cash Health Score"].grade)
    st.subheader("Top Problems")
    if leaks:
        for leak in leaks[:3]:
            st.warning(f"{leak.leak_category}: estimated loss Rs {leak.estimated_loss:,.0f}. Fix: {leak.suggested_fix}")
    else:
        st.markdown('<div class="empty">No major profit leaks detected. Upload more expense detail for a sharper read.</div>', unsafe_allow_html=True)
    st.subheader("Top Actions")
    if decisions:
        for decision in decisions[:3]:
            st.success(
                f"{decision.recommended_action} Monthly impact Rs {decision.financial_impact_estimate.realistic_case:,.0f}. "
                f"Priority {decision.priority}. Timeline {decision.timeline}."
            )
    else:
        st.markdown('<div class="empty">No urgent action required from current data. Try demo mode or upload more months.</div>', unsafe_allow_html=True)

with tabs[1]:
    score_frame = pd.DataFrame(
        [
            {
                "score_name": name,
                "score": item.score,
                "grade": item.grade,
                "explanation": item.explanation,
                "improvement_actions": "; ".join(item.improvement_actions),
            }
            for name, item in scores.items()
        ]
    )
    st.dataframe(score_frame, width="stretch")
    st.plotly_chart(px.bar(score_frame, x="score_name", y="score", color="grade"), width="stretch")

with tabs[2]:
    leak_frame = pd.DataFrame([leak.to_dict() for leak in leaks])
    if leak_frame.empty:
        st.markdown('<div class="empty">Profit leak detection needs expense and financial history. Use sample data for demo output.</div>', unsafe_allow_html=True)
    else:
        st.dataframe(leak_frame.style.format({"estimated_loss": "Rs {:,.0f}"}), width="stretch")
        st.plotly_chart(px.bar(leak_frame, x="leak_category", y="estimated_loss", color="severity"), width="stretch")

with tabs[3]:
    decision_frame = pd.DataFrame([decision.to_dict() for decision in decisions])
    if not decision_frame.empty:
        impact = pd.json_normalize(decision_frame["financial_impact_estimate"])
        decision_frame = pd.concat([decision_frame.drop(columns=["financial_impact_estimate"]), impact], axis=1)
        st.dataframe(decision_frame, width="stretch")
    else:
        st.markdown('<div class="empty">Recommendations appear when benchmark gaps or risks are detected.</div>', unsafe_allow_html=True)
    price_frame = pd.DataFrame(
        [
            {"price_increase": label, **asdict(impact)}
            for label, impact in price_increase_scenarios(metrics).items()
        ]
    )
    st.subheader("Pricing Impact Scenarios")
    st.dataframe(price_frame.style.format({col: "Rs {:,.0f}" for col in price_frame.columns if col != "price_increase"}), width="stretch")

with tabs[4]:
    c1, c2, c3 = st.columns(3)
    reduce_expenses = c1.slider("Reduce expenses by %", 0.0, 50.0, 10.0, 1.0)
    increase_revenue = c2.slider("Increase revenue by %", 0.0, 50.0, 5.0, 1.0)
    improve_days = c3.slider("Improve collections by days", 0.0, 90.0, 15.0, 1.0)
    c4, c5, c6 = st.columns(3)
    price = c4.slider("Increase price by %", 0.0, 25.0, 3.0, 0.5)
    vendor = c5.slider("Reduce vendor costs by %", 0.0, 40.0, 5.0, 1.0)
    marketing = c6.slider("Increase marketing spend by %", 0.0, 50.0, 0.0, 1.0)
    scenario = simulate_scenario(
        metrics,
        ScenarioInputs(
            reduce_expenses_pct=reduce_expenses,
            increase_revenue_pct=increase_revenue,
            improve_collections_days=improve_days,
            increase_price_pct=price,
            reduce_vendor_costs_pct=vendor,
            increase_marketing_spend_pct=marketing,
        ),
    )
    before_after = pd.DataFrame(
        [
            {"metric": "Revenue", "before": scenario["before_revenue"], "after": scenario["projected_revenue"]},
            {"metric": "Costs", "before": scenario["before_costs"], "after": scenario["projected_costs"]},
            {"metric": "Profit", "before": scenario["before_profit"], "after": scenario["projected_profit"]},
            {"metric": "Cash Balance", "before": scenario["before_cash_balance"], "after": scenario["projected_cash_balance"]},
            {"metric": "Profit Margin", "before": scenario["before_margin"], "after": scenario["projected_margin"]},
        ]
    )
    st.dataframe(before_after, width="stretch")
    st.plotly_chart(px.bar(before_after, x="metric", y=["before", "after"], barmode="group"), width="stretch")

with tabs[5]:
    method = st.radio("Forecast method", ["linear_trend", "rolling_average"], horizontal=True)
    periods = st.radio("Forecast period", [1, 3, 6], horizontal=True, index=2)
    selected_forecast = build_forecast(financials, periods=periods, method=method)
    st.dataframe(selected_forecast.style.format("Rs {:,.0f}"), width="stretch")
    st.plotly_chart(px.line(selected_forecast, y=selected_forecast.columns), width="stretch")
    for risk in detect_forecast_risks(selected_forecast):
        st.warning(risk)

with tabs[6]:
    gap_frame = pd.DataFrame([{"metric": k.replace("_", " "), "gap_points": v * 100} for k, v in benchmark_gaps.items()])
    st.dataframe(gap_frame.style.format({"gap_points": "{:.1f}"}), width="stretch")
    st.plotly_chart(px.bar(gap_frame, x="metric", y="gap_points"), width="stretch")
    st.json(benchmark)

with tabs[7]:
    st.html(report_html)
    st.download_button("Download executive report HTML", report_html, "profit_improvement_plan.html", "text/html", type="primary")
    st.info("PDF export fallback: open exported HTML and print to PDF from browser.")

with tabs[8]:
    source = uploaded if uploaded else "sample_data/nse_prices_sample.csv"
    try:
        prices = load_price_csv(source)
        market = compute_market_inputs(prices)
    except Exception as exc:
        st.error(f"Could not read stock price file. Use a wide CSV with date plus asset price columns. Details: {exc}")
        st.stop()
    if int(cardinality) * float(max_weight) < 1.0:
        st.error("Increase number of holdings or max holding size: they must cover 100% budget.")
        st.stop()
    config = OptimizationConfig(
        risk_aversion=float(risk_aversion),
        cardinality=min(int(cardinality), len(market.expected_returns)),
        max_weight=float(max_weight),
        transaction_cost_bps=float(transaction_cost_bps),
        qaoa_reps=int(qaoa_reps),
        quantum_samples=int(samples),
        min_liquidity=float(min_liquidity),
        turnover_limit=float(turnover_limit),
        min_lot_size=float(min_lot_size),
        sector_max_weight=float(sector_max),
    )
    metadata_source = metadata_upload if metadata_upload else "sample_data/asset_metadata_sample.csv"
    try:
        metadata = load_asset_metadata(metadata_source, list(market.expected_returns.index))
    except Exception as exc:
        st.warning(f"Asset metadata skipped. Details: {exc}")
        metadata = None
    results, summary = compare_solvers(market, config, [ClassicalMeanVarianceSolver(), QuantumQAOASolver(), RiskParitySolver(), BlackLittermanSolver()])
    constrained_weights = {result.solver_name: apply_real_world_constraints(result.weights, config, metadata) for result in results}
    display_summary = summary.rename(
        columns={
            "sharpe": "risk_adjusted_score",
            "sortino": "downside_protection_score",
            "annual_return": "expected_yearly_growth",
            "annual_volatility": "instability_risk",
            "max_drawdown": "worst_drop",
        }
    )
    st.subheader("Advanced Improvement Plan Metrics")
    st.dataframe(display_summary.style.format(precision=6), width="stretch")
    alloc_df = pd.DataFrame(constrained_weights).reset_index(names="asset")
    alloc_long = alloc_df.melt(id_vars="asset", var_name="improvement_method", value_name="weight")
    st.plotly_chart(px.bar(alloc_long, x="asset", y="weight", color="improvement_method", barmode="group"), width="stretch")
    equity = pd.concat([run_static_backtest(market, constrained_weights[r.solver_name], config)["equity_curve"].rename(r.solver_name) for r in results], axis=1)
    st.plotly_chart(px.line(equity, y=equity.columns), width="stretch")
    st.subheader("Experimental Quantum Optimization Notes")
    for result in results:
        st.json({"method": result.solver_name, "status": result.status, "metadata": result.metadata})
    factor_upload = st.file_uploader("Factor returns CSV", type=["csv"], key="factor_upload")
    if factor_upload:
        factors = pd.read_csv(factor_upload)
        date_col = factors.columns[0]
        factors[date_col] = pd.to_datetime(factors[date_col], errors="coerce")
        factors = factors.dropna(subset=[date_col]).set_index(date_col).sort_index()
        st.dataframe(factor_exposures(market.returns, factors.apply(pd.to_numeric, errors="coerce").dropna()), width="stretch")
    html = build_comparison_report(market, results, summary, config)
    st.download_button("Export advanced quant report", html, "quantfolio_advanced_report.html", "text/html")
