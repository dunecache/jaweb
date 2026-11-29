import { Link } from "react-router";

import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/cn";
import type { ShowcaseCopy, ShowcaseLocale } from "@/lib/showcase-copy";

export function ShowcaseHeader({
  copy,
  locale,
  setLocale,
}: {
  copy: ShowcaseCopy;
  locale: ShowcaseLocale;
  setLocale: (locale: ShowcaseLocale) => void;
}) {
  return (
    <header className="border-b border-border bg-card">
      <div className="mx-auto flex max-w-[1200px] flex-wrap items-center justify-between gap-x-6 gap-y-3 px-5 py-4 sm:px-8">
        <Link to="/" translate="no" className="font-serif text-xl font-semibold text-foreground">
          Jaweb{" "}
          <span className="font-sans text-xs font-normal text-muted-foreground">
            {copy.hero.arabicName}
          </span>
        </Link>
        <nav
          aria-label={copy.header.navigation}
          className="flex flex-wrap items-center gap-x-5 gap-y-2 text-sm"
        >
          <fieldset className="flex items-center gap-0.5 rounded-lg border border-border bg-background p-0.5">
            <legend className="sr-only">{copy.language.label}</legend>
            {(["en", "fr"] as const).map((option) => (
              <button
                key={option}
                type="button"
                aria-pressed={locale === option}
                onClick={() => setLocale(option)}
                className={cn(
                  "rounded-md px-2 py-1 font-mono text-xs transition-colors",
                  locale === option
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:text-foreground",
                )}
              >
                {option === "en" ? copy.language.english : copy.language.french}
              </button>
            ))}
          </fieldset>
          <Link to="/login" className="text-muted-foreground hover:text-foreground hover:underline">
            {copy.header.logIn}
          </Link>
          <Link to="/teacher" className={buttonVariants({ size: "sm" })}>
            {copy.header.openDashboard}
          </Link>
        </nav>
      </div>
    </header>
  );
}
