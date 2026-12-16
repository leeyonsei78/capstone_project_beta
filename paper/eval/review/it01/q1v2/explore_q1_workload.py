"""
V_IT_01 Q1 추가 실험 3) 업무량·비용 시나리오 분석 (사후 탐색, 모델 호출 없음).

  python -X utf8 paper/eval/review/it01/q1v2/explore_q1_workload.py
  -> paper/eval/review/it01/results/explore_q1_workload.{md,json}

v1 원자료(runs/)만 사용한다. heldout+heldout2 합산 감지율·오탐률(explore_v1과 같은 정의)에
이상 비율 1~10%, 소액 비중 60/80/90%, 누수 비용 대 검토 비용 비율 w를 바꿔 1,000건당
  검토 건수 R, 놓친 이상 건 M, 총비용 C = R + w*M
을 계산한다. 청구(small/other 구분)와 청약을 분리한다. 파레토는 (R, M) 최소화 기준이며,
w별 비용 최적 정책도 따로 낸다. 새 모델 호출은 없고, 결과를 본 뒤 계산한 사후 분석이므로 "탐색"으로 표시한다.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q1v2_common as C  # noqa: E402
import analyze_it01 as A  # noqa: E402
import explore_it01 as EX  # noqa: E402

OUT = C.V1_RESULTS
MODELS = ["gemma4-12b", "gemma4-26b", "qwen2.5-32b", "qwen2.5-14b", "llama3.1-8b"]
PREV = [0.01, 0.03, 0.05, 0.10]
SMALL = [0.6, 0.8, 0.9]
W = [1, 3, 5, 10, 20, 50]
N = 1000


def policy_names():
    base = ["R0+", "ML-T", "ML-TF"]
    claims = base + [f"{m}|{p}" for m in MODELS for p in ("K1", "K2", "K3", "MIX")]
    apps = base + [f"{m}|{p}" for m in MODELS for p in ("K1", "K2", "K3", "MIX", "C1", "APPS_OR")]
    return claims, apps


def claim_rates(r):
    small = r["claims_small"]
    other = {k: r["claims_large"][k] + r["claims_complex"][k] for k in ("pos", "neg", "tp", "fp")}
    return small, {"sens": other["tp"] / other["pos"], "fpr": other["fp"] / other["neg"]}


def claim_scenario(rates, name, small_share, prev):
    if name == "전건 검토":
        return {"review": float(N), "miss": 0.0, "miss_small": 0.0, "miss_other": 0.0}
    small, other = claim_rates(rates[name])
    ns, no = N * small_share, N * (1 - small_share)
    rs = ns * (prev * small["sens"] + (1 - prev) * small["fpr"])
    ro = no * (prev * other["sens"] + (1 - prev) * other["fpr"])
    ms = ns * prev * (1 - small["sens"])
    mo = no * prev * (1 - other["sens"])
    return {"review": round(rs + ro, 1), "miss": round(ms + mo, 2),
            "miss_small": round(ms, 2), "miss_other": round(mo, 2)}


def app_scenario(rates, name, prev):
    if name == "전건 검토":
        return {"review": float(N), "miss": 0.0}
    r = rates[name]["apps"]
    R = N * (prev * r["sens"] + (1 - prev) * r["fpr"])
    M = N * prev * (1 - r["sens"])
    return {"review": round(R, 1), "miss": round(M, 2)}


def pareto(points):
    """points: {name: (review, miss)} -> 최소화 기준 비지배 정책 목록(같은 점은 이름 묶음)."""
    names = list(points)
    front = []
    for a in names:
        ra, ma = points[a]
        dom = False
        for b in names:
            if b == a:
                continue
            rb, mb = points[b]
            if rb <= ra and mb <= ma and (rb < ra or mb < ma):
                dom = True
                break
        if not dom:
            front.append(a)
    return sorted(front, key=lambda x: (points[x][0], points[x][1], x))


def cost_optimal(scen_policies, w):
    costs = {n: round(v["review"] + w * v["miss"], 1) for n, v in scen_policies.items()}
    best = min(costs.values())
    return {"cost": best, "policies": sorted([n for n, c in costs.items() if abs(c - best) < 1e-9])}


def main():
    Wd = A.load_world()
    rates = EX.e1(Wd)
    cl_names, app_names = policy_names()

    out = {
        "note": "탐색(사후). v1 원자료만 사용, 모델 호출 없음. heldout+heldout2 합산 비율. 사전 고정 가설 판정에 쓰지 않는다.",
        "definitions": {
            "N": N, "prevalence_grid": PREV, "small_share_grid": SMALL, "leak_to_review_cost_ratio_w": W,
            "cost": "C = 검토 건수 R + w × 놓친 이상 건 M (검토 1건 비용=1, 놓친 이상 1건 비용=w)",
            "claims": "소액/그 외(고액+복잡 합산)에 같은 이상 비율을 가정. 소액 비중 s로 가중.",
            "apps": "청약 90건의 감지율·오탐률(heldout+heldout2 합산)에 이상 비율만 적용.",
            "pareto": "(검토 건수 R, 놓친 이상 건 M) 둘 다 최소화하는 비지배 정책.",
        },
        "rates_used": {},
        "claims": {"by_scenario": {}},
        "apps": {"by_scenario": {}},
    }
    for n in cl_names:
        if n in rates:
            small, other = claim_rates(rates[n])
            out["rates_used"].setdefault(n, {})["claims"] = {
                "small": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in small.items() if k in ("sens", "fpr")},
                "other": {k: round(v, 4) for k, v in other.items()},
            }
    for n in app_names:
        if n in rates:
            r = rates[n]["apps"]
            out["rates_used"].setdefault(n, {})["apps"] = {"sens": round(r["sens"], 4), "fpr": round(r["fpr"], 4)}

    # ── 청구 ──────────────────────────────────────────────────────────────────
    for ss in SMALL:
        for pv in PREV:
            key = f"s{int(ss * 100)}_p{int(pv * 100)}"
            pol = {}
            for n in cl_names:
                if n not in rates:
                    continue
                pol[n] = claim_scenario(rates, n, ss, pv)
            pts = {n: (v["review"], v["miss"]) for n, v in pol.items()}
            front = pareto(pts)
            opt = {str(w): cost_optimal(pol, w) for w in W}
            out["claims"]["by_scenario"][key] = {"policies": pol, "pareto": front, "cost_optimal": opt}

    # ── 청약 ──────────────────────────────────────────────────────────────────
    for pv in PREV:
        key = f"p{int(pv * 100)}"
        pol = {}
        for n in app_names:
            if n in rates:
                pol[n] = app_scenario(rates, n, pv)
        pts = {n: (v["review"], v["miss"]) for n, v in pol.items()}
        out["apps"]["by_scenario"][key] = {"policies": pol, "pareto": pareto(pts),
                                           "cost_optimal": {str(w): cost_optimal(pol, w) for w in W}}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "explore_q1_workload.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    # ── 요약 md ───────────────────────────────────────────────────────────────
    L = ["# V_IT_01 Q1 추가 실험 3) 업무량·비용 시나리오 분석 (탐색, 사후)", "",
         "모델 호출 없이 v1 원자료(heldout+heldout2 합산)로 계산했다. 사전 고정 가설 판정에는 쓰지 않는다.", "",
         "- N = 1,000건, 이상 비율 " + "/".join(f"{int(p*100)}%" for p in PREV) +
         ", 소액 비중 " + "/".join(f"{int(s*100)}%" for s in SMALL) + ", 비용 비율 w = " + "/".join(map(str, W)),
         "- C = 검토 건수 R + w × 놓친 이상 건 M (검토 1건 비용 = 1, 놓친 이상 1건 비용 = w)",
         "- 청구: 소액과 그 외(고액+복잡)에 같은 이상 비율을 가정. 청약: 이상 비율만 적용.",
         "", "## 감지율·오탐률 (사용한 값, heldout+heldout2 합산)", "",
         "| 방식 | 청구 소액 감지율 | 청구 소액 오탐률 | 청구 그 외 감지율 | 청구 그 외 오탐률 | 청약 감지율 | 청약 오탐률 |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    def pct(x): return "—" if x is None else f"{100*x:.1f}"
    alln = cl_names + [n for n in app_names if n not in cl_names]
    for n in alln:
        d = out["rates_used"].get(n, {})
        c, a = d.get("claims", {}), d.get("apps", {})
        L.append(f"| {n.replace('|', ' / ')} | {pct(c.get('small',{}).get('sens'))} | {pct(c.get('small',{}).get('fpr'))} | "
                 f"{pct(c.get('other',{}).get('sens'))} | {pct(c.get('other',{}).get('fpr'))} | "
                 f"{pct(a.get('sens'))} | {pct(a.get('fpr'))} |")

    def dn(n):
        return n.replace("|", " / ")

    def table(scen, names, wcols=(1, 5, 10, 20)):
        L2 = ["| 방식 | 검토 R | 놓침 M | " + " | ".join(f"C(w={w})" for w in wcols) + " |",
              "|---|---:|---:|---:|---:|---:|---|"]
        for n in names:
            if n not in scen:
                continue
            v = scen[n]
            costs = " | ".join(f"{v['review'] + w * v['miss']:.1f}" for w in wcols)
            L2.append(f"| {dn(n)} | {v['review']:.0f} | {v['miss']:.2f} | {costs} |")
        return L2

    L += ["", "## 청구 — 대표 시나리오 (소액 비중 80%, 이상 5%)", ""]
    sc = out["claims"]["by_scenario"]["s80_p5"]
    L += table(sc["policies"], cl_names)
    L += ["", "파레토 정책: " + ", ".join(dn(x) for x in sc["pareto"]), ""]
    L += ["### w별 비용 최적 정책 (청구, 소액 80%, 이상 5%)", "", "| w | 최소 비용 | 정책 |", "|---:|---:|---|"]
    for w in W:
        o = sc["cost_optimal"][str(w)]
        L.append(f"| {w} | {o['cost']} | {', '.join(dn(x) for x in o['policies'])} |")

    L += ["", "### 청구 파레토 정책 요약 (소액 80%, 이상 비율별)", "",
          "| 이상 비율 | 파레토 정책 |", "|---|---|"]
    for pv in PREV:
        s = out["claims"]["by_scenario"][f"s80_p{int(pv*100)}"]
        L.append(f"| {int(pv*100)}% | {', '.join(dn(x) for x in s['pareto'])} |")

    L += ["", "### 청구 w별 비용 최적 정책 빈도 (모든 소액 비중×이상 비율 12개 시나리오)", "",
          "| w | 정책별 최적 횟수(동률 포함) |", "|---:|---|"]
    for w in W:
        cnt = {}
        for ss in SMALL:
            for pv in PREV:
                for n in out["claims"]["by_scenario"][f"s{int(ss*100)}_p{int(pv*100)}"]["cost_optimal"][str(w)]["policies"]:
                    cnt[n] = cnt.get(n, 0) + 1
        top = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        L.append(f"| {w} | " + "; ".join(f"{dn(k)} {v}" for k, v in top) + " |")

    L += ["", "## 청약 — 대표 시나리오 (이상 5%)", ""]
    sa = out["apps"]["by_scenario"]["p5"]
    L += table(sa["policies"], app_names)
    L += ["", "파레토 정책: " + ", ".join(dn(x) for x in sa["pareto"]), "",
          "청약에서 K2·K3·MIX는 v1 정의상 모두 규칙(R0+)과 같고(청약은 규칙), K1만 규칙 AND LLM으로 검토를 줄인다. "
          "C1(LLM 단독)·APPS_OR(규칙 OR LLM)은 참고로 함께 실었다.", "",
          "### w별 비용 최적 정책 (청약, 이상 5%)", "", "| w | 최소 비용 | 정책 |", "|---:|---:|---|"]
    for w in W:
        o = sa["cost_optimal"][str(w)]
        L.append(f"| {w} | {o['cost']} | {', '.join(dn(x) for x in o['policies'])} |")

    L += ["", "전체 시나리오 값은 `explore_q1_workload.json`에 있다. 이 비율들은 합성 자료의 감지율·오탐률과 가정치이며 회사 실제 값이 아니다.", ""]
    (OUT / "explore_q1_workload.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("written", OUT / "explore_q1_workload.md")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
