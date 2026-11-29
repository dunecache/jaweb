#!/usr/bin/env python3
"""Regenerate the Jaweb documentation artifacts and publish them to the SPA.

The canonical files live under docs/. Only the explicit allow-list below is
copied into apps/web/public/docs/, which Vite and Vercel serve as static files.
No environment file, key, session data or student record is ever published.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PUBLIC = ROOT / "apps" / "web" / "public" / "docs"

# source (relative to docs/) -> destination (relative to public/docs/)
PUBLISH: dict[str, str] = {
    "report/Jaweb_Project_Report.docx": "report/Jaweb_Project_Report.docx",
    "report/README.md": "report/README.md",
    "database/database.sql": "database/database.sql",
    "database/queries.sql": "database/queries.sql",
    "README.md": "README.md",
    "diagrams/architecture.svg": "diagrams/architecture.svg",
    "diagrams/er-diagram.svg": "diagrams/er-diagram.svg",
    "assets/jaweb-qr.svg": "assets/jaweb-qr.svg",
    "assets/jaweb-qr.png": "assets/jaweb-qr.png",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    generator = DOCS / "report" / "generate_report.py"
    if not generator.is_file():
        print(f"FAIL: missing generator {generator}", file=sys.stderr)
        return 1

    print("Generating the DOCX report…")
    result = subprocess.run(
        [sys.executable, str(generator)], cwd=ROOT, check=False
    )
    if result.returncode != 0:
        print("FAIL: report generation failed", file=sys.stderr)
        return result.returncode

    missing = [src for src in PUBLISH if not (DOCS / src).is_file()]
    if missing:
        for src in missing:
            print(f"FAIL: missing artifact docs/{src}", file=sys.stderr)
        return 1

    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir(parents=True)

    for src, dest in PUBLISH.items():
        target = PUBLIC / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(DOCS / src, target)
        print(f"published {target.relative_to(ROOT)} ({digest(target)[:12]})")

    print("Done. Run `python3 docs/validate.py` to verify everything.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
