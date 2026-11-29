import type { ShowcaseCopy } from "@/lib/showcase-copy";

export function ShowcaseArchitecture({ copy }: { copy: ShowcaseCopy }) {
  const { architecture } = copy;
  return (
    <div className="grid gap-10 md:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] md:items-start md:gap-14">
      <dl className="divide-y divide-border border-y border-border">
        {architecture.stack.map((item) => (
          <div key={item.label} className="grid grid-cols-[5.5rem_minmax(0,1fr)] gap-3 py-3.5">
            <dt className="font-mono text-xs uppercase tracking-wider text-primary">
              {item.label}
            </dt>
            <dd className="text-sm leading-relaxed text-foreground">{item.detail}</dd>
          </div>
        ))}
      </dl>
      <figure>
        <img
          src="/docs/diagrams/architecture.svg"
          alt={architecture.diagramAlt}
          width={960}
          height={540}
          className="h-auto w-full rounded-xl border border-border bg-card"
        />
        <figcaption className="mt-3 text-xs text-muted-foreground">
          {architecture.diagramCaption}
        </figcaption>
      </figure>
    </div>
  );
}
