"""Build the v7 manuscripts (.docx) from the markdown source with a small dialect.

Dialect
  #  title            ## subtitle           ### H1        #### H2        ##### H3
  plain paragraph     - bullet              > note line
  @TABLE caption       then | a | b | rows  (first row is the header)
  @NOTE text           @REF text             @FIG path|width_in|caption
  **bold** inline in paragraphs and cells

  python paper/draft/build_v7_docx.py ko paper/draft/main_draft_v7_ko.md paper/draft/main_draft_v7_ko.docx
"""
import re
import sys
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

LATIN = "Times New Roman"
EAST = {"ko": "바탕", "en": "Times New Roman"}
BODY_PT = {"ko": 10.5, "en": 11}
LINE = {"ko": 1.55, "en": 1.4}


def set_run_font(run, lang, size=None, bold=None, italic=None):
    run.font.name = LATIN
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), LATIN)
    rfonts.set(qn("w:hAnsi"), LATIN)
    rfonts.set(qn("w:eastAsia"), EAST[lang])
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_runs(p, text, lang, size, bold=False):
    """Split on **bold** markers."""
    for i, chunk in enumerate(re.split(r"(\*\*[^*]+\*\*)", text)):
        if not chunk:
            continue
        b = bold
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            chunk = chunk[2:-2]
            b = True
        r = p.add_run(chunk)
        set_run_font(r, lang, size, bold=b)


def para(doc, text, lang, size=None, bold=False, align=None, before=0, after=None,
         line=None, indent=None, italic=None, color=None, keep_next=False):
    size = size or BODY_PT[lang]
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after if after is not None else (6 if lang == "ko" else 5))
    pf.line_spacing = line or LINE[lang]
    if align is not None:
        p.alignment = align
    elif lang == "ko":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent is not None:
        pf.first_line_indent = Pt(indent)
    if keep_next:
        pf.keep_with_next = True
    add_runs(p, text, lang, size, bold=bold)
    if italic or color:
        for r in p.runs:
            if italic:
                r.italic = True
            if color:
                r.font.color.rgb = color
    return p


def heading(doc, text, level, lang):
    sizes = {1: 13, 2: 11.5, 3: 11}
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt({1: 16, 2: 10, 3: 8}[level])
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    pf.line_spacing = 1.25
    r = p.add_run(text)
    set_run_font(r, lang, sizes[level], bold=True)
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


LANDSCAPE = False


def add_table(doc, caption, rows, lang, note=None):
    if caption:
        para(doc, caption, lang, size=9, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
             before=8, after=3, line=1.15, keep_next=True)
    header, body = rows[0], rows[1:]
    t = doc.add_table(rows=1 + len(body), cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    fs = 7.6 if LANDSCAPE else (8.0 if lang == "ko" else 8.5)
    for j, h in enumerate(header):
        c = t.cell(0, j)
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(p, h, lang, fs, bold=True)
        shade(c, "EDEDED")
    for i, row in enumerate(body, 1):
        for j in range(len(header)):
            c = t.cell(i, j)
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            val = row[j] if j < len(row) else ""
            add_runs(p, val, lang, fs)
            if j > 0 and re.fullmatch(r"[\d.,%\-–/ ]+", val or ""):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # fit to window + proportional widths (long first column)
    tblPr = t._tbl.tblPr
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:type"), "pct")
    tblW.set(qn("w:w"), "5000")
    tblPr.append(tblW)
    if LANDSCAPE and len(header) == 5:
        weights = [15, 19, 19, 21, 40]
    elif LANDSCAPE and len(header) == 3:
        weights = [28, 34, 38]
    else:
        import math
        lens = []
        for j in range(len(header)):
            lens.append(max([len(r[j]) if j < len(r) else 0 for r in rows] + [len(header[j]), 4]))
        weights = [math.sqrt(L) for L in lens]
    total = sum(weights)
    usable = 26.5 if LANDSCAPE else 16.6  # cm between margins
    widths = [usable * w / total for w in weights]
    MIN = 2.0
    for _ in range(6):
        short = [j for j, w in enumerate(widths) if w < MIN]
        if not short:
            break
        deficit = sum(MIN - widths[j] for j in short)
        for j in short:
            widths[j] = MIN
        big = [j for j in range(len(widths)) if widths[j] > MIN]
        pool = sum(widths[j] - MIN for j in big)
        if pool <= 0:
            break
        for j in big:
            widths[j] -= deficit * (widths[j] - MIN) / pool
    for j, w in enumerate(widths):
        for row in t.rows:
            row.cells[j].width = Cm(w)

    # repeat header row on page breaks
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)
    if note:
        para(doc, note, lang, size=8, before=3, after=10, line=1.2)


def add_figure(doc, spec, lang):
    parts = spec.split("|")
    path = Path(parts[0].strip())
    width = float(parts[1]) if len(parts) > 1 and parts[1].strip() else 6.0
    cap = parts[2].strip() if len(parts) > 2 else ""
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(path), width=Cm(width * 2.54))
        if cap:
            para(doc, cap, lang, size=9, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 after=10, line=1.15)
    else:
        para(doc, f"[그림 파일 없음: {path}] {cap}", lang, size=9, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, after=10)


def build(lang, md_path, out_path):
    src = Path(md_path).read_text(encoding="utf-8")
    global LANDSCAPE
    landscape = src.lstrip().startswith("@LANDSCAPE")
    LANDSCAPE = landscape
    if landscape:
        src = src.lstrip()[len("@LANDSCAPE"):]
    lines = src.split("\n")
    doc = docx.Document()

    st = doc.styles["Normal"]
    st.font.name = LATIN
    st.font.size = Pt(BODY_PT[lang])
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts")) or OxmlElement("w:rFonts")
    if rfonts.getparent() is None:
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), EAST[lang])

    sec = doc.sections[0]
    if landscape:
        from docx.enum.section import WD_ORIENT
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(1.6)
        sec.top_margin = sec.bottom_margin = Cm(1.6)
    else:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin = sec.bottom_margin = Cm(2.2)

    title_done = False
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("# ") and not title_done:
            para(doc, s[2:], lang, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 after=6, line=1.25)
            title_done = True
        elif s.startswith("## "):
            para(doc, s[3:], lang, size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 after=12, line=1.25)
        elif s.startswith("### "):
            heading(doc, s[4:], 1, lang)
        elif s.startswith("#### "):
            heading(doc, s[5:], 2, lang)
        elif s.startswith("##### "):
            heading(doc, s[6:], 3, lang)
        elif s.startswith("@TABLE"):
            cap = s[len("@TABLE"):].strip()
            rows = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                j += 1
            note = None
            if j < len(lines) and lines[j].strip().startswith("주."):
                note = lines[j].strip()
                j += 1
            add_table(doc, cap, rows, lang, note)
            i = j - 1
        elif s.startswith("@NOTE"):
            para(doc, s[len("@NOTE"):].strip(), lang, size=8.6, after=8, line=1.3,
                 color=RGBColor(0x33, 0x33, 0x33))
        elif s.startswith("@REF"):
            p = para(doc, s[len("@REF"):].strip(), lang, size=9, after=3, line=1.25)
            p.paragraph_format.left_indent = Pt(14)
            p.paragraph_format.first_line_indent = Pt(-14)
        elif s.startswith("@FIG"):
            add_figure(doc, s[len("@FIG"):].strip(), lang)
        elif s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = LINE[lang]
            add_runs(p, s[2:], lang, BODY_PT[lang])
        elif s.startswith("> "):
            para(doc, s[2:], lang, size=9, after=6, line=1.3)
        else:
            para(doc, s, lang)
        i += 1

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


if __name__ == "__main__":
    lang, md, out = sys.argv[1], sys.argv[2], sys.argv[3]
    p = build(lang, md, out)
    print(f"wrote {p}")
