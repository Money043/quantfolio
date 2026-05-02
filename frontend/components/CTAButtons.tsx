import { ArrowRight, FileText } from "lucide-react";
import { appUrl, sampleReportUrl } from "@/lib/links";

export function CTAButtons({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`flex flex-col gap-3 sm:flex-row ${compact ? "" : "justify-center lg:justify-start"}`}>
      <a
        href={appUrl}
        className="inline-flex items-center justify-center gap-2 rounded-full bg-mint px-6 py-3 text-sm font-bold text-ink transition hover:-translate-y-0.5 hover:bg-cyan focus:outline-none focus:ring-2 focus:ring-mint focus:ring-offset-2 focus:ring-offset-ink"
      >
        Try Demo
        <ArrowRight className="h-4 w-4" aria-hidden />
      </a>
      <a
        href={sampleReportUrl}
        className="inline-flex items-center justify-center gap-2 rounded-full border border-white/15 bg-white/8 px-6 py-3 text-sm font-bold text-white transition hover:-translate-y-0.5 hover:bg-white/14 focus:outline-none focus:ring-2 focus:ring-cyan focus:ring-offset-2 focus:ring-offset-ink"
      >
        <FileText className="h-4 w-4" aria-hidden />
        View Sample Report
      </a>
    </div>
  );
}
