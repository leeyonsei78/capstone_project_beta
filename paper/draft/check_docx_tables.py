"""Check that every table in a built .docx kept the column count of its markdown source.

The docx builder writes one table per `@TABLE` block and silently drops cells beyond the
first row's width, so a mismatch is invisible in the .docx alone. This script compares the
number of cells per row in the markdown block with the number of cells in the built table.

    python paper/draft/check_docx_tables.py paper/draft/main_draft_v9_1_ko.md paper/draft/main_draft_v9_1_ko.docx
"""
import sys
from pathlib import Path

import docx


def md_tables(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    tables = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("@TABLE"):
            caption = s[len("@TABLE"):].strip()
            rows = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if not all(set(c) <= set(":-") for c in cells):
                    rows.append(cells)
                j += 1
            tables.append((caption, rows))
            i = j
        else:
            i += 1
    return tables


def main(md_path, docx_path):
    src = md_tables(md_path)
    doc = docx.Document(docx_path)
    built = doc.tables
    problems = []
    if len(src) != len(built):
        problems.append(f"table count differs: markdown {len(src)} vs docx {len(built)}")
    for idx, ((caption, rows), table) in enumerate(zip(src, built)):
        ncols = len(rows[0]) if rows else 0
        if len(table.columns) != ncols:
            problems.append(f"[{idx}] {caption}: header columns {ncols} vs docx {len(table.columns)}")
        if len(table.rows) != len(rows):
            problems.append(f"[{idx}] {caption}: rows {len(rows)} vs docx {len(table.rows)}")
        for r, row in enumerate(rows):
            if len(row) != ncols:
                problems.append(f"[{idx}] {caption}: markdown row {r} has {len(row)} cells, header has {ncols}")
            if r < len(table.rows):
                got = len(table.rows[r].cells)
                if got != ncols:
                    problems.append(f"[{idx}] {caption}: docx row {r} has {got} cells, header has {ncols}")
    if problems:
        print(f"FAIL {docx_path}")
        for p in problems:
            print("  -", p)
        return 1
    print(f"OK   {docx_path}: {len(built)} tables, columns and rows match the markdown")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
