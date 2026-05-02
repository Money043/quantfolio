from __future__ import annotations

import json
from pathlib import Path


DEFAULT_BENCHMARK_PATH = Path(__file__).resolve().parents[2] / "benchmarks" / "industry_benchmarks.json"


def load_benchmarks(path: str | Path = DEFAULT_BENCHMARK_PATH) -> dict[str, dict[str, float]]:
    """Load editable industry benchmarks from JSON."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_benchmark(industry: str, path: str | Path = DEFAULT_BENCHMARK_PATH) -> dict[str, float]:
    """Return benchmark for industry, falling back to general SME."""
    data = load_benchmarks(path)
    key = industry.strip().lower()
    return data.get(key, data["general SME".lower() if "general sme" in data else "general_sme"])


def compare_to_benchmark(metrics, benchmark: dict[str, float]) -> dict[str, float]:
    """Return metric minus benchmark gap."""
    return {
        "gross_margin": metrics.gross_margin - benchmark["gross_margin"],
        "operating_margin": metrics.operating_margin - benchmark["operating_margin"],
        "net_margin": metrics.net_margin - benchmark["net_margin"],
        "cash_conversion": metrics.cash_conversion - benchmark.get("cash_conversion", 0.12),
        "expense_ratio": metrics.expense_ratio - benchmark["expense_ratio"],
        "revenue_growth": metrics.revenue_growth - benchmark["revenue_growth"],
    }
