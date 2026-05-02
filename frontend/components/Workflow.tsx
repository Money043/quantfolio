import { ArrowRight } from "lucide-react";
import { Section } from "@/components/Section";

const workflow = [
  "Upload data",
  "Analyze financial health",
  "Detect profit leaks",
  "Simulate scenarios",
  "Download executive report"
];

export function Workflow() {
  return (
    <Section
      id="workflow"
      eyebrow="Solution"
      title="From messy files to a clear improvement plan."
      subtitle="Upload CSV or Excel data and get a practical decision brief in minutes."
    >
      <div className="grid gap-4 lg:grid-cols-5">
        {workflow.map((step, index) => (
          <div key={step} className="relative rounded-3xl border border-white/10 bg-white/[0.055] p-6">
            <p className="mb-6 text-sm font-semibold text-mint">0{index + 1}</p>
            <h3 className="text-xl font-semibold text-white">{step}</h3>
            {index < workflow.length - 1 && (
              <ArrowRight className="absolute -right-5 top-1/2 hidden h-6 w-6 -translate-y-1/2 text-slate-500 lg:block" />
            )}
          </div>
        ))}
      </div>
    </Section>
  );
}
