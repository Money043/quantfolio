import { CTAButtons } from "@/components/CTAButtons";
import { Section } from "@/components/Section";

export function FinalCTA() {
  return (
    <Section className="pb-28">
      <div className="glass mx-auto max-w-5xl overflow-hidden rounded-[2rem] p-8 text-center sm:p-12">
        <div className="mx-auto max-w-3xl">
          <p className="mb-4 text-sm font-semibold uppercase tracking-[0.24em] text-mint">Ready for the first review?</p>
          <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-5xl">
            Turn messy finance files into a clear profit improvement plan.
          </h2>
          <p className="mx-auto mt-5 max-w-2xl text-lg leading-8 text-slate-300">
            Start with demo data, then connect your own financials when you are ready.
          </p>
          <div className="mt-8 flex justify-center">
            <CTAButtons compact />
          </div>
        </div>
      </div>
    </Section>
  );
}
