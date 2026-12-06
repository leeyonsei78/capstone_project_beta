"""Reproducible search log for the v7 systematic literature review (chapter 2).

Queries Crossref REST API (bibliographic relevance search) and the arXiv API, records the
number of records each query reports and the top-ranked titles that were screened, and writes
results/systematic_review_search_20261206.md. No API key needed.

  python paper/eval/review/sysreview_search.py
"""
import json
import sys
import time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "systematic_review_search_20261206.md"
UA = "capstone-v7-sysreview/1.0 (mailto:privat@naver.com)"

QUERIES = [
    "insurance claim adjudication large language model",
    "insurance underwriting machine learning",
    "health insurance fraud detection rule-based machine learning",
    "dental insurance claim utilization review",
    "insurance claims automation systematic literature review",
    "explainable artificial intelligence insurance",
    "human-in-the-loop deferral expert decision support",
]


def crossref(q, rows=20):
    url = ("https://api.crossref.org/works?query.bibliographic=" + quote(q)
           + f"&rows={rows}&select=DOI,title,container-title,issued,author,type")
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=60) as r:
        msg = json.load(r)["message"]
    items = []
    for it in msg.get("items", []):
        items.append(dict(
            doi=it.get("DOI"),
            title=(it.get("title") or [""])[0],
            venue=(it.get("container-title") or [""])[0],
            year=(it.get("issued", {}).get("date-parts") or [[None]])[0][0],
        ))
    return msg.get("total-results", 0), items


def arxiv(q, n=15):
    url = ("http://export.arxiv.org/api/query?search_query=" + quote("all:" + q)
           + f"&max_results={n}")
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=60) as r:
        s = r.read().decode("utf-8", "replace")
    import re
    entries = re.findall(r"<entry>(.*?)</entry>", s, re.S)
    out = []
    for e in entries:
        t = re.search(r"<title>(.*?)</title>", e, re.S)
        i = re.search(r"<id>(.*?)</id>", e, re.S)
        p = re.search(r"<published>(.*?)</published>", e)
        out.append(dict(title=" ".join((t.group(1) if t else "").split()),
                        url=i.group(1) if i else "", year=(p.group(1)[:4] if p else "")))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lines = ["# 체계적 문헌고찰 검색 로그 (2026-12-06)\n",
             "v7 논문 2장의 검색 재현 기록. Crossref REST API(bibliographic relevance)와 arXiv API를 "
             "질의별로 1회씩 호출했고, 아래는 각 질의의 보고 건수와 상위 20건(arXiv 15건) 제목이다. "
             "선정·제외는 이 상위 목록의 제목·초록 수준에서 수행하였다.\n"]
    total = 0
    for q in QUERIES:
        try:
            n, items = crossref(q)
        except Exception as e:
            lines.append(f"\n## Crossref — `{q}`\n\n- 실패: {e}\n")
            continue
        total += n
        lines.append(f"\n## Crossref — `{q}`\n\n보고 건수: **{n:,}**\n")
        for k, it in enumerate(items, 1):
            lines.append(f"{k}. [{it['year']}] {it['title']} — *{it['venue']}* — {it['doi']}")
        time.sleep(1)
    lines.append(f"\n합계(Crossref 보고 건수, 중복 포함): **{total:,}**\n")
    for q in ["insurance claim adjudication benchmark",
              "multi-agent LLM system failure taxonomy"]:
        try:
            items = arxiv(q)
        except Exception as e:
            lines.append(f"\n## arXiv — `{q}`\n\n- 실패: {e}\n")
            continue
        lines.append(f"\n## arXiv — `{q}`\n\n상위 {len(items)}건\n")
        for k, it in enumerate(items, 1):
            lines.append(f"{k}. [{it['year']}] {it['title']} — {it['url']}")
        time.sleep(3)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
