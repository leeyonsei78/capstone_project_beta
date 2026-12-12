"""
V_IT_02 체계적 문헌고찰 검색 재현 스크립트 (2026-12-13).

v7 검색(sysreview_search.py, 2026-12-06)의 질의 7개를 그대로 다시 실행하고, 이번 논문의 연구 질문
(폐쇄망 로컬 LLM, 규칙 기준선 대비, 프롬프트 인젝션)에 맞춘 질의를 추가한다. Crossref REST API와
arXiv API를 질의별 1회 호출하고, 상위 결과(Crossref 20건, arXiv 15건)를 선별 모집단으로 저장한다.

  python -X utf8 paper/eval/review/it01/sysreview_it02.py
  -> results/sysreview_it02_search.json, results/sysreview_it02_search.md
"""
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
UA = "capstone-it02-sysreview/1.0 (mailto:privat@naver.com)"

CROSSREF_Q = [
    # v7과 같은 질의(Q1~Q7)
    "insurance claim adjudication large language model",
    "insurance underwriting machine learning",
    "health insurance fraud detection rule-based machine learning",
    "dental insurance claim utilization review",
    "insurance claims automation systematic literature review",
    "explainable artificial intelligence insurance",
    "human-in-the-loop deferral expert decision support",
    # V_IT_02 추가 질의(Q8~Q12)
    "insurance fraud detection large language model",
    "on-premise local large language model financial services privacy",
    "prompt injection large language model integrated application",
    "large language model compared with rule-based baseline classification",
    "insurance underwriting large language model agent",
]
ARXIV_Q = [
    "insurance claims large language model",
    "insurance underwriting agent large language model",
    "prompt injection defense LLM agents",
    "local open-weight LLM deployment privacy enterprise",
]


def get(url):
    req = Request(url, headers={"User-Agent": UA})
    for i in range(3):
        try:
            with urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 * (i + 1))
    raise err


def crossref(q, rows=20):
    url = ("https://api.crossref.org/works?query.bibliographic=" + quote(q)
           + f"&rows={rows}&select=DOI,title,container-title,issued,type,abstract")
    msg = json.loads(get(url))["message"]
    out = []
    for it in msg.get("items", []):
        out.append(dict(src="crossref", doi=it.get("DOI"), title=(it.get("title") or [""])[0],
                        venue=(it.get("container-title") or [""])[0], type=it.get("type"),
                        year=(it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                        abstract=re.sub(r"<[^>]+>", " ", it.get("abstract") or "")[:1500]))
    return out


def arxiv(q, n=15):
    s = get("https://export.arxiv.org/api/query?search_query=" + quote("all:" + q) + f"&max_results={n}")
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", s, re.S):
        g = lambda tag: (re.search(fr"<{tag}>(.*?)</{tag}>", e, re.S) or [None, ""])[1]  # noqa: E731
        out.append(dict(src="arxiv", url=g("id").strip(), title=" ".join(g("title").split()),
                        year=g("published")[:4], abstract=" ".join(g("summary").split())[:1500]))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = {"date": "2026-12-13", "crossref": {}, "arxiv": {}}
    for q in CROSSREF_Q:
        res["crossref"][q] = crossref(q)
        time.sleep(1)
    for q in ARXIV_Q:
        res["arxiv"][q] = arxiv(q)
        time.sleep(3)
    OUT.mkdir(exist_ok=True)
    (OUT / "sysreview_it02_search.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# V_IT_02 체계적 문헌고찰 검색 로그 (2026-12-13)", "",
         "Crossref REST API(서지 관련도)와 arXiv API를 질의별 1회 호출했다. 아래 목록(질의별 상위 결과)이 선별 모집단 전부다.", ""]
    n = 0
    for src in ("crossref", "arxiv"):
        for q, items in res[src].items():
            L += [f"## {src} — `{q}` ({len(items)}건)", ""]
            for i, it in enumerate(items, 1):
                n += 1
                ident = it.get("doi") or it.get("url")
                L.append(f"{i}. [{it.get('year')}] {it['title']} — {it.get('venue', '')} — {ident}")
            L.append("")
    L.insert(3, f"선별 모집단 합계: {n}건(질의 간 중복 포함).")
    (OUT / "sysreview_it02_search.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(n)


if __name__ == "__main__":
    main()
