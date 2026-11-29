import type { ShowcaseCopy } from "@/lib/showcase-copy";

function Bullets({ items }: { items: string[] }) {
  return (
    <ul className="mt-3 list-disc space-y-2 ps-5 text-sm leading-relaxed text-muted-foreground marker:text-primary">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export function ShowcaseOverview({ copy }: { copy: ShowcaseCopy }) {
  const { overview } = copy;
  return (
    <div className="grid gap-10 md:grid-cols-2 md:gap-12">
      <div className="space-y-8">
        <div>
          <h3 className="font-serif text-xl text-foreground">{overview.problemTitle}</h3>
          <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{overview.problem}</p>
        </div>
        <div>
          <h3 className="font-serif text-xl text-foreground">{overview.objectivesTitle}</h3>
          <Bullets items={overview.objectives} />
        </div>
      </div>
      <div className="space-y-8">
        <div>
          <h3 className="font-serif text-xl text-foreground">{overview.usersTitle}</h3>
          <Bullets items={overview.users} />
        </div>
        <div>
          <h3 className="font-serif text-xl text-foreground">{overview.capabilitiesTitle}</h3>
          <Bullets items={overview.capabilities} />
        </div>
      </div>
      <div className="rounded-xl border border-border bg-card p-5 md:col-span-2">
        <p className="font-mono text-xs uppercase tracking-widest text-primary">
          {overview.statusTitle}
        </p>
        <p className="mt-3 text-sm leading-relaxed text-foreground">{overview.status}</p>
      </div>
    </div>
  );
}
