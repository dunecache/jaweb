#!/usr/bin/env python3
"""Generate docs/report/Jaweb_Project_Report.docx from content_fr.py.

Install the only dependency first:  python3 -m pip install python-docx
Then run:                          python3 docs/report/generate_report.py

The Word document contains an automatic TOC field (updated by Word on open),
page numbers, a header, captioned diagrams from docs/diagrams, and the QR code
from docs/assets. All editorial content lives in content_fr.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import content_fr  # noqa: E402  (editable source of all French content)

OUTPUT = HERE / "Jaweb_Project_Report.docx"

PRIMARY = "C96442"
INK = "342F2B"
MUTED = "6B645C"
BORDER = "DAD6CE"
SHADE_CODE = "F6F2EC"
SHADE_HEADER = "F1E8E1"

USABLE_WIDTH = 6.47  # A4 (8.27 in) minus 0.9 in margins on each side


# --------------------------------------------------------------------------- #
# OOXML helpers
# --------------------------------------------------------------------------- #

def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_borders(cell, color: str | None = None, size: int = 4) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        element = OxmlElement(f"w:{edge}")
        if color:
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), str(size))
            element.set(qn("w:color"), color)
        else:
            element.set(qn("w:val"), "nil")
        borders.append(element)
    tc_pr.append(borders)


def set_paragraph_shading(paragraph, fill: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def set_paragraph_border(paragraph, side: str = "left", color: str = PRIMARY, size: int = 18) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    element = OxmlElement(f"w:{side}")
    element.set(qn("w:val"), "single")
    element.set(qn("w:sz"), str(size))
    element.set(qn("w:space"), "8")
    element.set(qn("w:color"), color)
    borders.append(element)
    p_pr.append(borders)


def set_repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    element = OxmlElement("w:tblHeader")
    element.set(qn("w:val"), "true")
    tr_pr.append(element)


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def add_field(run, instruction: str, placeholder: str = "") -> None:
    """Insert a Word field into a single run (TOC, PAGE, NUMPAGES)."""
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = placeholder
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, instr, separate, text, end):
        run._r.append(node)


def enable_field_update(doc: Document) -> None:
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    doc.settings.element.append(update)


# --------------------------------------------------------------------------- #
# Styles, header, footer
# --------------------------------------------------------------------------- #

def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Georgia"
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor.from_string(PRIMARY)
    h1.paragraph_format.space_before = Pt(16)
    h1.paragraph_format.space_after = Pt(8)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Georgia"
    h2.font.size = Pt(12.5)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor.from_string(INK)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)
    h2.paragraph_format.keep_with_next = True

    caption = doc.styles["Caption"]
    caption.font.name = "Calibri"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor.from_string(MUTED)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(2)
    caption.paragraph_format.space_after = Pt(10)

    code = doc.styles.add_style("CodeLine", WD_STYLE_TYPE.PARAGRAPH)
    code.base_style = normal
    code.font.name = "Consolas"
    code.font.size = Pt(8.5)
    code.font.color.rgb = RGBColor.from_string(INK)
    code.paragraph_format.space_after = Pt(0)
    code.paragraph_format.line_spacing = 1.0

    callout = doc.styles.add_style("Callout", WD_STYLE_TYPE.PARAGRAPH)
    callout.base_style = normal
    callout.font.size = Pt(9.5)
    callout.font.italic = True
    callout.font.color.rgb = RGBColor.from_string(MUTED)
    callout.paragraph_format.space_before = Pt(8)
    callout.paragraph_format.space_after = Pt(10)
    callout.paragraph_format.left_indent = Inches(0.12)

    toc_title = doc.styles.add_style("TOC Titre", WD_STYLE_TYPE.PARAGRAPH)
    toc_title.base_style = normal
    toc_title.font.name = "Georgia"
    toc_title.font.size = Pt(16)
    toc_title.font.bold = True
    toc_title.font.color.rgb = RGBColor.from_string(PRIMARY)
    toc_title.paragraph_format.space_after = Pt(10)
    toc_title.paragraph_format.keep_with_next = True


def configure_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.header_distance = Inches(0.4)
    section.footer_distance = Inches(0.4)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("Jaweb (جاوب) — Rapport de projet")
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor.from_string(MUTED)
    set_paragraph_border(header, side="bottom", color=BORDER, size=4)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    intro = footer.add_run("Page ")
    intro.font.size = Pt(8.5)
    intro.font.color.rgb = RGBColor.from_string(MUTED)
    page = footer.add_run()
    page.font.size = Pt(8.5)
    add_field(page, "PAGE", "1")
    sep = footer.add_run(" / ")
    sep.font.size = Pt(8.5)
    total = footer.add_run()
    total.font.size = Pt(8.5)
    add_field(total, "NUMPAGES", "1")


# --------------------------------------------------------------------------- #
# Content blocks
# --------------------------------------------------------------------------- #

def add_cover(doc: Document, cover: dict) -> None:
    for _ in range(2):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(cover["project"])
    run.font.name = "Georgia"
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(PRIMARY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(cover["arabic_name"])
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    run = p.add_run(cover["title"])
    run.font.name = "Georgia"
    run.font.size = Pt(19)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(INK)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(cover["subtitle"])
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(18)
    set_paragraph_border(p, side="bottom", color=PRIMARY, size=12)

    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    for cell in table.rows[0].cells:
        set_cell_borders(cell)
    left, right = table.rows[0].cells
    left.width = Inches(4.6)
    right.width = Inches(1.8)

    for label, value in cover["fields"]:
        paragraph = left.paragraphs[0] if not left.paragraphs[0].runs else left.add_paragraph()
        label_run = paragraph.add_run(f"{label} : ")
        label_run.bold = True
        label_run.font.size = Pt(10)
        value_run = paragraph.add_run(value)
        value_run.font.size = Pt(10)
        paragraph.paragraph_format.space_after = Pt(6)

    qr_paragraph = right.paragraphs[0]
    qr_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    qr_path = (HERE / cover["qr_path"]).resolve()
    if not qr_path.is_file():
        raise FileNotFoundError(f"QR image missing: {qr_path}")
    qr_paragraph.add_run().add_picture(str(qr_path), width=Inches(1.25))
    caption = right.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption.add_run(cover["qr_caption"])
    run.font.size = Pt(7.5)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    run = p.add_run(cover["subtitle_note"])
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(cover["version"])
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    doc.add_page_break()


def add_toc(doc: Document) -> None:
    heading = doc.add_paragraph(style="TOC Titre")
    heading.add_run("Table des matières")
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string(MUTED)
    add_field(
        run,
        r'TOC \o "1-3" \h \z \u',
        "Le sommaire est généré automatiquement : clic droit → Mettre à jour le champ.",
    )


def add_caption(doc: Document, text: str, kind: str, counters: dict) -> None:
    counters[kind] += 1
    label = {"figure": "Figure", "table": "Tableau", "encadre": "Encadré"}[kind]
    paragraph = doc.add_paragraph(style="Caption")
    paragraph.add_run(f"{label} {counters[kind]} — {text}")


def add_table(doc: Document, spec: dict, counters: dict) -> None:
    headers = spec["headers"]
    rows = spec["rows"]
    if spec.get("caption"):
        add_caption(doc, spec["caption"], "table", counters)

    if "widths" in spec:
        widths = spec["widths"]
    elif len(headers) == 2:
        widths = [1.7, USABLE_WIDTH - 1.7]
    elif len(headers) == 3:
        widths = [1.45, 2.15, USABLE_WIDTH - 3.6]
    else:
        widths = [1.3, 1.35, 1.5, USABLE_WIDTH - 4.15]

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    set_repeat_header(table.rows[0])

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.width = Inches(widths[index])
        set_cell_shading(cell, SHADE_HEADER)
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(str(header))
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string(INK)

    for row_values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row_values):
            cell = cells[index]
            cell.width = Inches(widths[index])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(str(value))
            run.font.size = Pt(8.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)


def add_sql(doc: Document, spec: dict, counters: dict) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    set_row_cant_split(table.rows[0])
    cell = table.cell(0, 0)
    cell.width = Inches(USABLE_WIDTH)
    set_cell_shading(cell, SHADE_CODE)
    set_cell_borders(cell, color=BORDER, size=4)

    for index, line in enumerate(spec["code"].split("\n")):
        paragraph = cell.paragraphs[0] if index == 0 else cell.add_paragraph()
        paragraph.style = doc.styles["CodeLine"]
        paragraph.add_run(line if line else "\u00a0")

    if spec.get("caption"):
        add_caption(doc, spec["caption"], "encadre", counters)


def add_figure(doc: Document, spec: dict, counters: dict) -> None:
    path = (HERE / spec["path"]).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Diagram missing: {path}")
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(str(path), width=Inches(6.35))
    add_caption(doc, spec["caption"], "figure", counters)


def add_note(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="Callout")
    paragraph.add_run(text)
    set_paragraph_shading(paragraph, SHADE_CODE)
    set_paragraph_border(paragraph)


def add_list(doc: Document, items: list[str], style: str) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style=style)
        paragraph.add_run(item)
        paragraph.paragraph_format.space_after = Pt(3)


def render_block(doc: Document, block: dict, counters: dict) -> None:
    kind = block["type"]
    if kind == "h2":
        doc.add_heading(block["text"], level=2)
    elif kind == "p":
        doc.add_paragraph(block["text"])
    elif kind == "bullets":
        add_list(doc, block["items"], "List Bullet")
    elif kind == "steps":
        add_list(doc, block["items"], "List Number")
    elif kind == "table":
        add_table(doc, block, counters)
    elif kind == "sql":
        add_sql(doc, block, counters)
    elif kind == "figure":
        add_figure(doc, block, counters)
    elif kind == "note":
        add_note(doc, block["text"])
    elif kind == "pagebreak":
        doc.add_page_break()
    else:
        raise ValueError(f"Unknown block type: {kind}")


# --------------------------------------------------------------------------- #

def build() -> Path:
    doc = Document()
    configure_styles(doc)
    configure_page(doc)
    enable_field_update(doc)

    properties = doc.core_properties
    properties.title = "Jaweb (جاوب) — Plateforme de réponses en direct pour la classe"
    properties.subject = "Rapport de projet BTS — analyse, conception et implémentation"
    properties.author = "À compléter"
    properties.keywords = "Jaweb, BTS, base de données, React, Hono, libSQL, rapport"

    counters = {"figure": 0, "table": 0, "encadre": 0}

    for section in content_fr.SECTIONS:
        if section.get("page_break"):
            doc.add_page_break()
        if section.get("cover"):
            add_cover(doc, content_fr.COVER)
            continue
        if section["number"] == 2:
            add_toc(doc)
            doc.add_page_break()
        doc.add_heading(f"{section['number']}. {section['title']}", level=1)
        for block in section["blocks"]:
            render_block(doc, block, counters)

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")
    print(f"Captions: {counters['figure']} figures, {counters['table']} tables, "
          f"{counters['encadre']} SQL examples")
    return OUTPUT


if __name__ == "__main__":
    build()
