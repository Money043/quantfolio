"use client";

import dynamic from "next/dynamic";
import { motion } from "framer-motion";
import { CTAButtons } from "@/components/CTAButtons";

const HeroVisual = dynamic(() => import("@/components/HeroVisual").then((mod) => mod.HeroVisual), {
  ssr: false,
  loading: () => <div className="glass min-h-[420px] animate-pulse rounded-[2rem]" />
});

export function Hero() {
  return (
    <header className="relative overflow-hidden">
      <div className="subtle-grid absolute inset-0" aria-hidden />
      <div className="mx-auto grid min-h-screen w-full max-w-7xl items-center gap-12 px-6 py-24 sm:px-8 lg:grid-cols-[1fr_0.95fr]">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: "easeOut" }}
          className="relative z-10"
        >
          <p className="mb-5 inline-flex rounded-full border border-mint/25 bg-mint/10 px-4 py-2 text-sm font-semibold text-mint">
            Financial Decision Intelligence Engine for Businesses
          </p>
          <h1 className="max-w-4xl text-5xl font-semibold tracking-tight text-white sm:text-6xl lg:text-7xl">
            Find profit leaks before they drain your business.
          </h1>
          <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-300 sm:text-xl">
            QuantFolio analyzes your sales, expenses, bank statements, and benchmarks to generate a clear
            profit improvement plan with estimated ₹ impact.
          </p>
          <div className="mt-8">
            <CTAButtons />
          </div>
          <div className="mt-10 grid max-w-2xl grid-cols-3 gap-3">
            {[
              ["₹2.4L", "sample annual impact"],
              ["30-60d", "action timeline"],
              ["8", "decision modules"]
            ].map(([value, label]) => (
              <div key={label} className="rounded-2xl border border-white/10 bg-white/[0.055] p-4">
                <p className="text-2xl font-bold text-white">{value}</p>
                <p className="mt-1 text-xs text-slate-400">{label}</p>
              </div>
            ))}
          </div>
        </motion.div>
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.15, duration: 0.8, ease: "easeOut" }}
          className="relative z-10"
        >
          <HeroVisual />
        </motion.div>
      </div>
    </header>
  );
}
