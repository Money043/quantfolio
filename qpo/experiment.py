from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from qpo.backtest import compare_solvers
from qpo.config import OptimizationConfig
from qpo.data import compute_market_inputs, load_price_csv
from qpo.portfolio_models import BlackLittermanSolver, RiskParitySolver
from qpo.reports import build_comparison_report
from qpo.solvers import ClassicalMeanVarianceSolver, QuantumQAOASolver


def run_experiment(
    price_csv,
    output_dir: str | Path = "experiments",
    config: OptimizationConfig | None = None,
) -> tuple[Path, Path]:
    config = config or OptimizationConfig()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    prices = load_price_csv(price_csv)
    market = compute_market_inputs(prices)
    solvers = [ClassicalMeanVarianceSolver(), QuantumQAOASolver(), RiskParitySolver(), BlackLittermanSolver()]
    results, summary = compare_solvers(market, config, solvers)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = output_dir / f"qpo_{run_id}.json"
    html_path = output_dir / f"qpo_{run_id}.html"

    payload = {
        "run_id": run_id,
        "config": asdict(config),
        "summary": summary.reset_index().to_dict(orient="records"),
        "allocations": {r.solver_name: r.weights.to_dict() for r in results},
        "metadata": {r.solver_name: r.metadata for r in results},
    }
    json_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    html_path.write_text(build_comparison_report(market, results, summary, config), encoding="utf-8")
    return json_path, html_path


if __name__ == "__main__":
    run_experiment("sample_data/nse_prices_sample.csv")
