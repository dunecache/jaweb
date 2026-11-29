import { buttonVariants } from "@/components/ui/button";
import { LIVE_URL, type ShowcaseCopy } from "@/lib/showcase-copy";

export function ShowcaseHero({ copy }: { copy: ShowcaseCopy }) {
  return (
    <section aria-labelledby="showcase-hero-heading" className="border-b border-border">
      <div className="mx-auto grid max-w-[1200px] gap-12 px-5 py-14 sm:px-8 sm:py-20 md:grid-cols-[minmax(0,1fr)_auto] md:items-center md:gap-16">
        <div>
          <p className="font-mono text-xs uppercase tracking-widest text-primary">
            {copy.hero.kicker}
          </p>
          <h1
            id="showcase-hero-heading"
            translate="no"
            className="mt-4 font-serif text-4xl leading-[1.1] text-foreground sm:text-6xl"
          >
            Jaweb
            <span
              dir="rtl"
              lang="ar"
              className="mt-2 block font-sans text-2xl font-normal text-muted-foreground sm:text-3xl"
            >
              {copy.hero.arabicName}
            </span>
          </h1>
          <p className="mt-6 max-w-[44rem] text-base leading-relaxed text-muted-foreground">
            {copy.hero.description}
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href="#overview" className={buttonVariants({ size: "lg" })}>
              {copy.hero.explore}
            </a>
            <a href="#documentation" className={buttonVariants({ variant: "outline", size: "lg" })}>
              {copy.hero.documentation}
            </a>
          </div>
        </div>
        <div className="w-fit max-w-full rounded-xl border border-border bg-card p-4">
          <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
            {copy.hero.scanLabel}
          </p>
          <img
            src="/docs/assets/jaweb-qr.svg"
            alt={copy.hero.qrAlt}
            width={176}
            height={176}
            className="mt-3 h-auto w-44 border border-border bg-background"
          />
          <p className="mt-3 text-sm text-muted-foreground">{copy.hero.qrCaption}</p>
          <a
            href={LIVE_URL}
            target="_blank"
            rel="noreferrer"
            className="mt-1 block break-all font-mono text-xs text-primary hover:underline"
          >
            {LIVE_URL}
          </a>
        </div>
      </div>
    </section>
  );
}
