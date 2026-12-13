"""문헌 코딩 독립 2차 검토(S2) 표본 추출. 모델 호출 없음.
  python3 make_second_coding_kit.py   → coding_s2/sample.json
표본: 초록이 있는 실증 연구에서 군별 층화 무작위(seed 20261213). 리뷰(F군)는 코딩 축이 적용되지 않아 제외,
[13]은 1차 코딩이 전문 기준이라 초록만 보는 2차 코딩과 조건이 달라 제외. 연습 2편은 본 표본과 겹치지 않게 별도 추출."""
import json, random, re, pathlib
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "coding_s2"; OUT.mkdir(exist_ok=True)
SEED = 20261213
ALLOC = {"A": 1, "B": 2, "C": 1, "D": 2, "E": 2, "G": 1}      # 본 표본 9편
PRACTICE = {"B": 1, "D": 1}                                    # 연습 2편
cod = json.loads((HERE / "results/sysreview_it02_coding.json").read_text(encoding="utf-8"))
meta = {k.lower(): v for k, v in json.loads((HERE / "results/sysreview_it02_meta.json").read_text(encoding="utf-8")).items()}
src = (HERE / "../../../draft/build_it03.js").read_text(encoding="utf-8")
refs = dict((int(n), t) for n, t in re.findall(r"'\[(\d+)\] (.*?)',\n", src[src.index("const REFS"):]))
def info(n):
    t = refs[n]; m = re.search(r"doi\.org/(\S+)", t) or re.search(r"arxiv\.org/abs/(\S+)", t)
    key = m.group(1).rstrip(".").lower() if m else None
    v = meta.get(key, {}) if key else {}
    ab = (v.get("abstract") or v.get("s2_abstract") or "").strip()
    ab = re.sub(r"<[^>]+>", "", ab).lstrip(": ").strip()
    url = re.search(r"https?://\S+", t).group(0).rstrip(".")
    return dict(no=n, citation=t.replace("\\'", "'"), url=url, abstract=ab)
rows = {r["no"]: r for r in cod["rows"]}
pool = {}
for n, r in rows.items():
    if r["group"] == "F" or n == 13: continue
    i = info(n)
    if i["abstract"]: pool.setdefault(r["group"], []).append(n)
rng = random.Random(SEED)
sample, practice = [], []
for g in sorted(pool):
    ns = sorted(pool[g]); rng.shuffle(ns)
    sample += ns[:ALLOC[g]]
    practice += ns[ALLOC[g]:ALLOC[g] + PRACTICE.get(g, 0)]
order = sample[:]; rng.shuffle(order)
items = [dict(sid=f"S{k+1:02d}", **info(n)) for k, n in enumerate(order)]
prac = [dict(sid=f"P{k+1}", **info(n), primary={a: rows[n][a] for a in ["rule","multi","err","deploy","adv","human"]}) for k, n in enumerate(practice)]
key = {it["sid"]: it["no"] for it in items}
(OUT / "sample.json").write_text(json.dumps(dict(seed=SEED, alloc=ALLOC, pool_sizes={g: len(v) for g, v in pool.items()},
    items=items, practice=prac), ensure_ascii=False, indent=1), encoding="utf-8")
(OUT / "sample_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print("pool", {g: len(v) for g, v in pool.items()}, "sample", sorted(sample), "practice", practice)
