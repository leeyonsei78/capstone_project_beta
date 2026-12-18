# -*- coding: utf-8 -*-
"""Pre-submission checks for the JIIS (Springer) LaTeX package.

Checks
  1. abstract word count (150-250) in manuscript_jiis.tex and title_page.tex
  2. number of keywords (4-6)
  3. every \\cite key exists in references.bib, and every bib entry is cited
  4. brace balance and \\begin/\\end pairing in the .tex sources
  5. no identifying strings in the double-anonymous review copies
     (author name, affiliation, e-mail, ORCID, GitHub handle or repository URL)
  6. rough page count of the compiled PDFs, if present

Run:  python3 validate_jiis_manuscript.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW_FILES = ["manuscript_jiis.tex", "SI_V_IT_03.tex"]
TITLE_FILE = "title_page.tex"
BIB = "references.bib"

FORBIDDEN = [
    "Yonsei", "연세대", "Jongjae", "이종재", "privat@naver.com", "0009-0001-2693-1482",
    "leeyonsei78", "github.com", "고다운", "이기재", "전병하", "이준기",
    "Independent Researcher", "leejongjae",
]

# The title page is identifying by design (name, e-mail, ORCID), but it must carry no
# institutional trace of the author and no account handle or repository URL.
TITLE_FORBIDDEN = [
    "Yonsei", "연세", "정보대학원", "Graduate School of Information",
    "leeyonsei78", "leejongjae", "github.com", "url{",
]

problems = []
notes = []


def read(name):
    p = HERE / name
    if not p.exists():
        problems.append(f"missing file: {name}")
        return ""
    return p.read_text(encoding="utf-8")


def strip_comments(tex):
    return "\n".join(l for l in tex.split("\n") if not l.lstrip().startswith("%"))


def get_abstract(tex):
    m = re.search(r"\\abstract\{(.+?)\}\s*\n", tex, re.S)
    return m.group(1) if m else None


def word_count(text):
    text = re.sub(r"\$[^$]*\$", " X ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^{}]*\})?", " ", text)
    text = re.sub(r"[{}\\$]", " ", text)
    text = re.sub(r"\d+--\d+", "RANGE", text)
    return len([w for w in text.split() if re.search(r"[A-Za-z0-9]", w)])


def check_abstract(name):
    tex = strip_comments(read(name))
    ab = get_abstract(tex)
    if ab is None:
        problems.append(f"{name}: abstract not found")
        return
    n = word_count(ab)
    ok = 150 <= n <= 250
    print(f"  abstract in {name}: {n} words -> {'OK' if ok else 'OUT OF RANGE'}")
    if not ok:
        problems.append(f"{name}: abstract has {n} words (limit 150-250)")


def check_keywords(name):
    tex = strip_comments(read(name))
    m = re.search(r"\\keywords\{(.+?)\}", tex, re.S)
    if not m:
        problems.append(f"{name}: keywords not found")
        return
    kws = [k.strip() for k in m.group(1).split(",") if k.strip()]
    ok = 4 <= len(kws) <= 6
    print(f"  keywords in {name}: {len(kws)} -> {'OK' if ok else 'OUT OF RANGE'}")
    if not ok:
        problems.append(f"{name}: {len(kws)} keywords (limit 4-6)")


def check_citations():
    bib = read(BIB)
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    cited = set()
    for f in REVIEW_FILES + [TITLE_FILE]:
        tex = strip_comments(read(f))
        for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex):
            for k in m.group(1).split(","):
                if k.strip():
                    cited.add(k.strip())
    missing = sorted(cited - bib_keys)
    unused = sorted(bib_keys - cited)
    print(f"  bib keys: {len(bib_keys)}, cited keys: {len(cited)}")
    if missing:
        problems.append("cited but not in references.bib: " + ", ".join(missing))
    if unused:
        problems.append("in references.bib but never cited: " + ", ".join(unused))


def check_balance(name):
    tex = strip_comments(read(name))
    depth = 0
    for i, ch in enumerate(tex):
        if ch == "{" and (i == 0 or tex[i - 1] != "\\"):
            depth += 1
        elif ch == "}" and (i == 0 or tex[i - 1] != "\\"):
            depth -= 1
            if depth < 0:
                problems.append(f"{name}: unmatched closing brace")
                return
    if depth != 0:
        problems.append(f"{name}: {depth} unclosed brace(s)")
    begins = re.findall(r"\\begin\{([^}]+)\}", tex)
    ends = re.findall(r"\\end\{([^}]+)\}", tex)
    stack = []
    for env in re.finditer(r"\\(begin|end)\{([^}]+)\}", tex):
        kind, name_ = env.group(1), env.group(2)
        if kind == "begin":
            stack.append(name_)
        else:
            if not stack or stack[-1] != name_:
                problems.append(f"{name}: \\end{{{name_}}} does not match {stack[-1] if stack else 'nothing'}")
                return
            stack.pop()
    if stack:
        problems.append(f"{name}: unclosed environment(s): {', '.join(stack)}")
    print(f"  {name}: {len(begins)} begin / {len(ends)} end, braces balanced={depth == 0}")


def check_identifying():
    for f in REVIEW_FILES:
        tex = read(f)
        low = tex.lower().replace("\\_", "_")
        for bad in FORBIDDEN:
            if bad.lower() in low:
                problems.append(f"{f}: identifying string found: {bad!r}")
    print(f"  identifying strings checked in {', '.join(REVIEW_FILES)} ({len(FORBIDDEN)} patterns)")
    tex = strip_comments(read(TITLE_FILE)).lower().replace("\\_", "_")
    for bad in TITLE_FORBIDDEN:
        if bad.lower() in tex:
            problems.append(f"{TITLE_FILE}: institutional or account trace found: {bad!r}")
    print(f"  institutional traces checked in {TITLE_FILE} ({len(TITLE_FORBIDDEN)} patterns)")


def check_pages():
    for name in ["manuscript_jiis.pdf", "SI_V_IT_03.pdf", "title_page.pdf"]:
        p = HERE / name
        if not p.exists():
            notes.append(f"{name} not built")
            continue
        try:
            from pypdf import PdfReader
            pages = len(PdfReader(str(p)).pages)
        except Exception:
            data = p.read_bytes()
            counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
            pages = max(counts) if counts else None
        print(f"  {name}: {pages} pages")
        if name == "manuscript_jiis.pdf" and pages and pages > 25:
            problems.append(f"manuscript_jiis.pdf has {pages} pages (limit 25)")


def main():
    print("== abstract ==")
    for f in ["manuscript_jiis.tex", TITLE_FILE]:
        check_abstract(f)
    print("== keywords ==")
    for f in ["manuscript_jiis.tex", TITLE_FILE]:
        check_keywords(f)
    print("== citations ==")
    check_citations()
    print("== structure ==")
    for f in REVIEW_FILES + [TITLE_FILE]:
        check_balance(f)
    print("== anonymisation ==")
    check_identifying()
    print("== pdfs ==")
    check_pages()

    print()
    if notes:
        for n in notes:
            print("note:", n)
    if problems:
        print("FAILED:")
        for p in problems:
            print(" -", p)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
