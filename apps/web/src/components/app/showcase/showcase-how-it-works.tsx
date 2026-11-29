import type { ShowcaseCopy } from "@/lib/showcase-copy";

function Workflow({ title, steps }: { title: string; steps: string[] }) {
  return (
    <div>
      <h3 className="border-t border-border pt-4 font-serif text-xl text-foreground">{title}</h3>
      <ol className="mt-5 space-y-5">
        {steps.map((step, index) => (
          <li key={step} className="flex gap-4">
            <span className="pt-0.5 font-mono text-xs text-primary">
              {String(index + 1).padStart(2, "0")}
            </span>
            <span className="text-sm leading-relaxed text-muted-foreground">{step}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}

export function ShowcaseHowItWorks({ copy }: { copy: ShowcaseCopy }) {
  const { howItWorks } = copy;
  return (
    <div className="grid gap-10 md:grid-cols-2 md:gap-14">
      <Workflow title={howItWorks.teacherTitle} steps={howItWorks.teacherSteps} />
      <Workflow title={howItWorks.studentTitle} steps={howItWorks.studentSteps} />
    </div>
  );
}
