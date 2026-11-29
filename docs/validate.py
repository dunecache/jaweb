#!/usr/bin/env python3
"""Verify the Jaweb documentation deliverables end to end.

Checks: DOCX integrity, SQL execution + example queries (delegated to
docs/database/test_sql.py), schema <-> SQL <-> ER diagram consistency,
the exact set of published artifacts, and the showcase download links.

Run from anywhere: `python3 docs/validate.py`.
"""

from __future__ import annotations

import hashlib
import re
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PUBLIC = ROOT / "apps" / "web" / "public" / "docs"
WEB_SRC = ROOT / "apps" / "web" / "src"

REQUIRED = [
    "report/Jaweb_Project_Report.docx",
    "report/generate_report.py",
    "report/content_fr.py",
    "report/README.md",
    "diagrams/architecture.svg",
    "diagrams/er-diagram.svg",
    "assets/jaweb-qr.svg",
    "assets/jaweb-qr.png",
    "assets/generate_qr.py",
    "database/database.sql",
    "database/queries.sql",
    "database/test_sql.py",
    "database/README.md",
    "README.md",
]

EXPECTED_PUBLIC = {
    "report/Jaweb_Project_Report.docx",
    "report/README.md",
    "database/database.sql",
    "database/queries.sql",
    "README.md",
    "diagrams/architecture.svg",
    "diagrams/er-diagram.svg",
    "assets/jaweb-qr.svg",
    "assets/jaweb-qr.png",
}

DOWNLOAD_REFS = [
    "/docs/report/Jaweb_Project_Report.docx",
    "/docs/database/database.sql",
    "/docs/database/queries.sql",
    "/docs/README.md",
    "/docs/diagrams/architecture.svg",
    "/docs/diagrams/er-diagram.svg",
    "/docs/assets/jaweb-qr.svg",
    "https://jaweb-olive.vercel.app/",
]

failures: list[str] = []


def check(condition: bool, message: str) -> None:
    print(("  PASS  " if condition else "  FAIL  ") + message)
    if not condition:
        failures.append(message)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_docx() -> None:
    path = DOCS / "report" / "Jaweb_Project_Report.docx"
    if not path.is_file():
        check(False, "DOCX exists")
        return
    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            check(archive.testzip() is None, "DOCX zip integrity")
            check(
                {
                    "[Content_Types].xml",
                    "word/document.xml",
                    "word/styles.xml",
                    "docProps/core.xml",
                }
                <= names,
                "DOCX contains the required OOXML parts",
            )
            document = archive.read("word/document.xml").decode("utf-8", "replace")
            settings = archive.read("word/settings.xml").decode("utf-8", "replace")
            check("TOC" in settings or "w:fldChar" in document, "DOCX has a TOC field")
            check("w:footerReference" in document, "DOCX has a footer reference")
            images = [name for name in names if name.startswith("word/media/")]
            check(len(images) >= 3, f"DOCX embeds at least 3 images (found {len(images)})")
    except (zipfile.BadZipFile, KeyError) as error:
        check(False, f"DOCX opens as a valid zip: {error}")
        return
    try:
        from docx import Document  # type: ignore[import-not-found]

        document_object = Document(path)
        check(
            len(document_object.paragraphs) > 80 and len(document_object.tables) >= 3,
            f"python-docx reopens the report "
            f"({len(document_object.paragraphs)} paragraphs, "
            f"{len(document_object.tables)} tables)",
        )
    except ImportError:
        print("  WARN  python-docx not installed; OOXML checks only")


def validate_sql() -> None:
    script = DOCS / "database" / "test_sql.py"
    if not script.is_file():
        check(False, "SQL validator exists")
        return
    result = subprocess.run([sys.executable, str(script)], cwd=ROOT, check=False)
    check(result.returncode == 0, "database.sql + queries.sql execute on fresh data")


def schema_consistency() -> None:
    schema_text = (ROOT / "apps/api/src/db/schema.ts").read_text(encoding="utf-8")
    sql_text = (DOCS / "database/database.sql").read_text(encoding="utf-8")
    er_text = (DOCS / "diagrams/er-diagram.svg").read_text(encoding="utf-8")

    var_to_table = dict(
        re.findall(r'export const (\w+) = sqliteTable\(\s*"([^"]+)"', schema_text)
    )
    schema_tables = set(var_to_table.values())
    sql_tables = set(
        re.findall(r"CREATE TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+[`\"]?([a-z_]+)[`\"]?", sql_text, re.I)
    )
    er_lower = er_text.lower()
    er_tables = {name for name in schema_tables if name.lower() in er_lower}

    check(len(schema_tables) == 9, f"schema.ts declares 9 tables (found {len(schema_tables)})")
    check(schema_tables == sql_tables, f"database.sql tables == schema.ts tables ({sorted(sql_tables)})")
    check(
        er_tables == schema_tables,
        f"ER diagram shows every table (missing {sorted(schema_tables - er_tables)})",
    )

    schema_refs = {
        var_to_table[var]
        for var in re.findall(r"\.references\(\(\)\s*=>\s*(\w+)\.id\s*\)", schema_text)
        if var in var_to_table
    }
    sql_refs = set(re.findall(r"REFERENCES\s+[`\"]?([a-z_]+)[`\"]?", sql_text, re.I))
    check(schema_refs <= sql_refs, f"all schema foreign keys are in database.sql ({sorted(schema_refs)})")


def validate_qr() -> None:
    generator = (DOCS / "assets/generate_qr.py").read_text(encoding="utf-8")
    check("https://jaweb-olive.vercel.app/" in generator, "QR source encodes the showcase URL")
    png = (DOCS / "assets/jaweb-qr.png").read_bytes()
    check(png[:8] == b"\x89PNG\r\n\x1a\n", "QR PNG has a valid signature")
    if len(png) >= 24:
        width, height = struct.unpack(">II", png[16:24])
        check(min(width, height) >= 600, f"QR PNG is at least 600px ({width}x{height})")
    svg = (DOCS / "assets/jaweb-qr.svg").read_text(encoding="utf-8", errors="replace")
    check("<svg" in svg and ("<path" in svg or "<rect" in svg), "QR SVG contains vector modules")


def validate_publication() -> None:
    if not PUBLIC.is_dir():
        check(False, "public/docs exists (run `python3 docs/build.py`)")
        return
    published = {
        str(path.relative_to(PUBLIC))
        for path in PUBLIC.rglob("*")
        if path.is_file()
    }
    check(published == EXPECTED_PUBLIC, f"public/docs has only allow-listed files ({sorted(published)})")
    for src, dest in {
        "report/Jaweb_Project_Report.docx": "report/Jaweb_Project_Report.docx",
        "report/README.md": "report/README.md",
        "database/database.sql": "database/database.sql",
        "database/queries.sql": "database/queries.sql",
        "README.md": "README.md",
        "diagrams/architecture.svg": "diagrams/architecture.svg",
        "diagrams/er-diagram.svg": "diagrams/er-diagram.svg",
        "assets/jaweb-qr.svg": "assets/jaweb-qr.svg",
        "assets/jaweb-qr.png": "assets/jaweb-qr.png",
    }.items():
        canonical = DOCS / src
        copy = PUBLIC / dest
        if canonical.is_file() and copy.is_file():
            check(digest(canonical) == digest(copy), f"published copy matches docs/{src}")


def validate_web_links() -> None:
    sources = "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in WEB_SRC.rglob("*.tsx")
    ) + "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in WEB_SRC.rglob("*.ts")
    )
    for reference in DOWNLOAD_REFS:
        check(reference in sources, f"showcase references {reference}")
    router = (WEB_SRC / "router.tsx").read_text(encoding="utf-8")
    check("HomeRedirect" not in router, "root route is the public showcase, not a redirect")
    root_segment = router.split('path: "/"', 1)[-1].split('path: "/login"', 1)[0]
    check("useMe" not in root_segment, "public route does not call useMe")
    public_dir = WEB_SRC / "routes" / "public"
    check(public_dir.is_dir(), "public showcase route lives under routes/public/")
    showcase_files = [
        *public_dir.rglob("*.tsx"),
        *(WEB_SRC / "components/app/showcase").rglob("*.tsx"),
    ] if public_dir.is_dir() else []
    code_lines = [
        line
        for path in showcase_files
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if not line.lstrip().startswith(("//", "*", "/*"))
    ]
    code = "\n".join(code_lines)
    check(
        not any(token in code for token in ("useMe(", "@/lib/auth", "apiRequest(", "fetch(")),
        "no auth query or API call inside the public showcase",
    )


def main() -> int:
    print("Jaweb documentation validation")
    print("1. Canonical artifacts")
    for item in REQUIRED:
        check((DOCS / item).is_file(), f"docs/{item} exists")
    print("2. DOCX")
    validate_docx()
    print("3. SQL")
    validate_sql()
    print("4. Schema consistency")
    schema_consistency()
    print("5. QR code")
    validate_qr()
    print("6. Published artifacts")
    validate_publication()
    print("7. Website links")
    validate_web_links()

    if failures:
        print(f"\nFAILED: {len(failures)} check(s)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
