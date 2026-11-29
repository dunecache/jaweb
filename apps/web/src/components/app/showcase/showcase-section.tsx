import type { ReactNode } from "react";

/** Shared section chrome: one quiet rule, a mono eyebrow and a serif heading. */
export function ShowcaseSection({
  id,
  eyebrow,
  title,
  intro,
  children,
}: {
  id: string;
  eyebrow: string;
  title: string;
  intro: string;
  children: ReactNode;
}) {
  return (
    <section
      id={id}
      aria-labelledby={`${id}-heading`}
      className="scroll-mt-6 border-t border-border py-14 sm:py-20"
    >
      <div className="mx-auto max-w-[1200px] px-5 sm:px-8">
        <p className="font-mono text-xs uppercase tracking-widest text-primary">{eyebrow}</p>
        <h2
          id={`${id}-heading`}
          className="mt-3 max-w-[46rem] font-serif text-2xl leading-tight text-foreground sm:text-4xl"
        >
          {title}
        </h2>
        <p className="mt-4 max-w-[46rem] text-sm leading-relaxed text-muted-foreground sm:text-base">
          {intro}
        </p>
        <div className="mt-9">{children}</div>
      </div>
    </section>
  );
}
