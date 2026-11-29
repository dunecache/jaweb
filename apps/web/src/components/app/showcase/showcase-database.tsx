import type { ShowcaseCopy } from "@/lib/showcase-copy";

export function ShowcaseDatabase({ copy }: { copy: ShowcaseCopy }) {
  const { database } = copy;
  return (
    <div>
      <figure className="mb-12">
        <img
          src="/docs/diagrams/er-diagram.svg"
          alt={database.diagramAlt}
          width={1200}
          height={800}
          className="h-auto w-full rounded-xl border border-border bg-card"
        />
        <figcaption className="mt-3 text-xs text-muted-foreground">
          {database.diagramCaption}
        </figcaption>
      </figure>

      <h3 className="font-serif text-xl text-foreground">{database.tablesTitle}</h3>
      <ul className="mt-5 grid gap-x-12 gap-y-5 sm:grid-cols-2">
        {database.tables.map((table) => (
          <li key={table.name} className="border-t border-border pt-3">
            <code className="font-mono text-sm text-foreground">{table.name}</code>
            <p className="mt-1.5 text-sm leading-relaxed text-muted-foreground">
              {table.description}
            </p>
          </li>
        ))}
      </ul>

      <div className="mt-12 grid gap-10 md:grid-cols-2 md:gap-14">
        <div>
          <h3 className="font-serif text-xl text-foreground">{database.keysTitle}</h3>
          <ul className="mt-4 list-disc space-y-2 ps-5 text-sm leading-relaxed text-muted-foreground marker:text-primary">
            {database.keys.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div>
          <h3 className="font-serif text-xl text-foreground">{database.relationshipsTitle}</h3>
          <ul className="mt-4 space-y-2 text-sm leading-relaxed text-muted-foreground">
            {database.relationships.map((item) => (
              <li key={item} className="border-t border-border pt-2">
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
