import { ShowcaseArchitecture } from "@/components/app/showcase/showcase-architecture";
import { ShowcaseDatabase } from "@/components/app/showcase/showcase-database";
import { ShowcaseDocumentation } from "@/components/app/showcase/showcase-documentation";
import { ShowcaseFooter } from "@/components/app/showcase/showcase-footer";
import { ShowcaseHeader } from "@/components/app/showcase/showcase-header";
import { ShowcaseHero } from "@/components/app/showcase/showcase-hero";
import { ShowcaseHowItWorks } from "@/components/app/showcase/showcase-how-it-works";
import { ShowcaseOverview } from "@/components/app/showcase/showcase-overview";
import { ShowcaseSection } from "@/components/app/showcase/showcase-section";
import { useShowcaseLocale } from "@/lib/showcase-copy";

const SKIP_LINK_CLASS =
  "sr-only focus:not-sr-only focus:fixed focus:start-4 focus:top-4 focus:z-[60] focus:rounded-lg focus:bg-card focus:px-4 focus:py-2 focus:text-sm focus:text-foreground focus:ring-3 focus:ring-ring";

export function ShowcasePage() {
  // Public page: no useMe(), no API requests — a 401 must never redirect an
  // anonymous visitor away from the showcase.
  const { locale, setLocale, copy } = useShowcaseLocale();

  return (
    <div lang={locale} dir="ltr" className="min-h-screen bg-background font-sans text-foreground">
      <a href="#main-content" className={SKIP_LINK_CLASS}>
        {copy.skipToContent}
      </a>
      <ShowcaseHeader copy={copy} locale={locale} setLocale={setLocale} />
      <main id="main-content">
        <ShowcaseHero copy={copy} />
        <ShowcaseSection
          id="overview"
          eyebrow={copy.overview.eyebrow}
          title={copy.overview.title}
          intro={copy.overview.intro}
        >
          <ShowcaseOverview copy={copy} />
        </ShowcaseSection>
        <ShowcaseSection
          id="how-it-works"
          eyebrow={copy.howItWorks.eyebrow}
          title={copy.howItWorks.title}
          intro={copy.howItWorks.intro}
        >
          <ShowcaseHowItWorks copy={copy} />
        </ShowcaseSection>
        <ShowcaseSection
          id="architecture"
          eyebrow={copy.architecture.eyebrow}
          title={copy.architecture.title}
          intro={copy.architecture.intro}
        >
          <ShowcaseArchitecture copy={copy} />
        </ShowcaseSection>
        <ShowcaseSection
          id="database"
          eyebrow={copy.database.eyebrow}
          title={copy.database.title}
          intro={copy.database.intro}
        >
          <ShowcaseDatabase copy={copy} />
        </ShowcaseSection>
        <ShowcaseSection
          id="documentation"
          eyebrow={copy.documentation.eyebrow}
          title={copy.documentation.title}
          intro={copy.documentation.intro}
        >
          <ShowcaseDocumentation copy={copy} />
        </ShowcaseSection>
      </main>
      <ShowcaseFooter copy={copy} />
    </div>
  );
}
