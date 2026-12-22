#!/usr/bin/env python3
"""Build Journal of Medical Systems submission files (DOCX + PDF) from the
lightweight Markdown source in this folder.

Usage:
    python3 joms_build.py            # build everything
    python3 joms_build.py --check    # build + run validation checks

Source syntax (see manuscript_joms.md):
  # Title
  ## Section             (level-1 heading)
  ### Subsection         (level-2 heading)
  **bold**               inline bold
  [@key1,key2]           citation -> [n, m] (numbered by first appearance)
  {{tab:id}} {{fig:id}}  cross-reference -> Table N / Fig. N
  - item                 bullet paragraph
  :::table ... :::       pipe table with caption/note/widths/size/id metadata
  :::figure ... :::      figure with file/width/caption/id metadata
  :::pagebreak :::       page break
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

CITE_RE = re.compile(r"\[@([^\]]+)\]")
XREF_RE = re.compile(r"\{\{(tab|fig):([A-Za-z0-9_\-]+)\}\}")


def parse_blocks(path: Path):
    text = path.read_text(encoding="utf-8")

    def inc(m):
        inc_path = (path.parent / m.group(1)).resolve()
        return inc_path.read_text(encoding="utf-8")

    text = re.sub(r"@@INCLUDE:([^@]+)@@", inc, text)
    lines = text.splitlines()
    blocks = []
    i = 0
    n = len(lines)

    def flush_para(buf):
        if buf:
            text = " ".join(s.strip() for s in buf).strip()
            if text:
                blocks.append({"type": "para", "text": text})
        return []

    para = []
    while i < n:
        line = lines[i]
        s = line.strip()
        if s.startswith(":::table"):
            para = flush_para(para)
            meta = {}
            rows = []
            i += 1
            while i < n and lines[i].strip() != ":::":
                ln = lines[i].strip()
                if ln.startswith("|"):
                    if re.match(r"^\|[\s:\-|]+\|$", ln):
                        i += 1
                        continue
                    cells = [c.strip() for c in ln.strip("|").split("|")]
                    rows.append(cells)
                elif ln:
                    k, _, v = ln.partition(":")
                    meta[k.strip()] = v.strip()
                i += 1
            blocks.append({"type": "table", "meta": meta, "rows": rows})
        elif s.startswith(":::figure"):
            para = flush_para(para)
            meta = {}
            i += 1
            while i < n and lines[i].strip() != ":::":
                ln = lines[i].strip()
                if ln:
                    k, _, v = ln.partition(":")
                    meta[k.strip()] = v.strip()
                i += 1
            blocks.append({"type": "figure", "meta": meta})
        elif s == ":::pagebreak:::" or s == ":::pagebreak":
            para = flush_para(para)
            blocks.append({"type": "pagebreak"})
        elif s.startswith("# "):
            para = flush_para(para)
            blocks.append({"type": "title", "text": s[2:].strip()})
        elif s.startswith("### "):
            para = flush_para(para)
            blocks.append({"type": "h2", "text": s[4:].strip()})
        elif s.startswith("## "):
            para = flush_para(para)
            blocks.append({"type": "h1", "text": s[3:].strip()})
        elif not s:
            para = flush_para(para)
        elif s.startswith("- "):
            para = flush_para(para)
            blocks.append({"type": "bullet", "text": s[2:].strip()})
        else:
            para.append(line)
        i += 1
    flush_para(para)
    return blocks


def iter_text_slots(blocks):
    """Yield (block, field) in reading order for citation numbering / replacement."""
    for b in blocks:
        t = b["type"]
        if t in ("title", "h1", "h2", "para", "bullet"):
            yield b, "text"
        elif t == "table":
            m = b["meta"]
            for k in ("caption", "note"):
                if m.get(k):
                    yield m, k
            for r_i, row in enumerate(b["rows"]):
                for c_i, cell in enumerate(row):
                    yield row, c_i
        elif t == "figure":
            m = b["meta"]
            if m.get("caption"):
                yield m, "caption"


class Numbering:
    def __init__(self, blocks, refs: dict | None):
        self.tables = {}
        self.figures = {}
        t_i = f_i = 0
        for b in blocks:
            if b["type"] == "table":
                t_i += 1
                self.tables[b["meta"]["id"]] = t_i
            elif b["type"] == "figure":
                f_i += 1
                self.figures[b["meta"]["id"]] = f_i
        self.cite_order = []
        if refs is not None:
            for obj, field in iter_text_slots(blocks):
                val = obj[field]
                if not isinstance(val, str):
                    continue
                for m in CITE_RE.finditer(val):
                    for k in m.group(1).split(","):
                        k = k.strip()
                        if k not in self.cite_order:
                            self.cite_order.append(k)
        self.refs = refs
        self.cite_num = {k: i + 1 for i, k in enumerate(self.cite_order)}

    def fmt_cite(self, keys):
        nums = sorted(self.cite_num[k.strip()] for k in keys.split(","))
        out = []
        i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                out.append(f"{nums[i]}\u2013{nums[j]}")
            else:
                out.extend(str(x) for x in nums[i : j + 1])
            i = j + 1
        return "[" + ", ".join(out) + "]"

    def resolve(self, text: str) -> str:
        if text is None:
            return text

        def rc(m):
            return self.fmt_cite(m.group(1))

        def rx(m):
            kind, ident = m.group(1), m.group(2)
            if kind == "tab":
                return f"Table {self.tables[ident]}"
            return f"Fig. {self.figures[ident]}"

        text = CITE_RE.sub(rc, text)
        text = XREF_RE.sub(rx, text)
        text = text.replace("`", "")
        return text

    def resolve_block(self, b):
        """Return a copy of block with citations and xrefs resolved."""
        if b["type"] in ("title", "h1", "h2", "para", "bullet"):
            return dict(b, text=self.resolve(b["text"]))
        if b["type"] == "table":
            m = dict(b["meta"])
            for k in ("caption", "note"):
                if m.get(k):
                    m[k] = self.resolve(m[k])
            rows = [[self.resolve(c) for c in row] for row in b["rows"]]
            return {"type": "table", "meta": m, "rows": rows}
        if b["type"] == "figure":
            m = dict(b["meta"])
            if m.get("caption"):
                m["caption"] = self.resolve(m["caption"])
            return {"type": "figure", "meta": m}
        return b


# --------------------------------------------------------------------------
# DOCX rendering
# --------------------------------------------------------------------------
def build_docx(blocks, numbering, out_path: Path, *, anonymous=False,
               title_note=None, doc_kind="manuscript", refs_heading=True):
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()
    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    def set_font(run, size=10, bold=False, italic=False, color=None):
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(attr), "Times New Roman")
        rfonts.set(qn("w:eastAsia"), "Malgun Gothic")
        if color:
            run.font.color.rgb = RGBColor(*color)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = normal.paragraph_format
    pf.space_after = Pt(4)
    pf.line_spacing = 1.12

    # footer with automatic page number field
    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer_p.add_run("Page ")
    set_font(r, 8.5)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    rr = OxmlElement("w:r")
    rt = OxmlElement("w:t")
    rt.text = "1"
    rr.append(rt)
    fld.append(rr)
    footer_p._p.append(fld)

    def add_marked_runs(par, text, size=10, italic=False, bold=False):
        parts = re.split(r"(\*\*[^*]+\*\*)", text)
        for part in parts:
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                run = par.add_run(part[2:-2])
                set_font(run, size, bold=True, italic=italic)
            else:
                run = par.add_run(part)
                set_font(run, size, bold=bold, italic=italic)

    def para(text, size=10, bold=False, italic=False, align="justify",
             space_before=0, space_after=4, left_indent=None, first_line=None):
        p = doc.add_paragraph()
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "left":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        if left_indent is not None:
            p.paragraph_format.left_indent = Cm(left_indent)
        if first_line is not None:
            p.paragraph_format.first_line_indent = Cm(first_line)
        add_marked_runs(p, text, size=size, italic=italic, bold=bold)
        return p

    def heading(text, level):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if level == 1:
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(5)
            r = p.add_run(text)
            set_font(r, 12, bold=True)
        else:
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(text)
            set_font(r, 10.5, bold=True, italic=True)
        p.paragraph_format.keep_with_next = True
        # outline level for navigation
        ppr = p._p.get_or_add_pPr()
        ol = OxmlElement("w:outlineLvl")
        ol.set(qn("w:val"), str(level - 1))
        ppr.append(ol)
        return p

    def set_cell_text(cell, text, size, bold=False, align="left"):
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
        add_marked_runs(p, text, size=size, bold=bold)

    def shade(cell, fill="E8ECF2"):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    def set_table_border(table):
        tbl = table._tbl
        tblPr = tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "8")
            el.set(qn("w:color"), "000000")
            borders.append(el)
        for edge in ("left", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
        tblPr.append(borders)

    def add_table(block, number):
        meta = block["meta"]
        rows = block["rows"]
        cap = doc.add_paragraph()
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.space_after = Pt(3)
        cap.paragraph_format.keep_with_next = True
        r1 = cap.add_run(f"Table {number} ")
        set_font(r1, 9, bold=True)
        add_marked_runs(cap, meta.get("caption", ""), size=9, bold=False)
        size = float(meta.get("size", 7.8))
        ncols = max(len(r) for r in rows)
        table = doc.add_table(rows=len(rows), cols=ncols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        widths = meta.get("widths")
        total_cm = 16.6
        if widths:
            ws = [float(x) for x in widths.split(",")]
            s = sum(ws)
            ws = [w * total_cm / s for w in ws]
        else:
            ws = [total_cm / ncols] * ncols
        for r_i, row in enumerate(rows):
            for c_i in range(ncols):
                text = row[c_i] if c_i < len(row) else ""
                cell = table.cell(r_i, c_i)
                cell.width = Cm(ws[c_i])
                set_cell_text(cell, text, size, bold=(r_i == 0),
                              align="center" if (c_i > 0 and r_i > 0 and len(text) <= 14) else "left")
                if r_i == 0:
                    shade(cell)
        # enforce widths on grid and rows
        for row in table.rows:
            for i, cell in enumerate(row.cells):
                cell.width = Cm(ws[i])
        set_table_border(table)
        if meta.get("note"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            add_marked_runs(p, meta["note"], size=max(7.2, size - 0.6))

    def add_figure(block, number):
        meta = block["meta"]
        fp = BASE / meta["file"]
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(8)
        from docx.shared import Cm as _Cm
        width = float(meta.get("width", 0.9)) * 16.6
        p.add_run().add_picture(str(fp), width=_Cm(width))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        cap.paragraph_format.space_after = Pt(8)
        r1 = cap.add_run(f"Fig. {number} ")
        set_font(r1, 9, bold=True)
        add_marked_runs(cap, meta.get("caption", ""), size=9)

    first_h1 = True
    for b in blocks:
        rb = numbering.resolve_block(b)
        t = rb["type"]
        if t == "title":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(rb["text"])
            set_font(r, 15, bold=True)
            if anonymous:
                p2 = doc.add_paragraph()
                p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p2.paragraph_format.space_after = Pt(2)
                r2 = p2.add_run("Anonymous Author(s)")
                set_font(r2, 10.5)
                p3 = doc.add_paragraph()
                p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p3.paragraph_format.space_after = Pt(10)
                r3 = p3.add_run("Affiliation withheld for double-anonymous review")
                set_font(r3, 9.5, italic=True)
            if title_note:
                para(title_note, size=9, italic=True, align="center", space_after=8)
        elif t == "h1":
            heading(rb["text"], 1)
        elif t == "h2":
            heading(rb["text"], 2)
        elif t == "para":
            txt = rb["text"]
            if txt.startswith("**Keywords:**"):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(8)
                add_marked_runs(p, txt, size=10)
            else:
                para(txt, size=10)
        elif t == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_marked_runs(p, rb["text"], size=10)
        elif t == "table":
            add_table(rb, numbering.tables[rb["meta"]["id"]])
        elif t == "figure":
            add_figure(rb, numbering.figures[rb["meta"]["id"]])
        elif t == "pagebreak":
            doc.add_page_break()
    # references
    if numbering.refs is not None and numbering.cite_order:
        if refs_heading:
            heading("References", 1)
        for k in numbering.cite_order:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.7)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            n = numbering.cite_num[k]
            run = p.add_run(f"[{n}] ")
            set_font(run, 8.5)
            run2 = p.add_run(numbering.refs[k])
            set_font(run2, 8.5)
    doc.save(str(out_path))
    return doc


# --------------------------------------------------------------------------
# PDF rendering (ReportLab)
# --------------------------------------------------------------------------
def build_pdf(blocks, numbering, out_path: Path, *, anonymous=False,
              title_note=None, refs_heading=True, running_title=None,
              small_margins=False):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                    Spacer, Table, TableStyle, Image, PageBreak,
                                    KeepTogether)
    from reportlab.lib.utils import ImageReader

    fonts = {
        "Serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "Serif-Bold": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "Serif-Italic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "Serif-BoldItalic": "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
    }
    for name, fp in fonts.items():
        try:
            pdfmetrics.registerFont(TTFont(name, fp))
        except Exception:
            pass
    # Hangul fallback for the Korean search queries (Table S11/S12)
    hangul_font = None
    for cand_name, cand_path in (
        ("WQY", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        ("WQY", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttf"),
    ):
        try:
            pdfmetrics.registerFont(TTFont(cand_name, cand_path))
            hangul_font = cand_name
            break
        except Exception:
            continue
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold",
                                  italic="Serif-Italic", boldItalic="Serif-BoldItalic")

    def esc(text):
        # escape XML then re-apply **bold**
        t = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
        if hangul_font:
            t = re.sub(r"([\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]+)",
                       lambda m: f'<font name="{hangul_font}">{m.group(1)}</font>', t)
        return t

    margin_lr = 1.8 * cm if small_margins else 2.2 * cm
    margin_tb = 1.9 * cm if small_margins else 2.2 * cm
    page_w, page_h = A4
    text_w = page_w - 2 * margin_lr

    st = {
        "title": ParagraphStyle("title", fontName="Serif-Bold", fontSize=15, leading=19,
                                alignment=TA_CENTER, spaceAfter=6),
        "sub": ParagraphStyle("sub", fontName="Serif-Italic", fontSize=9.5, leading=12,
                              alignment=TA_CENTER, spaceAfter=2),
        "h1": ParagraphStyle("h1", fontName="Serif-Bold", fontSize=12, leading=15,
                             spaceBefore=10, spaceAfter=4, keepWithNext=1),
        "h2": ParagraphStyle("h2", fontName="Serif-BoldItalic", fontSize=10.5, leading=13.5,
                             spaceBefore=7, spaceAfter=2, keepWithNext=1),
        "body": ParagraphStyle("body", fontName="Serif", fontSize=10, leading=13,
                               alignment=TA_JUSTIFY, spaceAfter=4),
        "bullet": ParagraphStyle("bullet", fontName="Serif", fontSize=10, leading=13,
                                 alignment=TA_JUSTIFY, leftIndent=12, bulletIndent=2,
                                 spaceAfter=2),
        "cap": ParagraphStyle("cap", fontName="Serif", fontSize=9, leading=11.5,
                              spaceBefore=7, spaceAfter=2, keepWithNext=1),
        "capbig": ParagraphStyle("capbig", fontName="Serif", fontSize=9, leading=11.5,
                                 spaceBefore=7, spaceAfter=2, keepWithNext=0),
        "note": ParagraphStyle("note", fontName="Serif", fontSize=7.4, leading=9.2,
                               spaceBefore=2, spaceAfter=7),
        "figcap": ParagraphStyle("figcap", fontName="Serif", fontSize=9, leading=11.5,
                                 alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=8),
        "ref": ParagraphStyle("ref", fontName="Serif", fontSize=8.6, leading=10.6,
                              leftIndent=18, firstLineIndent=-18, spaceAfter=2.2,
                              alignment=TA_LEFT),
    }

    def heading_para(text, level):
        return Paragraph(esc(text), st["h1" if level == 1 else "h2"])

    def page_footer(canv, doc):
        canv.saveState()
        canv.setFont("Serif", 8.5)
        canv.setFillColor(colors.black)
        canv.drawCentredString(page_w / 2.0, 1.15 * cm, f"Page {canv.getPageNumber()}")
        if running_title:
            canv.setFont("Serif-Italic", 7.5)
            canv.drawString(margin_lr, page_h - 1.25 * cm, running_title[:110])
        canv.restoreState()

    frame = Frame(margin_lr, margin_tb, text_w, page_h - 2 * margin_tb, id="main",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc = BaseDocTemplate(str(out_path), pagesize=A4,
                          leftMargin=margin_lr, rightMargin=margin_lr,
                          topMargin=margin_tb, bottomMargin=margin_tb)
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=page_footer)])

    story = []
    for b in blocks:
        rb = numbering.resolve_block(b)
        t = rb["type"]
        if t == "title":
            story.append(Paragraph(esc(rb["text"]), st["title"]))
            if anonymous:
                story.append(Paragraph("Anonymous Author(s)", st["sub"]))
                story.append(Paragraph("Affiliation withheld for double-anonymous review", st["sub"]))
            if title_note:
                story.append(Paragraph(esc(title_note), st["sub"]))
            story.append(Spacer(1, 6))
        elif t == "h1":
            story.append(heading_para(rb["text"], 1))
        elif t == "h2":
            story.append(heading_para(rb["text"], 2))
        elif t == "para":
            story.append(Paragraph(esc(rb["text"]), st["body"]))
        elif t == "bullet":
            story.append(Paragraph(esc(rb["text"]), st["bullet"], bulletText="\u2022"))
        elif t == "pagebreak":
            story.append(PageBreak())
        elif t == "figure":
            meta = rb["meta"]
            fp = BASE / meta["file"]
            iw, ih = ImageReader(str(fp)).getSize()
            w = float(meta.get("width", 0.9)) * text_w
            h = w * ih / iw
            max_h = page_h - 2 * margin_tb - 2.5 * cm
            if h > max_h:
                h = max_h
                w = h * iw / ih
            img = Image(str(fp), width=w, height=h)
            img.hAlign = "CENTER"
            cap = Paragraph(f"<b>Fig. {numbering.figures[meta['id']]}</b> {esc(meta.get('caption', ''))}",
                            st["figcap"])
            story.append(KeepTogether([Spacer(1, 6), img, cap]))
        elif t == "table":
            meta = rb["meta"]
            rows = rb["rows"]
            ncols = max(len(r) for r in rows)
            size = float(meta.get("size", 7.8))
            cell_style = ParagraphStyle("cell", fontName="Serif", fontSize=size,
                                        leading=size * 1.22)
            head_style = ParagraphStyle("cellh", fontName="Serif-Bold", fontSize=size,
                                        leading=size * 1.22)
            widths = meta.get("widths")
            if widths:
                ws = [float(x) for x in widths.split(",")]
                s = sum(ws)
                ws = [w * text_w / s for w in ws]
            else:
                ws = [text_w / ncols] * ncols
            data = []
            for r_i, row in enumerate(rows):
                rr = []
                for c_i in range(ncols):
                    txt = row[c_i] if c_i < len(row) else ""
                    rr.append(Paragraph(esc(txt), head_style if r_i == 0 else cell_style))
                data.append(rr)
            tbl = Table(data, colWidths=ws, repeatRows=1, hAlign="CENTER")
            ts = [
                ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
                ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
                ("TOPPADDING", (0, 0), (-1, -1), 1.8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8ECF2")),
            ]
            tbl.setStyle(TableStyle(ts))
            cap_txt = f"<b>Table {numbering.tables[meta['id']]}</b> {esc(meta.get('caption', ''))}"
            flow = [Paragraph(cap_txt, st["cap"] if len(rows) <= 14 else st["capbig"])]
            # keep caption with table: if table short, use KeepTogether; else rely on keepWithNext
            flow.append(tbl)
            if meta.get("note"):
                flow.append(Paragraph(esc(meta["note"]), st["note"]))
            if len(rows) <= 14:
                story.append(KeepTogether(flow))
            else:
                story.extend(flow)
                story.append(Spacer(1, 6))

    if numbering.refs is not None and numbering.cite_order:
        if refs_heading:
            story.append(heading_para("References", 1))
        for k in numbering.cite_order:
            n = numbering.cite_num[k]
            story.append(Paragraph(f"[{n}] {esc(numbering.refs[k])}", st["ref"]))

    doc.build(story)
    return out_path


# --------------------------------------------------------------------------
# Word counting / validation helpers
# --------------------------------------------------------------------------
def strip_markup(text: str) -> str:
    text = re.sub(r"\[@[^\]]+\]", " ", text)
    text = re.sub(r"\{\{[^}]+\}\}", " X ", text)
    text = text.replace("**", "")
    return text


def count_words(text: str) -> int:
    text = strip_markup(text)
    toks = re.findall(r"[A-Za-z0-9\u00C0-\u024F\u0370-\u03FF][A-Za-z0-9\u00C0-\u024F\u0370-\u03FF'\u2019\-\u2013\u2014.,%]*", text)
    return len(toks)


def word_stats(blocks):
    """Main text = h1/h2/para/bullet blocks, excluding Abstract section and Keywords."""
    in_abstract = False
    main_words = 0
    abstract_words = 0
    head_words = 0
    sections = []
    cur = None
    for b in blocks:
        t = b["type"]
        if t == "h1":
            if b["text"].strip().lower() == "abstract":
                in_abstract = True
                cur = None
                continue
            in_abstract = False
            cur = {"title": b["text"], "words": count_words(b["text"])}
            sections.append(cur)
            head_words += count_words(b["text"])
        elif t == "h2":
            if in_abstract:
                in_abstract = False
            if cur is not None:
                cur["words"] += count_words(b["text"])
                cur["subs"] = cur.get("subs", []) + [{"title": b["text"], "words": count_words(b["text"])}]
            head_words += count_words(b["text"])
        elif t in ("para", "bullet"):
            txt = b["text"]
            if in_abstract:
                if txt.startswith("**Keywords:**"):
                    in_abstract = False
                    continue
                abstract_words += count_words(txt)
            else:
                w = count_words(txt)
                main_words += w
                if cur is not None:
                    cur["words"] += w
                    if "subs" in cur and cur.get("_last_sub") is not None:
                        pass
                    # attribute to last subheading if exists
                    # (we track below)
    # recompute subsection attribution
    in_abstract = False
    for b in blocks:
        t = b["type"]
        if t == "h1":
            in_abstract = (b["text"].strip().lower() == "abstract")
            cur = None
        elif t == "h2":
            in_abstract = False
            # find current section = last appended
            if sections:
                sub = sections[-1].setdefault("subs", [])
                if sub and sub[-1]["title"] == b["text"] and sub[-1]["words"] == count_words(b["text"]):
                    cur = sub[-1]
        elif t in ("para", "bullet") and not in_abstract and b["text"].startswith("**Keywords:**") is False:
            cur = None
    # simpler: per-section attribution only at h1 level is enough for reporting
    return {
        "abstract_words": abstract_words,
        "main_words_excl_headings": main_words,
        "headings_words": head_words,
        "main_words_incl_headings": main_words + head_words,
        "sections": [{"title": s["title"], "words": s["words"] - s["words"] + 0} for s in []],
    }


def section_word_stats(blocks):
    out = []
    in_abstract = True
    cur = None
    stop = False
    for b in blocks:
        t = b["type"]
        if t == "h1":
            low = b["text"].strip().lower()
            if low == "abstract":
                in_abstract = True
                cur = None
            elif low.startswith("statement") or low.startswith("reference") or low.startswith("supplementary"):
                stop = True
            else:
                in_abstract = False
                cur = {"title": b["text"], "words": 0, "subs": []}
                out.append(cur)
        elif stop:
            continue
        elif t == "h2" and not in_abstract and cur is not None:
            sub = {"title": b["text"], "words": 0}
            cur["subs"].append(sub)
        elif t in ("para", "bullet") and not in_abstract and cur is not None:
            if b["text"].startswith("**Keywords:**"):
                continue
            w = count_words(b["text"])
            cur["words"] += w
            if cur["subs"]:
                cur["subs"][-1]["words"] += w
    return out


def declaration_words(blocks):
    words = 0
    on = False
    for b in blocks:
        t = b["type"]
        if t == "h1":
            on = b["text"].strip().lower().startswith("statement")
            continue
        if on and t in ("para", "bullet"):
            words += count_words(b["text"])
    return words


def heading_word_count(blocks):
    words = 0
    on = False
    for b in blocks:
        t = b["type"]
        if t == "h1":
            low = b["text"].strip().lower()
            if low == "abstract":
                on = False
                continue
            if low.startswith("statement") or low.startswith("reference") or low.startswith("supplementary"):
                break
            on = True
            words += count_words(b["text"])
        elif on and t == "h2":
            words += count_words(b["text"])
    return words


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def build_one(md_name, out_stem, *, anonymous=False, title_note=None,
              refs_json="references_joms.json", refs_heading=True,
              small_margins=False, running_title=None):
    md = BASE / md_name
    blocks = parse_blocks(md)
    refs = None
    if refs_json:
        refs = json.loads((BASE / refs_json).read_text(encoding="utf-8"))
    num = Numbering(blocks, refs)
    missing = [k for k in num.cite_order if refs is not None and k not in refs]
    if missing:
        raise SystemExit(f"Unknown citation keys in {md_name}: {missing}")
    docx_path = BASE / (out_stem + ".docx")
    pdf_path = BASE / (out_stem + ".pdf")
    build_docx(blocks, num, docx_path, anonymous=anonymous, title_note=title_note,
               refs_heading=refs_heading)
    build_pdf(blocks, num, pdf_path, anonymous=anonymous, title_note=title_note,
              refs_heading=refs_heading, small_margins=small_margins,
              running_title=running_title)
    return blocks, num, docx_path, pdf_path


def main():
    ok = True
    built = []

    # 1. main manuscript (double-anonymous)
    blocks, num, d, p = build_one("manuscript_joms.md", "manuscript_joms",
                                  anonymous=True, refs_json="references_joms.json",
                                  running_title="Journal of Medical Systems \u2013 Review (double-anonymous)")
    built.append((d, p))
    stats = word_stats(blocks)
    secs = section_word_stats(blocks)
    pdf_pages = None
    try:
        import fitz
        pdf_pages = fitz.open(str(p)).page_count
    except Exception:
        pass
    print("== manuscript_joms ==")
    print("  abstract words:", stats["abstract_words"])
    print("  main words (excl. headings):", stats["main_words_excl_headings"])
    print("  main words (incl. headings):", stats["main_words_incl_headings"])
    print("  pdf pages:", pdf_pages)
    for s in secs:
        print(f"   - {s['title']}: {s['words']} words")
        for sub in s["subs"]:
            print(f"       * {sub['title']}: {sub['words']}")
    print("  references cited:", len(num.cite_order))

    # 2. title page
    blocks2, num2, d2, p2 = build_one("title_page_joms.md", "title_page_joms",
                                      anonymous=False, refs_json=None)
    built.append((d2, p2))
    print("== title_page_joms ==", fitz.open(str(p2)).page_count if 'fitz' in sys.modules else '')

    # 3. SI
    blocks3, num3, d3, p3 = build_one("SI_JOMS.md", "SI_JOMS", anonymous=False,
                                      refs_json=None, small_margins=True)
    built.append((d3, p3))

    # 4. PRISMA checklists
    blocks4, num4, d4, p4 = build_one("PRISMA_2020_checklist_JOMS.md", "PRISMA_2020_checklist_JOMS",
                                      anonymous=False, refs_json=None, small_margins=True)
    built.append((d4, p4))
    blocks5, num5, d5, p5 = build_one("PRISMA_S_checklist_JOMS.md", "PRISMA_S_checklist_JOMS",
                                      anonymous=False, refs_json=None, small_margins=True)
    built.append((d5, p5))

    # 5. cover letter
    blocks6, num6, d6, p6 = build_one("cover_letter_joms.md", "cover_letter_joms",
                                      anonymous=False, refs_json=None)
    built.append((d6, p6))

    for d, p in built:
        print("built:", d.name, p.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
