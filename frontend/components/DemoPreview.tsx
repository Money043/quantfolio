"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Section } from "@/components/Section";

export function DemoPreview() {
  const [expenseCut, setExpenseCut] = useState(12);
  const [priceLift, setPriceLift] = useState(4);

  const impact = useMemo(() => {
    const baseProfit = 220000;
    const expenseSavings = 1620000 * (expenseCut / 100);
    const priceGain = 1620000 * (priceLift / 100) * 0.72;
    return Math.round(baseProfit + expenseSavings + priceGain);
  }, [expenseCut, priceLift]);

  return (
    <Section
      id="demo"
      eyebrow="Interactive preview"
      title="A founder-friendly dashboard, not a finance maze."
      subtitle="This preview is frontend-only, using realistic sample numbers from the product demo."
    >
      <div className="glass grid gap-6 rounded-[2rem] p-5 lg:grid-cols-[0.9fr_1.1fr] lg:p-8">
        <div className="grid gap-4">
          {[
            ["Overall Business Health", "82/100", "Good"],
            ["Profit Efficiency Score", "76/100", "Actionable"],
            ["Cash Health Score", "58/100", "Watch closely"]
          ].map(([label, value, status]) => (
            <div key={label} className="rounded-3xl border border-white/10 bg-black/20 p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">{label}</p>
                <span className="rounded-full bg-mint/10 px-3 py-1 text-xs font-semibold text-mint">{status}</span>
              </div>
              <p className="mt-3 text-4xl font-bold text-white">{value}</p>
            </div>
          ))}
          <div className="rounded-3xl border border-gold/20 bg-gold/10 p-5">
            <p className="text-sm text-gold">Estimated monthly profit impact</p>
            <motion.p key={impact} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="mt-3 text-4xl font-bold text-white">
              ₹{impact.toLocaleString("en-IN")}
            </motion.p>
          </div>
        </div>

        <div className="rounded-3xl border border-white/10 bg-black/20 p-5">
          <h3 className="text-xl font-semibold text-white">Top 3 profit leaks</h3>
          <div className="mt-5 grid gap-3">
            {[
              ["Admin expenses are 14% above benchmark.", "High"],
              ["Cash flow risk likely within 2 months.", "High"],
              ["Marketing spend increased without proportional revenue growth.", "Medium"]
            ].map(([text, level]) => (
              <div key={text} className="flex items-start justify-between gap-4 rounded-2xl bg-white/[0.055] p-4">
                <p className="text-sm leading-6 text-slate-200">{text}</p>
                <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-slate-200">{level}</span>
              </div>
            ))}
          </div>

          <div className="mt-7 grid gap-5">
            <label className="grid gap-2 text-sm text-slate-300">
              Reduce expenses by {expenseCut}%
              <input
                aria-label="Reduce expenses percentage"
                type="range"
                min="0"
                max="30"
                value={expenseCut}
                onChange={(event) => setExpenseCut(Number(event.target.value))}
                className="accent-mint"
              />
            </label>
            <label className="grid gap-2 text-sm text-slate-300">
              Increase price by {priceLift}%
              <input
                aria-label="Increase price percentage"
                type="range"
                min="0"
                max="12"
                value={priceLift}
                onChange={(event) => setPriceLift(Number(event.target.value))}
                className="accent-cyan"
              />
            </label>
          </div>
        </div>
      </div>
    </Section>
  );
}
