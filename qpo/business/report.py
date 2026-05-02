from __future__ import annotations

from html import escape

import pandas as pd


def build_executive_report(
    scores: dict,
    decisions: list,
    leaks: list,
    benchmark_gaps: dict[str, float],
    forecast_risks: list[str],
) -> str:
    """Build one-page business owner friendly HTML report."""
    overall = scores["Overall Business Health Score"]
    top_decisions = decisions[:3]
    top_leaks = leaks[:3]
    estimated = sum(d.financial_impact_estimate.realistic_case for d in top_decisions)
    action_items = "".join(f"<li>{escape(d.recommended_action)} <span>{escape(d.timeline)}</span></li>" for d in top_decisions) or "<li>Keep weekly finance review rhythm active. <span>7 days</span></li>"
    problems = "".join(f"<li>{escape(l.leak_category)}<small>{escape(l.suggested_fix)}</small></li>" for l in top_leaks) or "<li>No major problem detected<small>Keep monitoring monthly.</small></li>"
    decisions_html = "".join(
        f"<li><b>{escape(d.priority)}</b><span>{escape(d.recommended_action)}</span><strong>Rs {d.financial_impact_estimate.realistic_case:,.0f}/month</strong></li>"
        for d in top_decisions
    ) or "<li><b>Low</b><span>No urgent action required.</span><strong>Rs 0/month</strong></li>"
    gaps = pd.DataFrame([{"metric": k.replace("_", " "), "gap_points": v * 100} for k, v in benchmark_gaps.items()])
    risks = "".join(f"<li>{escape(r)}</li>" for r in forecast_risks)
    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Profit Improvement Plan</title>
  <style>
    :root {{ --ink:#13212e; --muted:#607083; --line:#dce5ef; --soft:#f6f9fc; --accent:#176b5b; --warn:#a45116; }}
    body {{ font-family: Inter, Arial, sans-serif; margin: 0; color: var(--ink); background: #eef3f7; }}
    .page {{ max-width: 1100px; margin: 28px auto; background: white; border-radius: 18px; overflow: hidden; box-shadow: 0 18px 50px rgba(31,48,68,.13); }}
    .hero {{ padding: 34px 38px; background: linear-gradient(135deg,#123047 0%,#176b5b 100%); color: white; }}
    .hero h1 {{ margin: 0; font-size: 34px; }}
    .hero p {{ margin: 8px 0 0; opacity: .88; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; padding: 24px 30px; }}
    h2 {{ margin: 0 0 10px; font-size: 18px; }}
    .score {{ font-size: 42px; font-weight: 850; color: var(--accent); }}
    .box {{ border: 1px solid var(--line); padding: 18px; border-radius: 14px; background: #fff; }}
    .wide {{ grid-column: 1 / -1; }}
    ul, ol {{ padding-left: 20px; margin: 8px 0 0; }}
    li {{ margin: 8px 0; }}
    li small {{ display:block; color: var(--muted); margin-top: 2px; }}
    li span {{ color: var(--muted); margin-left: 8px; }}
    li strong {{ float:right; color: var(--accent); }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 8px; }}
    th, td {{ border-bottom: 1px solid var(--line); padding: 10px; text-align: left; }}
    th {{ background: var(--soft); }}
    .impact {{ font-size: 28px; font-weight: 800; color: var(--accent); }}
    @media print {{ body {{ background:white; }} .page {{ box-shadow:none; margin:0; }} }}
  </style>
</head>
<body>
  <div class="page">
    <div class="hero">
      <h1>Profit Improvement Plan</h1>
      <p>Executive snapshot for owners, operators, investors, and incubators.</p>
    </div>
    <div class="grid">
      <div class="box"><h2>Overall Business Health</h2><div class="score">{overall.score}/100</div><p><b>{escape(overall.grade)}</b> - {escape(overall.explanation)}</p></div>
      <div class="box"><h2>Estimated Profit Improvement</h2><div class="impact">Rs {estimated:,.0f}/month</div><p>Annualized realistic impact: Rs {estimated * 12:,.0f}</p></div>
      <div class="box"><h2>Top 3 Problems</h2><ul>{problems}</ul></div>
      <div class="box"><h2>Top 3 Recommended Actions</h2><ul>{decisions_html}</ul></div>
      <div class="box"><h2>Cash Flow Warning</h2><ul>{risks}</ul></div>
      <div class="box"><h2>Next 30-Day Action Plan</h2><ol>{action_items}</ol></div>
      <div class="box wide"><h2>Benchmark Comparison</h2>{gaps.to_html(index=False, float_format=lambda x: f"{x:.1f}")}</div>
    </div>
  </div>
</body>
</html>"""
