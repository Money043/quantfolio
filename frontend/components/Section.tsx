import type { ReactNode } from "react";

type SectionProps = {
  id?: string;
  eyebrow?: string;
  title?: string;
  subtitle?: string;
  children: ReactNode;
  className?: string;
};

export function Section({ id, eyebrow, title, subtitle, children, className = "" }: SectionProps) {
  return (
    <section id={id} className={`mx-auto w-full max-w-7xl px-6 py-20 sm:px-8 ${className}`}>
      {(eyebrow || title || subtitle) && (
        <div className="mx-auto mb-12 max-w-3xl text-center">
          {eyebrow && (
            <p className="mb-3 text-sm font-semibold uppercase tracking-[0.24em] text-mint">{eyebrow}</p>
          )}
          {title && <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-5xl">{title}</h2>}
          {subtitle && <p className="mt-4 text-base leading-7 text-slate-300 sm:text-lg">{subtitle}</p>}
        </div>
      )}
      {children}
    </section>
  );
}
