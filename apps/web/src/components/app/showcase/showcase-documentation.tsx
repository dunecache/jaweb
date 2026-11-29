import type { ShowcaseCopy } from "@/lib/showcase-copy";

export function ShowcaseDocumentation({ copy }: { copy: ShowcaseCopy }) {
  const { documentation } = copy;
  return (
    <div>
      <ul className="divide-y divide-border border-y border-border">
        {documentation.files.map((file) => (
          <li key={file.href}>
            <a
              href={file.href}
              download={file.download ? "" : undefined}
              className="group flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1 py-4"
            >
              <span>
                <span className="font-serif text-lg text-foreground group-hover:text-primary">
                  {file.label}
                </span>
                <span className="mt-1 block text-sm text-muted-foreground">{file.detail}</span>
              </span>
              <span className="font-mono text-xs uppercase tracking-wider text-muted-foreground">
                {file.meta}
              </span>
            </a>
          </li>
        ))}
      </ul>
      <p className="mt-4 text-xs text-muted-foreground">{documentation.note}</p>
    </div>
  );
}
