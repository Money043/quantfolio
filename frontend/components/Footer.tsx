import { appUrl, contactUrl, githubUrl, sampleReportUrl } from "@/lib/links";

export function Footer() {
  const links = [
    ["Demo", appUrl],
    ["Report", sampleReportUrl],
    ["GitHub", githubUrl],
    ["Contact", contactUrl]
  ];
  return (
    <footer className="border-t border-white/10 px-6 py-10 sm:px-8">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-lg font-semibold text-white">QuantFolio</p>
          <p className="mt-1 text-sm text-slate-400">Financial Decision Intelligence Engine for Businesses.</p>
        </div>
        <nav aria-label="Footer navigation" className="flex flex-wrap gap-4">
          {links.map(([label, href]) => (
            <a key={label} href={href} className="text-sm text-slate-300 transition hover:text-mint">
              {label}
            </a>
          ))}
        </nav>
      </div>
    </footer>
  );
}
