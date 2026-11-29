# Jaweb — project documentation / documentation du projet

Public, read-only documentation for the Jaweb (جاوب) academic project. No secrets,
environment files, API keys, session data or student records are published here.

Documentation publique du projet académique Jaweb (جاوب). Aucun secret, fichier
d'environnement, clé API, session ou donnée d'élève n'est publié ici.

## Deliverables / Livrables

| File / Fichier | Description |
| --- | --- |
| `report/Jaweb_Project_Report.docx` | French academic report (BTS databases / IT) — editable source in `report/` |
| `database/database.sql` | Fresh-database SQLite/libSQL schema for the 9 real Jaweb tables |
| `database/queries.sql` | Commented SQL examples (French) using only real tables and columns |
| `diagrams/architecture.svg` | Technical architecture diagram |
| `diagrams/er-diagram.svg` | Entity–relationship diagram matching `apps/api/src/db/schema.ts` |
| `assets/jaweb-qr.svg`, `assets/jaweb-qr.png` | QR code for the public showcase: <https://jaweb-olive.vercel.app/> |

The live public showcase is the site root: <https://jaweb-olive.vercel.app/>.
Log in at <https://jaweb-olive.vercel.app/login>.

## Regenerate / Régénérer

Python 3 with `python-docx` is required only for generation (it is not a runtime
dependency of the application):

```sh
python3 -m pip install python-docx
python3 docs/report/generate_report.py   # rebuild the DOCX
python3 docs/assets/generate_qr.py       # rebuild the QR assets
python3 docs/build.py                    # regenerate + publish to apps/web/public/docs/
python3 docs/validate.py                 # verify all deliverables and links
python3 docs/database/test_sql.py        # SQL only
```

Or from the repository root with pnpm: `pnpm docs:build` and `pnpm docs:validate`.

## Accuracy note / Note d'exactitude

Content is derived from the actual code, migrations and tests — not from plans alone.
Implemented, partially implemented and planned behaviour are described separately in
the report. No screenshots are included because the repository contains none; the
two diagrams are drawn from the real schema and architecture. Automatic LLM grading
is currently disabled: non-alias free-text answers go to teacher review.
