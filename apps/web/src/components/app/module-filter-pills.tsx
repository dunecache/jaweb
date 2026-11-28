import { Button } from "@/components/ui/button";

export function ModuleFilterPills({
  modules,
  value,
  onChange,
}: {
  modules: Array<{ id: string; title: string }>;
  value: string;
  onChange: (id: string) => void;
}) {
  if (modules.length < 2) return null;

  return (
    <fieldset aria-label="Filter live exercises by module" className="flex flex-wrap gap-1">
      <Button
        type="button"
        size="sm"
        variant={value ? "outline" : "default"}
        aria-pressed={!value}
        onClick={() => onChange("")}
      >
        All
      </Button>
      {modules.map((module) => (
        <Button
          key={module.id}
          type="button"
          size="sm"
          variant={value === module.id ? "default" : "outline"}
          aria-pressed={value === module.id}
          onClick={() => onChange(module.id)}
        >
          {module.title}
        </Button>
      ))}
    </fieldset>
  );
}
