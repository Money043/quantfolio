import {
  Activity,
  BarChart3,
  BrainCircuit,
  FileDown,
  Gauge,
  Landmark,
  LineChart,
  WalletCards
} from "lucide-react";
import { Section } from "@/components/Section";

const features = [
  {
    title: "Profit Leak Detection",
    text: "Flags rising COGS, admin overspend, recurring expenses, and vendor concentration.",
    icon: Activity
  },
  {
    title: "Cash Flow Risk Forecasting",
    text: "Highlights negative cash flow risk before it becomes an emergency.",
    icon: WalletCards
  },
  {
    title: "Financial Health Scores",
    text: "Clear 0-100 scores for profit, cost discipline, cash health, and growth readiness.",
    icon: Gauge
  },
  {
    title: "Industry Benchmarking",
    text: "Compares margins, expense ratios, cash conversion, and growth to editable benchmarks.",
    icon: Landmark
  },
  {
    title: "Scenario Simulator",
    text: "Model pricing, vendor savings, revenue growth, collections, and marketing changes.",
    icon: LineChart
  },
  {
    title: "Executive Report Export",
    text: "Generates a business owner friendly one-page report for decisions and follow-up.",
    icon: FileDown
  },
  {
    title: "Recommendations with ₹ Impact",
    text: "Turns problems into priority actions with monthly and annual estimated impact.",
    icon: BrainCircuit
  },
  {
    title: "Advanced Quant/Portfolio Lab",
    text: "Keeps experimental classical and quantum optimization available for advanced users.",
    icon: BarChart3
  }
];

export function FeatureGrid() {
  return (
    <Section
      id="features"
      eyebrow="Capabilities"
      title="Built for action, not just analysis."
      subtitle="QuantFolio explains what is happening, where money is leaking, and what to do next."
    >
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {features.map((feature) => {
          const Icon = feature.icon;
          return (
            <article key={feature.title} className="glass rounded-3xl p-6 transition hover:-translate-y-1 hover:border-mint/40">
              <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-2xl bg-mint/12 text-mint">
                <Icon className="h-5 w-5" aria-hidden />
              </div>
              <h3 className="text-lg font-semibold text-white">{feature.title}</h3>
              <p className="mt-3 text-sm leading-6 text-slate-300">{feature.text}</p>
            </article>
          );
        })}
      </div>
    </Section>
  );
}
