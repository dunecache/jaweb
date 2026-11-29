# Jaweb (جاوب)

Live classroom answers — see `AGENTS.md` for the operating manual and `ROADMAP.md`
for the build plan. The public project showcase is served at `/`; teacher and
student applications live behind `/login`. Phases 0–7 are implemented, with the
limitations recorded in `TODO.md` and the Phase 4 runtime decision in `ROADMAP.md`.

## Quick start

```sh
pnpm install
cp .env.example .env   # then edit secrets
pnpm db:migrate
pnpm dev               # API on :8787, web on :5173
```

Check the API: `curl http://localhost:8787/api/health` → `{"ok":true,"db":"up"}`.

## Scripts

| Command                                                 | Purpose                                        |
| ------------------------------------------------------- | ---------------------------------------------- |
| `pnpm dev`                                              | API + Vite dev server                          |
| `pnpm build`                                            | Typecheck + build the SPA into `apps/web/dist` |
| `pnpm typecheck` / `pnpm lint` / `pnpm format`          | Static checks / autofix                        |
| `pnpm test`                                             | Vitest unit + integration                      |
| `pnpm db:generate` / `pnpm db:migrate` / `pnpm db:seed` | Drizzle workflow                               |
| `pnpm docs:build`                                     | Regenerate docs + publish static downloads      |
| `pnpm docs:validate`                                  | Verify DOCX, SQL, diagrams, links and copies    |

## Documentation & public showcase

- `/` — public bilingual (EN/FR) project showcase: overview, workflows, architecture,
  database explorer, downloadable documentation and QR code to the live site.
- `/login`, `/teacher/*`, `/student/*`, `/leaderboard` — unchanged authenticated app.
- `docs/README.md` — index of the academic deliverables; sources are kept next to
  the generated files under `docs/report/`, `docs/database/` and `docs/diagrams/`.
- Generation needs Python 3 + `python-docx` (not an application dependency).
  Run `python3 -m pip install python-docx` once before `pnpm docs:build`.
