import { DemoPreview } from "@/components/DemoPreview";
import { FeatureGrid } from "@/components/FeatureGrid";
import { FinalCTA } from "@/components/FinalCTA";
import { Footer } from "@/components/Footer";
import { Hero } from "@/components/Hero";
import {
  AudienceSection,
  HowItWorks,
  InsightsSection,
  ProblemSection,
  TrustSection
} from "@/components/StaticSections";
import { Workflow } from "@/components/Workflow";

export default function Home() {
  return (
    <main>
      <Hero />
      <ProblemSection />
      <Workflow />
      <FeatureGrid />
      <DemoPreview />
      <HowItWorks />
      <AudienceSection />
      <InsightsSection />
      <TrustSection />
      <FinalCTA />
      <Footer />
    </main>
  );
}
