import { Building2, CheckCircle2, FileSpreadsheet, ShieldCheck, Store, Users, Zap } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { Section } from "@/components/Section";

export function ProblemSection() {
  const points = [
    "Owners do not know where profit is leaking.",
    "Finance data is scattered across Excel, bank statements, and expense files.",
    "Reports show numbers but not recommended actions.",
    "Cash flow risk is often noticed too late."
  ];

  return (
    <Section id="problem" eyebrow="Problem" title="Business finance is too slow for daily decisions.">
      <div className="grid gap-4 md:grid-cols-2">
        {points.map((point) => (
          <div key={point} className="rounded-3xl border border-white/10 bg-white/[0.055] p-6">
            <CheckCircle2 className="mb-4 h-5 w-5 text-gold" aria-hidden />
            <p className="text-lg leading-7 text-slate-200">{point}</p>
          </div>
        ))}
      </div>
    </Section>
  );
}

export function HowItWorks() {
  const steps = [
    "Upload CSV/Excel financial data",
    "Select your industry",
    "Review scores, risks, and recommendations",
    "Download executive report"
  ];
  return (
    <Section id="how-it-works" eyebrow="How it works" title="Four steps from files to decisions.">
      <div className="grid gap-4 md:grid-cols-4">
        {steps.map((step, index) => (
          <div key={step} className="glass rounded-3xl p-6">
            <p className="text-sm font-bold text-mint">Step {index + 1}</p>
            <p className="mt-4 text-lg font-semibold text-white">{step}</p>
          </div>
        ))}
      </div>
    </Section>
  );
}

export function AudienceSection() {
  const audiences: Array<[string, LucideIcon]> = [
    ["Small Businesses", Store],
    ["Agencies", Users],
    ["Ecommerce Brands", Building2],
    ["Startups", Zap],
    ["Service Companies", FileSpreadsheet],
    ["Consultants", ShieldCheck]
  ];
  return (
    <Section id="for" eyebrow="Who it is for" title="Built for operators who need clarity fast.">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {audiences.map(([label, Icon]) => (
          <div key={label as string} className="rounded-3xl border border-white/10 bg-white/[0.055] p-6">
            <Icon className="mb-5 h-6 w-6 text-cyan" aria-hidden />
            <h3 className="text-xl font-semibold text-white">{label}</h3>
          </div>
        ))}
      </div>
    </Section>
  );
}

export function InsightsSection() {
  const insights = [
    "Admin expenses are 14% above benchmark.",
    "Cash flow risk likely within 2 months.",
    "Reducing vendor costs by 8% may improve annual profit by ₹2.4L.",
    "Marketing spend increased but revenue did not grow proportionally."
  ];
  return (
    <Section id="insights" eyebrow="Sample insights" title="Plain-English answers your team can act on.">
      <div className="grid gap-4 md:grid-cols-2">
        {insights.map((insight) => (
          <div key={insight} className="rounded-3xl border border-mint/15 bg-mint/[0.06] p-6 text-lg font-medium text-slate-100">
            “{insight}”
          </div>
        ))}
      </div>
    </Section>
  );
}

export function TrustSection() {
  const items = [
    "Built with Python financial analytics",
    "Scenario simulation for practical decisions",
    "Benchmark-driven recommendations",
    "Explainable decision engine",
    "No stock prediction or unsupported trading claims"
  ];
  return (
    <Section id="trust" eyebrow="Credibility" title="Transparent, explainable, and grounded in business data.">
      <div className="mx-auto grid max-w-4xl gap-3">
        {items.map((item) => (
          <div key={item} className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.055] px-5 py-4">
            <ShieldCheck className="h-5 w-5 text-mint" aria-hidden />
            <p className="text-slate-200">{item}</p>
          </div>
        ))}
      </div>
    </Section>
  );
}
