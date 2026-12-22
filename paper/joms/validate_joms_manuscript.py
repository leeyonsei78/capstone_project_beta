#!/usr/bin/env python3
"""Validate the Journal of Medical Systems submission package.

Checks word limits, abstract, keywords, citations, tables/figures, anonymity,
DOCX/PDF artefacts, and numeric consistency of the tables against the
frozen JIIS source manuscript (paper/jiis/manuscript_jiis.tex).

Writes VALIDATION.txt and exits non-zero if any check fails.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOMS = HERE
JIIS_TEX = HERE.parent / "jiis" / "manuscript_jiis.tex"

import joms_build as JB  # noqa: E402

FORBIDDEN_ANON = [
    "Yonsei", "연세", "정보대학원", "Laina", "LINA", "라이나", "leeyonsei",
    "Jongjae", "Jae Lee", "privat@", "naver.com", "0009-0001", "ORCID",
    "github.com", "이종재",
]
FORBIDDEN_TITLE = ["Yonsei", "연세", "정보대학원", "라이나", "LINA", "leeyonsei", "이종재"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (": " + detail if detail else ""))
    return ok


def pdf_text(path):
    import fitz
    d = fitz.open(str(path))
    return "\n".join(p.get_text() for p in d), d.page_count


def main():
    md_path = JOMS / "manuscript_joms.md"
    blocks = JB.parse_blocks(md_path)
    refs = json.loads((JOMS / "references_joms.json").read_text(encoding="utf-8"))
    num = JB.Numbering(blocks, refs)

    # ---- abstract / keywords ----
    txt = md_path.read_text(encoding="utf-8")
    abstract = txt.split("## Abstract", 1)[1].split("**Keywords:**", 1)[0].replace("**", "").strip()
    ab_words = len(abstract.split())
    check("abstract word count 150-250", 150 <= ab_words <= 250, f"{ab_words} words")
    kw = txt.split("**Keywords:**", 1)[1].split("\n", 1)[0].strip()
    kw_list = [k.strip() for k in kw.split(";") if k.strip()]
    check("keywords 4-6", 4 <= len(kw_list) <= 6, f"{len(kw_list)} keywords")

    # ---- word counts ----
    secs = JB.section_word_stats(blocks)
    body = sum(s["words"] for s in secs)
    heads = JB.heading_word_count(blocks)
    decl = JB.declaration_words(blocks)
    check("main text (Sect. 1-7, excl. headings) <= 5500", body <= 5500, f"{body} words")
    check("main text with headings <= 5500", body + heads <= 5500, f"{body + heads} words")
    check("body + headings + declarations <= 5500 (worst case)", body + heads + decl <= 5500,
          f"{body + heads + decl} words")

    # ---- tables and figures ----
    tables = [b for b in blocks if b["type"] == "table"]
    figs = [b for b in blocks if b["type"] == "figure"]
    check("12 tables in manuscript", len(tables) == 12, str(len(tables)))
    check("2 figures in manuscript", len(figs) == 2, str(len(figs)))
    resolved_text = []
    for b in blocks:
        rb = num.resolve_block(b)
        if rb["type"] in ("para", "bullet"):
            resolved_text.append(rb["text"])
        elif rb["type"] == "table":
            for row in rb["rows"]:
                resolved_text.extend(row)
            resolved_text.append(rb["meta"].get("note", ""))
    alltext = "\n".join(resolved_text)
    for i in range(1, len(tables) + 1):
        check(f"Table {i} cited in text", f"Table {i}" in alltext)
    for i in range(1, len(figs) + 1):
        check(f"Fig. {i} cited in text", f"Fig. {i}" in alltext)
    check("no unresolved xref", "{{" not in alltext and "}}" not in alltext)

    # ---- citations ----
    cited = num.cite_order
    check("all cited keys exist in references_joms.json", all(k in refs for k in cited), f"{len(cited)} cited")
    check("all 59 reference entries are cited", len(cited) == 59 and len(refs) == 59,
          f"{len(cited)} cited / {len(refs)} entries")
    check("no unresolved citation marker in md", "[@" not in alltext)

    # ---- numeric consistency of the 12 tables against JIIS source ----
    if JIIS_TEX.exists():
        tex = JIIS_TEX.read_text(encoding="utf-8")
        tabs = re.findall(r"\\begin\{table\}.*?\\end\{table\}", tex, re.S)
        md = md_path.read_text(encoding="utf-8")
        mblocks = re.findall(r":::table\n.*?:::", md, re.S)
        ids = re.findall(r":::table\nid: (\w+)", md)

        def rows_only(t):
            return "\n".join(ln for ln in t.splitlines() if "&" in ln or ln.strip().startswith("|"))

        def nums(s):
            s = s.replace("−", "-").replace("–", "-").replace("\\,", "").replace("\\!", "").replace("$", "")
            s = re.sub(r"(\d+(?:\.\d+)?)\s*×\s*10[−-](\d+)", r"\1e-\2", s)
            s = re.sub(r"(\d+(?:\.\d+)?)\\times10\^\{?-?(\d+)\}?", r"\1e-\2", s)
            return collections.Counter(re.findall(
                r"(?<![A-Za-z])[+-]?\d+(?:\.\d+)*(?:%|e-\d+)?", s))

        def norm(c):
            out = collections.Counter()
            for k, v in c.items():
                out[k.rstrip("%")] += v
            return out

        ok_all = True
        brief = []
        for i, (tid, blk) in enumerate(zip(ids, mblocks), 1):
            nt2 = norm(nums(rows_only(tabs[i - 1])))
            nm = norm(nums(rows_only(blk)))
            diff = (nt2 - nm) + (nm - nt2)
            # allow the 95% vs 95 formatting difference
            diff.pop("95", None)
            if diff:
                ok_all = False
                brief.append(f"Table {i} {tid}: {dict(diff)}")
        check("table numeric tokens match JIIS source (12 tables)", ok_all, "; ".join(brief) or "all equal")
    else:
        check("JIIS source available for table comparison", False, str(JIIS_TEX))

    # ---- anonymity of manuscript files ----
    ms_md = md_path.read_text(encoding="utf-8")
    found = [w for w in FORBIDDEN_ANON if w in ms_md]
    check("manuscript md has no identifying strings", not found, str(found))

    for pdfname in ["manuscript_joms.pdf", "SI_JOMS.pdf",
                    "PRISMA_2020_checklist_JOMS.pdf", "PRISMA_S_checklist_JOMS.pdf"]:
        t, pages = pdf_text(JOMS / pdfname)
        bad = [w for w in FORBIDDEN_ANON if w in t]
        check(f"{pdfname}: no identifying strings", not bad, str(bad))
        check(f"{pdfname}: no unresolved [@ markers", "[@" not in t, f"{pages} pages")

    # ---- title page identity ----
    tp = (JOMS / "title_page_joms.md").read_text(encoding="utf-8")
    for needle in ["Jongjae Lee", "privat@naver.com", "0009-0001-2693-1482", "Independent Researcher"]:
        check(f"title page contains {needle}", needle in tp)
    bad = [w for w in FORBIDDEN_TITLE if w in tp]
    check("title page has no Yonsei/Laina traces", not bad, str(bad))

    # ---- PDF / DOCX artefacts ----
    ms_text, ms_pages = pdf_text(JOMS / "manuscript_joms.pdf")
    check("manuscript PDF: anonymous author block", "Anonymous Author(s)" in ms_text
          and "Affiliation withheld for double-anonymous review" in ms_text)
    check("manuscript PDF: contains Table 12 and Fig. 2",
          "Table 12" in ms_text and "Fig. 2" in ms_text, f"{ms_pages} pages")
    ref_nums = [int(m) for m in re.findall(r"^\[(\d+)\]\s", ms_text, re.M)]
    check("manuscript PDF: reference list 1..59 in order", ref_nums == list(range(1, 60)),
          f"{len(ref_nums)} entries")
    check("manuscript PDF: page footer present", "Page 1" in ms_text and f"Page {ms_pages}" in ms_text)

    docx_path = JOMS / "manuscript_joms.docx"
    try:
        from docx import Document
        doc = Document(str(docx_path))
        ntab = len(doc.tables)
        nimg = len(doc.inline_shapes)
        check("manuscript DOCX: 12 tables", ntab == 12, str(ntab))
        check("manuscript DOCX: 2 figures", nimg == 2, str(nimg))
        dtxt = "\n".join(p.text for p in doc.paragraphs)
        bad = [w for w in FORBIDDEN_ANON if w in dtxt]
        check("manuscript DOCX: no identifying strings", not bad, str(bad))
        check("manuscript DOCX: contains References heading and [59]",
              "References" in dtxt and any(p.text.startswith("[59]") for p in doc.paragraphs))
    except Exception as e:  # noqa: BLE001
        check("manuscript DOCX readable", False, str(e))

    # ---- search strategies in SI ----
    si = (JOMS / "SI_JOMS.md").read_text(encoding="utf-8")
    if (JOMS / "search_appendix.md").exists():
        si += "\n" + (JOMS / "search_appendix.md").read_text(encoding="utf-8")
    n_urls = len(re.findall(r"https?://api\.crossref\.org/works\?query\.bibliographic=|https?://export\.arxiv\.org/api/query\?search_query=|https://api\.openalex\.org/works\?search=", si))
    check("SI contains 41 executable search requests", n_urls == 41, str(n_urls))
    check("SI search dates present", "6 December 2026" in si and "13 December 2026" in si)
    check("SI contains Korean queries", "보험사기 탐지 머신러닝" in si)

    # ---- write report ----
    failed = [r for r in results if not r[1]]
    out = []
    out.append("== Journal of Medical Systems submission validation ==")
    out.append(f"manuscript MD: paper/joms/manuscript_joms.md")
    out.append(f"== abstract ==\n  {ab_words} words (limit 250, structured) -> {'OK' if 150 <= ab_words <= 250 else 'FAIL'}")
    out.append(f"== keywords ==\n  {len(kw_list)} -> {'OK' if 4 <= len(kw_list) <= 6 else 'FAIL'}")
    out.append("== word counts ==\n"
               f"  main text (Sect. 1-7, excluding abstract, tables, figure captions, declarations): {body} words\n"
               f"  + section/subsection headings: {body + heads} words\n"
               f"  + Statements and Declarations: {body + heads + decl} words\n"
               f"  Review limit: 5,500 words -> {'OK' if body + heads + decl <= 5500 else 'FAIL'}")
    out.append("== section word counts ==")
    for s in secs:
        out.append(f"  {s['title']}: {s['words']}")
    out.append("== tables / figures ==")
    out.append(f"  tables: {len(tables)}; figures: {len(figs)}; references cited: {len(cited)}")
    out.append("== checks ==")
    for name, ok, detail in results:
        out.append(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    out.append("")
    out.append(f"RESULT: {'ALL CHECKS PASSED' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
    (JOMS / "VALIDATION.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("RESULT:", "ALL CHECKS PASSED" if not failed else f"{len(failed)} FAILED")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
