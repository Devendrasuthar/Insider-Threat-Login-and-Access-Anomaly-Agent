"""Build deliverables/Group8B_Project_Report.docx from docs/REPORT.md.

Supports the Markdown subset REPORT.md uses: headings, paragraphs, bullet and numbered lists, tables,
fenced code, images (with captions) and **bold** / *italic* / `code` inline. Requires python-docx.
Open the result in Word and press F9 (or let Word update fields) to fill the table of contents.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "REPORT.md"
OUT = ROOT / "deliverables" / "Group8B_Project_Report.docx"
REPO = "https://github.com/farhadabbasiamiri/Insider-Threat-Login-and-Access-Anomaly-Agent"
NAVY = RGBColor(0x0B, 0x3C, 0x5D)
GREY = RGBColor(0x52, 0x60, 0x6D)
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*|https?://\S+)")
TEAM = [
    ("Devendra Suther", "Data Lead"),
    ("Yash Baksheshkumar Patel", "AI/RAG Lead"),
    ("Smit Panchal", "Agent Lead"),
    ("Yash Niravkumar Patel", "App/Deployment Lead"),
    ("Jay Barot", "Evaluation/Security Lead"),
]


def shade(cell, hex_fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def add_hyperlink(paragraph, url: str, text: str | None = None) -> None:
    r_id = paragraph.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                                    is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1F5FA8")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.extend([color, underline])
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text or url
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


def add_inline(paragraph, text: str, size: float | None = None) -> None:
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("http"):
            trail = ""
            while part and part[-1] in ".,;)":
                trail, part = part[-1] + trail, part[:-1]
            add_hyperlink(paragraph, part)
            if trail:
                paragraph.add_run(trail)
            continue
        if part.startswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt((size or 11) - 1)
            run.font.color.rgb = RGBColor(0x33, 0x4E, 0x68)
        elif part.startswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(part)
        if size and not part.startswith("`"):
            run.font.size = Pt(size)


def add_field(paragraph, instr: str) -> None:
    run = paragraph.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", instr), ("w:fldChar", "separate")):
        el = OxmlElement(tag)
        if tag == "w:instrText":
            el.set(qn("xml:space"), "preserve")
            el.text = attr
        else:
            el.set(qn("w:fldCharType"), attr)
        run._r.append(el)
    placeholder = paragraph.add_run("Right-click and choose Update Field to build the table of contents."
                                    if "TOC" in instr else "1")
    placeholder.italic = "TOC" in instr
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(end)


def setup_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1
    for name, size, before in (("Heading 1", 16, 18), ("Heading 2", 13, 12)):
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = NAVY
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True
        rpr = st.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts")
            rpr.append(fonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(attr), "Calibri")
    # Compact TOC entries so the contents fit on one page.
    for name in ("TOC 1", "TOC 2"):
        try:
            st = doc.styles[name]
        except KeyError:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = doc.styles["Normal"]
        st.paragraph_format.space_after = Pt(1)
        st.paragraph_format.line_spacing = 1.0
        if name == "TOC 2":
            st.paragraph_format.left_indent = Inches(0.25)


def title_page(doc: Document) -> None:
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Insider Threat Login and Access Anomaly Agent")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(28), NAVY
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Final Project Report")
    r.font.size, r.font.color.rgb = Pt(16), GREY
    doc.add_paragraph()
    for line, size, bold in (("Group 8B", 14, True), ("AI/ML in Cybersecurity — Graduate Capstone", 12, False),
                             ("Laurentian University · Fall 2026", 12, False)):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(line)
        r.font.size, r.bold = Pt(size), bold
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Supervisor: ")
    r.bold = True
    p.add_run("Farhad Abbasi Amiri")

    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(("Author", "Role")):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold, run.font.color.rgb = True, RGBColor(0xFF, 0xFF, 0xFF)
        shade(cell, "0B3C5D")
    for name, role in TEAM:
        cells = table.add_row().cells
        cells[0].text, cells[1].text = name, role
    for row in table.rows:
        row.cells[0].width, row.cells[1].width = Inches(2.8), Inches(2.4)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("GitHub repository: ").bold = True
    add_hyperlink(p, REPO)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Submitted November 28, 2026")
    r.font.color.rgb = GREY
    p.add_run().add_break(WD_BREAK.PAGE)

    # Not a Heading style, so the contents page does not list itself.
    toc_title = doc.add_paragraph()
    r = toc_title.add_run("Table of Contents")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(16), NAVY
    add_field(doc.add_paragraph(), 'TOC \\o "1-1" \\h \\z \\u')
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def add_table(doc: Document, rows: list[list[str]]) -> None:
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        add_inline(cell.paragraphs[0], h.replace("**", ""), size=9.5)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(cell, "0B3C5D")
    for r_i, row in enumerate(body):
        cells = table.add_row().cells
        for i, val in enumerate(row[: len(header)]):
            cells[i].text = ""
            add_inline(cells[i].paragraphs[0], val, size=9.5)
            if r_i % 2:
                shade(cells[i], "EEF3F8")
    # Repeat the header row on each page.
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    tr_pr.append(hdr)
    doc.add_paragraph()


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert(doc: Document, md: str) -> None:
    lines = md.splitlines()
    # Skip the Markdown title block; the title page replaces it.
    start = next(i for i, l in enumerate(lines) if l.strip() == "---") + 1
    lines = lines[start:]
    figure = 0
    number, prev_numbered = 0, False
    para: list[str] = []

    def flush() -> None:
        if para:
            add_inline(doc.add_paragraph(), " ".join(s.strip() for s in para))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush()
        elif s.startswith("## "):
            flush()
            doc.add_heading(s[3:], level=1)
        elif s.startswith("### "):
            flush()
            doc.add_heading(s[4:], level=2)
        elif s.startswith("```"):
            flush()
            code = []
            i += 1
            while not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            table = doc.add_table(rows=1, cols=1)
            table.style = "Table Grid"
            cell = table.rows[0].cells[0]
            shade(cell, "F3F5F7")
            cell.text = ""
            for j, c in enumerate(code):
                p = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                run = p.add_run(c)
                run.font.name, run.font.size = "Consolas", Pt(9)
            doc.add_paragraph()
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lines[i].strip()):
                    rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        elif m := re.match(r"!\[(.*)\]\((.*)\)", s):
            flush()
            figure += 1
            img = (SRC.parent / m.group(2)).resolve()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(img), width=Inches(6.3))
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(f"Figure {figure}: {m.group(1)}")
            r.italic, r.font.size, r.font.color.rgb = True, Pt(9.5), GREY
        elif s.startswith("- ") or re.match(r"^\d+\.\s+", s):
            flush()
            # A list item may wrap onto indented continuation lines.
            text = s
            while i + 1 < len(lines) and lines[i + 1].startswith(" ") and lines[i + 1].strip():
                i += 1
                text += " " + lines[i].strip()
            if text.startswith("- "):
                add_inline(doc.add_paragraph(style="List Bullet"), text[2:])
            else:
                # Literal numbers restart with every list (Word's shared List Number would keep counting).
                number = number + 1 if prev_numbered else 1
                m = re.match(r"^\d+\.\s+(.*)", text)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.3)
                p.paragraph_format.first_line_indent = Inches(-0.3)
                p.add_run(f"{number}.\t")
                add_inline(p, m.group(1))
            prev_numbered = not text.startswith("- ")
            i += 1
            continue
        else:
            para.append(line)
        prev_numbered = False  # any non-list line ends the current numbered list
        i += 1
    flush()


def main() -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    setup_styles(doc)
    title_page(doc)

    body = doc.add_section(WD_SECTION.CONTINUOUS)
    body.different_first_page_header_footer = False
    sec.different_first_page_header_footer = True  # no footer on the title page
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Group 8B · Insider Threat Login and Access Anomaly Agent · Page ")
    run.font.size, run.font.color.rgb = Pt(9), GREY
    add_field(footer, "PAGE")

    convert(doc, SRC.read_text(encoding="utf-8"))
    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("saved", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
