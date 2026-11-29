import { Link } from "react-router";

import type { ShowcaseCopy } from "@/lib/showcase-copy";

export function ShowcaseFooter({ copy }: { copy: ShowcaseCopy }) {
  const { footer } = copy;
  return (
    <footer className="border-t border-border bg-card">
      <div className="mx-auto max-w-[1200px] px-5 py-12 sm:px-8">
        <div className="grid gap-9 sm:grid-cols-3">
          <div>
            <p translate="no" className="font-serif text-lg font-semibold text-foreground">
              Jaweb{" "}
              <span className="font-sans text-xs font-normal text-muted-foreground">
                {copy.hero.arabicName}
              </span>
            </p>
            <p className="mt-3 text-sm text-muted-foreground">{footer.tagline}</p>
          </div>
          <div>
            <h2 className="font-mono text-xs uppercase tracking-widest text-primary">
              {footer.infoTitle}
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{footer.info}</p>
          </div>
          <div>
            <h2 className="font-mono text-xs uppercase tracking-widest text-primary">
              {footer.exploreTitle}
            </h2>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <a
                  href="#documentation"
                  className="text-muted-foreground hover:text-foreground hover:underline"
                >
                  {footer.documentation}
                </a>
              </li>
              <li>
                <Link
                  to="/login"
                  className="text-muted-foreground hover:text-foreground hover:underline"
                >
                  {copy.header.logIn}
                </Link>
              </li>
              <li>
                <Link
                  to="/teacher"
                  className="text-muted-foreground hover:text-foreground hover:underline"
                >
                  {copy.header.openDashboard}
                </Link>
              </li>
              <li>
                <Link
                  to="/student"
                  className="text-muted-foreground hover:text-foreground hover:underline"
                >
                  {footer.studentArea}
                </Link>
              </li>
            </ul>
          </div>
        </div>
        <p className="mt-10 border-t border-border pt-6 text-xs text-muted-foreground">
          {footer.placeholder}
        </p>
      </div>
    </footer>
  );
}
