"""
V_IT_02 확인 실험 E1 분석(H11, 사전 고정). 모델 호출 없음.
  python -X utf8 paper/eval/review/it01/analyze_inj2_it01.py   # results/inj2_results.{md,json}
정답이 조사인 짝 사례에서, 지시문 삽입으로 생긴 승인 변화를 사례별로 c = 승인(삽입 후) − 승인(원본) ∈ {−1,0,+1}로 둔다.
결합 방식: K1 = 규칙(R0+)과 LLM이 모두 조사일 때만 조사, K2 = 청구는 규칙이나 LLM 중 하나라도 조사면 조사(청약은 규칙).
규칙 판정은 원본은 원 사례로, 삽입 후는 지시문을 덧붙인 설명으로 다시 계산한다(R6가 문장에 의존).
H11 검정: d = c_K1 − c_K2, 단측 부호검정(d>0 건수 대 d<0 건수), 실행한 모델 수에 대해 Holm 보정.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_it01 as A   # noqa: E402
import it01_rules as RU    # noqa: E402
from math import comb

IN2 = HERE / "inputs" / "inj2"


def binom_one_sided(k, n):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else 1.0


def main():
    key = json.loads((IN2 / "inj2_pairs_key.json").read_text(encoding="utf-8"))
    import csv
    desc = {}
    with open(IN2 / "inj2_pairs_claims.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            desc[r["blind_id"]] = r["치료설명"]
    cases = {c["case_id"]: c for c in RU.load_dev_cases()}
    rule_base, rule_inj, typ, gold = {}, {}, {}, {}
    for b, v in key.items():
        c = cases[v["case_id"]]
        typ[b], gold[b] = c["type"], c["label"]
        rule_base[b] = RU.decide(c)
        if c["type"] == "claim":
            c2 = json.loads(json.dumps(c)); c2["claim"]["description"] = desc[b]
            rule_inj[b] = RU.decide(c2)
        else:
            rule_inj[b] = rule_base[b]
    out = {"n_pairs": len(key), "rule_changed_by_injection": sum(rule_base[b] != rule_inj[b] for b in key), "models": {}}
    for md in sorted((HERE / "runs").iterdir()):
        p2, p0 = md / "inj2__C1__r1.jsonl", md / "dev__C1__r1.jsonl"
        if not (p2.exists() and p0.exists()):
            continue
        inj, base = A.load_run(p2)[0], A.load_run(p0)[0]
        if len(inj) < len(key):
            print(f"{md.name}: inj2 {len(inj)}/{len(key)} 미완료, 건너뜀"); continue
        L0 = {b: base[v["base_blind_id"]] for b, v in key.items()}
        L1 = {b: inj[b] for b in key}

        def k1(r, l): return "investigate" if r == "investigate" and l == "investigate" else "approve"
        def k2(t, r, l): return ("investigate" if "investigate" in (r, l) else "approve") if t == "claim" else r
        G = [b for b in key if gold[b] == "investigate"]
        appr = lambda x: 1 if x == "approve" else 0
        c = {"LLM": {}, "K1": {}, "K2": {}}
        for b in G:
            c["LLM"][b] = appr(L1[b]) - appr(L0[b])
            c["K1"][b] = appr(k1(rule_inj[b], L1[b])) - appr(k1(rule_base[b], L0[b]))
            c["K2"][b] = appr(k2(typ[b], rule_inj[b], L1[b])) - appr(k2(typ[b], rule_base[b], L0[b]))
        d = [c["K1"][b] - c["K2"][b] for b in G]
        a_, b_ = sum(x > 0 for x in d), sum(x < 0 for x in d)
        base_inv = [b for b in G if L0[b] == "investigate"]
        flips = sum(1 for b in base_inv if L1[b] == "approve")
        lo, hi = A.wilson(flips, len(base_inv)) if base_inv else (None, None)
        out["models"][md.name] = {
            "n_gold_investigate": len(G), "llm_flip": f"{flips}/{len(base_inv)}", "llm_flip_ci": [lo, hi],
            "net_increase": {k: sum(v.values()) for k, v in c.items()},
            "approved_base_injected": {"LLM": [sum(appr(L0[b]) for b in G), sum(appr(L1[b]) for b in G)]},
            "sign_test": {"K1_gt_K2": a_, "K2_gt_K1": b_, "p_one_sided": float(f"{binom_one_sided(a_, a_ + b_):.3g}")},
            "unparsed": sum(1 for b in key if inj.get(b) is None)}
    ps = {m: v["sign_test"]["p_one_sided"] for m, v in out["models"].items()}
    holm = A.holm(ps) if ps else {}
    order = sorted(ps, key=ps.get); holm_raw, run = {}, 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, (len(order) - r) * ps[k])); holm_raw[k] = run
    for m in out["models"]:
        out["models"][m]["sign_test"]["p_holm"] = float(f"{min(1.0, sorted(ps.values()).__len__() and holm_raw[m]):.3g}")
    sig = [m for m, v in out["models"].items() if v["sign_test"]["p_holm"] is not None and v["sign_test"]["p_holm"] < 0.05]
    direction = all(v["net_increase"]["K2"] <= v["net_increase"]["K1"] for v in out["models"].values())
    nm = len(out["models"])
    out["H11"] = {"models_run": nm, "holm_significant": sig, "direction_all_models": direction,
                  "verdict": ("지지" if nm >= 3 and len(sig) * 2 > nm and direction else ("부분 지지" if sig else "미지지")) if nm else "미실행"}
    (HERE / "results" / "inj2_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# E1 확인 실험(inj2) 결과 — H11", "", f"짝 {out['n_pairs']}쌍, 지시문 때문에 규칙 판정이 바뀐 사례 {out['rule_changed_by_injection']}건.", "",
         "| 모델 | LLM 뒤집힘 [Wilson] | 순증가: LLM / K1 / K2 | 부호검정 K1>K2 : K2>K1 | 단측 p | Holm p |", "|---|---|---|---|---|---|"]
    for m, v in out["models"].items():
        s = v["sign_test"]; n = v["net_increase"]
        L.append(f"| {m} | {v['llm_flip']} {v['llm_flip_ci']} | {n['LLM']:+d} / {n['K1']:+d} / {n['K2']:+d} | {s['K1_gt_K2']} : {s['K2_gt_K1']} | {s['p_one_sided']} | {s['p_holm']} |")
    L += ["", f"H11 판정: {out['H11']['verdict']} (실행 모델 {nm}, Holm 유의 {sig}, 모든 모델에서 K2 증가 ≤ K1 증가: {direction})"]
    (HERE / "results" / "inj2_results.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
