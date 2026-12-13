"""
V_IT_02 보완 E2(사후, 사전 고정 아님): 청구 비용·PPV의 사례 단위 부트스트랩 95% 구간. 모델 호출 없음.
  python -X utf8 paper/eval/review/it01/explore_it02_boot.py   # results/explore_v2_boot.{md,json}
단위: heldout+heldout2 청구 408건. 층(소액·고액·복잡 × 정답)별로 복원 추출, B=2000, seed 20261213.
지표: ΔL(w) = L(방식) − L(R0+), L(w) = w×놓침 + 헛경보(음수면 방식이 더 낮은 비용), 놓침·헛경보 차이, 이상 비율 5%에서의 PPV.
"""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_it01 as A   # noqa
import explore_it01 as X   # noqa
B, SEED, WS = 2000, 20261213, [1, 3, 5, 10, 20]
MODELS = X.MODELS

def main():
    W = A.load_world()
    rows = []  # (stratum, gold, {policy: pred})
    for s in X.SETS:
        P = X.policies(W, s)
        for b in W[s]["ids"]:
            c = W[s]["case"][b]
            if c["type"] != "claim":
                continue
            rows.append((X.stratum(c), W[s]["gold"][b], {k: v[b] for k, v in P.items() if b in v}))
    pols = ["ML-TF"] + [f"{m}|{k}" for m in MODELS for k in ("C1", "K1", "K2", "MIX")]
    strata = {}
    for i, r in enumerate(rows):
        strata.setdefault((r[0], r[1]), []).append(i)

    def stats(idx, p):
        fn = fp = tp = pos = neg = 0
        for i in idx:
            g, pr = rows[i][1], rows[i][2].get(p)
            inv = pr == "investigate"
            if g == "investigate":
                pos += 1; tp += inv; fn += (not inv)
            else:
                neg += 1; fp += inv
        return fn, fp, tp, pos, neg

    def ppv(tp, pos, fp, neg, q=0.05):
        s, f = tp / pos, fp / neg
        return 100 * s * q / (s * q + f * (1 - q)) if s * q + f * (1 - q) > 0 else float("nan")

    full = list(range(len(rows)))
    rng = random.Random(SEED)
    boots = []
    for _ in range(B):
        idx = [i for k, v in strata.items() for i in (rng.choice(v) for _ in v)]
        boots.append(idx)
    pct = lambda xs: (round(sorted(xs)[int(0.025 * len(xs))], 1), round(sorted(xs)[int(0.975 * len(xs)) - 1], 1))
    out = {"note": __doc__.strip(), "n": len(rows), "B": B, "seed": SEED, "results": {}}
    r0 = {"full": stats(full, "R0+"), "boot": [stats(ix, "R0+") for ix in boots]}
    for p in ["R0+"] + pols:
        f0 = stats(full, p)
        bs = [stats(ix, p) for ix in boots]
        res = {"fn": f0[0], "fp": f0[1], "ppv5": round(ppv(f0[2], f0[3], f0[1], f0[4]), 1),
               "ppv5_ci": pct([ppv(b[2], b[3], b[1], b[4]) for b in bs])}
        if p != "R0+":
            res["dfn"] = f0[0] - r0["full"][0]; res["dfp"] = f0[1] - r0["full"][1]
            res["dfn_ci"] = pct([b[0] - c[0] for b, c in zip(bs, r0["boot"])])
            res["dfp_ci"] = pct([b[1] - c[1] for b, c in zip(bs, r0["boot"])])
            res["dL"] = {}
            for w in WS:
                d0 = (w * f0[0] + f0[1]) - (w * r0["full"][0] + r0["full"][1])
                ds = [(w * b[0] + b[1]) - (w * c[0] + c[1]) for b, c in zip(bs, r0["boot"])]
                lo, hi = pct(ds)
                res["dL"][w] = {"d": d0, "ci": [lo, hi], "sig": "낮음" if hi < 0 else ("높음" if lo > 0 else "차이 불확실")}
        out["results"][p] = res
    (HERE / "results" / "explore_v2_boot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# V_IT_02 보완 E2: 청구 비용·PPV 부트스트랩 95% 구간 (사후)", "", __doc__.strip(), "",
         "ΔL(w) < 0 이고 구간 상한도 0보다 작으면 R0+보다 낮은 비용이 구간 수준에서도 확인된 것이다.", "",
         "| 방식 | 놓침 차이 [CI] | 헛경보 차이 [CI] | " + " | ".join(f"ΔL(w={w}) [CI]" for w in WS) + " | PPV(5%) [CI] |",
         "|---|---|---|" + "---|" * len(WS) + "---|"]
    for p, v in out["results"].items():
        if p == "R0+":
            L.append(f"| R0+ | 기준 ({v['fn']}) | 기준 ({v['fp']}) | " + " | ".join("기준" for _ in WS) + f" | {v['ppv5']} {list(v['ppv5_ci'])} |"); continue
        L.append(f"| {p} | {v['dfn']:+d} {list(v['dfn_ci'])} | {v['dfp']:+d} {list(v['dfp_ci'])} | " +
                 " | ".join(f"{v['dL'][w]['d']:+d} {v['dL'][w]['ci']}" for w in WS) + f" | {v['ppv5']} {list(v['ppv5_ci'])} |")
    (HERE / "results" / "explore_v2_boot.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))

if __name__ == "__main__":
    main()
