"""S2 독립 2차 코딩 일치도. 모델 호출 없음.
  python3 score_second_coding.py   (coding_s2/results/*.json 을 읽음)
출력: results/s2_agreement.{md,json}
- 코더별: 1차 코딩과의 축별 일치율, Cohen's kappa(축별, 6축 합산)
- 코더 3인 이상: 2차 코더 간 Fleiss' kappa(축 합산)
- 불일치 목록(합의 회의 자료). n=9로 작아 축별 kappa는 불안정하므로 6축 합산(54판정)을 주 지표로 보고한다."""
import json, pathlib, collections
HERE = pathlib.Path(__file__).resolve().parent
S2 = HERE / "coding_s2"
AX = ["rule", "multi", "err", "deploy", "adv", "human"]
key = json.loads((S2 / "sample_key.json").read_text(encoding="utf-8"))
prim = {r["no"]: r for r in json.loads((HERE / "results/sysreview_it02_coding.json").read_text(encoding="utf-8"))["rows"]}
sheet_id = json.loads((S2 / "sample.json").read_text(encoding="utf-8"))
def kappa(a, b):
    n = len(a)
    if not n: return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / n / n
    return 1.0 if pe == 1 else round((po - pe) / (1 - pe), 3)
def fleiss(table):   # table: list of item -> list of labels from raters
    cats = sorted({l for row in table for l in row}); n = len(table[0]); N = len(table)
    P = [(sum(row.count(c) ** 2 for c in cats) - n) / (n * (n - 1)) for row in table]
    p = [sum(row.count(c) for row in table) / (N * n) for c in cats]
    Pb, Pe = sum(P) / N, sum(x * x for x in p)
    return 1.0 if Pe == 1 else round((Pb - Pe) / (1 - Pe), 3)
files = sorted((S2 / "results").glob("*.json")) if (S2 / "results").exists() else []
coders = []
for f in files:
    j = json.loads(f.read_text(encoding="utf-8"))
    if j.get("kind") != "s2_second_coding": continue
    coders.append(j)
rep = {"n_items": len(key), "coders": {}, "disagreements": []}
lines = ["# 문헌 코딩 독립 2차 검토 일치도", "", f"표본 {len(key)}편 × 6축. 1차 코딩은 results/sysreview_it02_coding.json.", ""]
if not coders:
    lines.append("아직 제출된 2차 코딩 파일이 없다(coding_s2/results/에 second_coding_*.json을 넣고 다시 실행).")
for j in coders:
    name = j.get("coder") or "?"
    miss = [(sid, a) for sid in key for a in AX if not (j["answers"].get(sid) or {}).get(a)]
    per = {}; allp, alls = [], []
    for a in AX:
        p = [prim[key[sid]][a] for sid in key]; s = [(j["answers"].get(sid) or {}).get(a, "") for sid in key]
        per[a] = {"agree": f"{sum(x == y for x, y in zip(p, s))}/{len(p)}", "kappa": kappa(p, s)}
        allp += p; alls += s
        for sid, x, y in zip(key, p, s):
            if x != y: rep["disagreements"].append({"coder": name, "sid": sid, "ref": key[sid], "axis": a, "primary": x, "second": y,
                                                    "memo": (j["answers"].get(sid) or {}).get("memo", "")})
    rep["coders"][name] = {"axes": per, "pooled_agree": f"{sum(x == y for x, y in zip(allp, alls))}/{len(allp)}",
                           "pooled_kappa": kappa(allp, alls), "missing": len(miss), "independent": j.get("independent"),
                           "machine_translation": j.get("machine_translation"), "dataset_id": j.get("dataset_id")}
    lines += [f"## {name}", "", f"독립 판정 확인 {j.get('independent')}, 번역기 사용 {j.get('machine_translation')}, 빈 칸 {len(miss)}", "",
              "| 축 | 일치 | Cohen κ |", "|---|---|---|"] + [f"| {a} | {per[a]['agree']} | {per[a]['kappa']} |" for a in AX] + \
             [f"| 6축 합산 | {rep['coders'][name]['pooled_agree']} | {rep['coders'][name]['pooled_kappa']} |", ""]
if len(coders) >= 2:
    table = [[(c["answers"].get(sid) or {}).get(a, "") for c in coders] for sid in key for a in AX]
    rep["fleiss_second_coders"] = fleiss(table)
    lines += [f"2차 코더 {len(coders)}인 간 Fleiss κ(6축 합산): {rep['fleiss_second_coders']}", ""]
if rep["disagreements"]:
    lines += ["## 불일치 목록(합의 회의용)", "", "| 코더 | 시트 | 문헌 | 축 | 1차 | 2차 | 메모 |", "|---|---|---|---|---|---|---|"] + \
             [f"| {d['coder']} | {d['sid']} | [{d['ref']}] | {d['axis']} | {d['primary']} | {d['second']} | {d['memo']} |" for d in rep["disagreements"]]
(HERE / "results/s2_agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
(HERE / "results/s2_agreement.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(lines[:40]))
