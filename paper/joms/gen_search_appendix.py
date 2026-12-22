#!/usr/bin/env python3
"""Generate the search-strategy appendix (markdown) for the Journal of Medical
Systems submission from the frozen search records in this repository.

Outputs: search_appendix.md (included by SI_JOMS.md through @@INCLUDE:@@).

Sources (unchanged since the literature searches):
  paper/eval/review/results/systematic_review_search_20261206.md  (round 1)
  paper/eval/review/it01/results/sysreview_it02_search.json       (round 2)
  paper/eval/review/it01/results/sysreview_it02_search_kr.json    (round 3)
"""
import json
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent / "eval" / "review"
R1_MD = REVIEW / "results" / "systematic_review_search_20261206.md"
R2_JSON = REVIEW / "it01" / "results" / "sysreview_it02_search.json"
R3_JSON = REVIEW / "it01" / "results" / "sysreview_it02_search_kr.json"

# Round-1 queries: 7 Crossref + 2 arXiv (same order as sysreview_search.py)
R1_CROSSREF = [
    "insurance claim adjudication large language model",
    "insurance underwriting machine learning",
    "health insurance fraud detection rule-based machine learning",
    "dental insurance claim utilization review",
    "insurance claims automation systematic literature review",
    "explainable artificial intelligence insurance",
    "human-in-the-loop deferral expert decision support",
]
R1_ARXIV = [
    "insurance claim adjudication benchmark",
    "multi-agent LLM system failure taxonomy",
]
R3_OPENALEX_FAILED = ["insurance fraud", "insurance claims machine learning"]
R3_OPENALEX_ALL = [
    "insurance fraud",
    "insurance claims machine learning",
    "underwriting machine learning",
    "insurance artificial intelligence",
    "보험사기",
    "보험 인공지능",
]

CR_SELECT_R1 = "DOI,title,container-title,issued,author,type"
CR_SELECT_R2 = "DOI,title,container-title,issued,type,abstract"


def cr_url(q, select, rows=20):
    return ("https://api.crossref.org/works?query.bibliographic=" + quote(q)
            + f"&rows={rows}&select={select}")


def arxiv_url(q, n=15, scheme="https"):
    return f"{scheme}://export.arxiv.org/api/query?search_query=" + quote("all:" + q) + f"&max_results={n}"


def oa_url(q):
    return ("https://api.openalex.org/works?search=" + quote(q)
            + "&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25")


def main():
    r2 = json.loads(R2_JSON.read_text(encoding="utf-8"))
    r3 = json.loads(R3_JSON.read_text(encoding="utf-8"))
    r1_counts = {}
    txt = R1_MD.read_text(encoding="utf-8")
    for sec in re.split(r"\n## ", txt)[1:]:
        head = sec.splitlines()[0]
        m = re.search(r"`([^`]+)`", head)
        src = "Crossref" if head.startswith("Crossref") else "arXiv"
        n = len(re.findall(r"^\s*\d+\. \[", sec, re.M))
        r1_counts[(src, m.group(1))] = n

    rows = []
    urls = []
    idx = 0
    # Round 1
    for q in R1_CROSSREF:
        idx += 1
        rid = f"R1-CR-{idx:02d}"
        rows.append((rid, "1 (6 Dec 2026)", "Crossref REST API", q,
                     "query.bibliographic; rows=20; no date filter; select=" + CR_SELECT_R1,
                     r1_counts.get(("Crossref", q), 20)))
        urls.append((rid, cr_url(q, CR_SELECT_R1)))
    idx = 0
    for q in R1_ARXIV:
        idx += 1
        rid = f"R1-AX-{idx:02d}"
        rows.append((rid, "1 (6 Dec 2026)", "arXiv API", q,
                     "search_query=all:\"<query>\"; max_results=15; no date filter",
                     r1_counts.get(("arXiv", q), 15)))
        urls.append((rid, arxiv_url(q, scheme="http")))
    # Round 2
    idx = 0
    for q in r2["crossref"]:
        idx += 1
        rid = f"R2-CR-{idx:02d}"
        rows.append((rid, "2 (13 Dec 2026)", "Crossref REST API", q,
                     "query.bibliographic; rows=20; no date filter; select=" + CR_SELECT_R2,
                     len(r2["crossref"][q])))
        urls.append((rid, cr_url(q, CR_SELECT_R2)))
    idx = 0
    for q in r2["arxiv"]:
        idx += 1
        rid = f"R2-AX-{idx:02d}"
        rows.append((rid, "2 (13 Dec 2026)", "arXiv API", q,
                     "search_query=all:\"<query>\"; max_results=15; no date filter",
                     len(r2["arxiv"][q])))
        urls.append((rid, arxiv_url(q)))
    # Round 3
    idx = 0
    for q in r3["crossref_ko"]:
        idx += 1
        rid = f"R3-CR-{idx:02d}"
        rows.append((rid, "3 (13 Dec 2026)", "Crossref REST API (Korean)", q,
                     "query.bibliographic; rows=20; no date filter; select=" + CR_SELECT_R2,
                     len(r3["crossref_ko"][q])))
        urls.append((rid, cr_url(q, CR_SELECT_R2)))
    idx = 0
    for q in R3_OPENALEX_ALL:
        idx += 1
        rid = f"R3-OA-{idx:02d}"
        failed = q in r3.get("failed_queries_3b", [])
        n = "0 (HTTP 504; 3 retries)" if failed else len(r3["openalex_kr"].get(q, []))
        rows.append((rid, "3 (13 Dec 2026)", "OpenAlex API", q,
                     "search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25",
                     n))
        urls.append((rid, oa_url(q)))

    out = []
    out.append("### S12.1 Databases, interfaces, field tags and search dates\n")
    out.append("All searches were executed programmatically on the dates shown. Crossref was queried "
               "through its REST API with the bibliographic-relevance parameter `query.bibliographic` "
               "(no subject filter and no date filter, because relevance ranking already bounds the "
               "screened population to the top 20 records per query). arXiv was queried through its API "
               "with the `all:` field tag (all metadata fields) and the top 15 records per query. OpenAlex "
               "was queried with `search` and the filter `institutions.country_code:KR,publication_year:2015-2026`, "
               "top 25 records per query. A descriptive User-Agent identifying the review was sent with each "
               "request. Because Crossref relevance counts rest on lexical matching, the screening population "
               "was restricted to the top records per query, as stated in the Limitations.\n")
    out.append("| Round | Date (exact) | Interface | Field tag / filter | Records screened per query |\n|---|---|---|---|---|\n"
               "| 1 | 6 December 2026 | Crossref REST API; arXiv API | Crossref `query.bibliographic`; arXiv `search_query=all:` | Crossref 20; arXiv 15 |\n"
               "| 2 | 13 December 2026 | Crossref REST API; arXiv API | Crossref `query.bibliographic`; arXiv `search_query=all:` | Crossref 20; arXiv 15 |\n"
               "| 3 | 13 December 2026 | Crossref REST API (Korean queries); OpenAlex API | Crossref `query.bibliographic`; OpenAlex `search` + `filter=institutions.country_code:KR,publication_year:2015-2026` | Crossref 20; OpenAlex 25 |\n")
    out.append("\n### S12.2 All queries (Table S11)\n")
    out.append(":::table\nid: s11\ncaption: Search strategies, rounds 1–3: interface, exact query string, parameters, records screened and date.\n"
               "widths: 1.3, 1.7, 2.1, 4.6, 4.3, 1.3\nsize: 6.9\n"
               "note: Query strings are reproduced exactly as issued; spelling, capitalisation and punctuation are unchanged. Records screened is the number of top-ranked records retained per query (Crossref 20, arXiv 15, OpenAlex 25). R3-OA-01 and R3-OA-02 failed with HTTP 504 after three retries and were not screened.\n"
               "| ID | Round (date) | Interface | Exact query string | Field tag / parameters | Records screened |\n"
               "| --- | --- | --- | --- | --- | --- |\n")
    for rid, rnd, src, q, params, n in rows:
        out.append(f"| {rid} | {rnd} | {src} | {q} | {params} | {n} |\n")
    out.append(":::\n")
    out.append("\n### S12.3 Copy-paste executable search requests (Table S12)\n")
    out.append("Each line below is the complete request sent for the corresponding query ID in Table S11 and "
               "can be pasted into any HTTP client (for example `curl`). Percent-encoding follows Python's "
               "`urllib.parse.quote` (UTF-8). Searches were run on the dates in Table S11.\n")
    out.append(":::table\nid: s12\ncaption: Complete request URLs for all queries in Table S11 (copy-paste executable).\n"
               "widths: 1.4, 15.0\nsize: 6.5\n"
               "note: Prefix any line with `curl -s \"` and suffix with `\"` to execute it. Round-1 arXiv requests use http and round-2 requests use https, exactly as executed.\n"
               "| ID | Request URL |\n| --- | --- |\n")
    for rid, u in urls:
        out.append(f"| {rid} | `{u}` |\n")
    out.append(":::\n")
    (HERE / "search_appendix.md").write_text("".join(out), encoding="utf-8")
    print(f"wrote search_appendix.md: {len(rows)} queries, {len(urls)} URLs")


if __name__ == "__main__":
    main()
