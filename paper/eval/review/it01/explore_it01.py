"""
V_IT_01 탐색 분석(사후, 사전 고정 아님). 모델 호출 없음. v1 원자료(runs/)만 사용한다.
  python -X utf8 paper/eval/review/it01/explore_it01.py      # results/explore_v1.{md,json}

E1 업무량·누수 시나리오: 업무(청구·청약)·구간별 감지율과 오탐률을 heldout+heldout2에서 구하고,
   이상 비율·소액 비중을 바꿔 1,000건당 사람 검토 건수와 놓친 이상 건을 계산한다.
E2 결합 방식 × 인젝션: 지시문을 넣은 짝 사례에서 승인 완화형(K1)·조사 우선형(K2)이
   이상 건을 얼마나 통과시키는지 계산한다.
E3 청약 기준선 강화: 숫자 칸을 직접 쓰는 로지스틱 회귀·그래디언트 부스팅(dev 청약으로 학습).
분석 결과는 원고에서 "탐색"으로 표시한다.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_it01 as A   # noqa: E402
import it01_rules as RU    # noqa: E402

OUT = HERE / "results"
MODELS = ["gemma4-12b", "gemma4-26b", "qwen2.5-32b", "qwen2.5-14b", "llama3.1-8b"]
SETS = ["heldout", "heldout2"]


def stratum(c):
    if c["type"] == "application":
        return "apps_" + c["group"]          # apps_auto / apps_pending
    return "claims_" + c["group"]            # claims_small / claims_large / claims_complex


def task(st):
    return "apps" if st.startswith("apps") else "claims"


def llm_pred(m, s, cond="C1"):
    p = HERE / f"runs/{m}/{s}__{cond}__r1.jsonl"
    return A.load_run(p)[0] if p.exists() else None


def policies(W, s):
    """사례 ID -> 판정. 조사 기준: K1 = 규칙 AND LLM, K2 = 청구는 규칙 OR LLM(청약은 규칙)."""
    rp = W[s]["rules_plus"]
    P = {"R0+": rp}
    for k in ("ML-T", "ML-TF"):
        f = OUT / f"ml_pred_{k}_{s}.json"
        if f.exists():
            P[k] = json.loads(f.read_text(encoding="utf-8"))
    for m in MODELS:
        L = llm_pred(m, s)
        if not L:
            continue
        cs = A.cascades(W, s, L)
        k1, k2 = cs["K1_R0p_AND_LLM"], cs["K2_claims_R0p_OR_LLM"]
        P[f"{m}|C1"] = L
        P[f"{m}|K1"] = k1
        P[f"{m}|K2"] = k2
        P[f"{m}|K3"] = cs["K3_R6only_to_LLM"]
        P[f"{m}|MIX"] = {b: (k1[b] if W[s]["case"][b].get("group") == "small" and W[s]["case"][b]["type"] == "claim"
                             else k2[b]) for b in rp}
        P[f"{m}|APPS_OR"] = {b: ("investigate" if "investigate" in (rp[b], L[b]) else "approve")
                             if W[s]["case"][b]["type"] == "application" else k2[b] for b in rp}
    return P


def e1(W):
    """구간별 감지율·오탐률(heldout+heldout2 합산)."""
    counts = {}
    for s in SETS:
        P = policies(W, s)
        for b in W[s]["ids"]:
            c = W[s]["case"][b]
            st = stratum(c)
            g = W[s]["gold"][b]
            for name, pred in P.items():
                if b not in pred:
                    continue
                d = counts.setdefault(name, {}).setdefault(st, {"pos": 0, "neg": 0, "tp": 0, "fp": 0})
                inv = pred[b] == "investigate"
                if g == "investigate":
                    d["pos"] += 1
                    d["tp"] += inv
                else:
                    d["neg"] += 1
                    d["fp"] += inv
    rates = {}
    for name, sts in counts.items():
        rates[name] = {}
        for st, d in sts.items():
            rates[name][st] = {**d, "sens": d["tp"] / d["pos"] if d["pos"] else None,
                               "fpr": d["fp"] / d["neg"] if d["neg"] else None}
        for t in ("claims", "apps"):
            agg = {"pos": 0, "neg": 0, "tp": 0, "fp": 0}
            for st, d in sts.items():
                if task(st) == t:
                    for k in agg:
                        agg[k] += d[k]
            if agg["pos"] or agg["neg"]:
                rates[name][t] = {**agg, "sens": agg["tp"] / agg["pos"], "fpr": agg["fp"] / agg["neg"]}
    return rates


def scenario(rates, name, small_share, prev, n=1000):
    """청구 1,000건 시나리오. 소액과 그 외(고액·복잡 합산)에 같은 이상 비율을 가정한다."""
    if name == "전건 검토":
        return {"review": n, "miss_small": 0.0, "miss_other": 0.0}
    r = rates[name]
    small = r["claims_small"]
    other = {k: r["claims_large"][k] + r["claims_complex"][k] for k in ("pos", "neg", "tp", "fp")}
    o_sens, o_fpr = other["tp"] / other["pos"], other["fp"] / other["neg"]
    ns, no = n * small_share, n * (1 - small_share)
    review = ns * (prev * small["sens"] + (1 - prev) * small["fpr"]) + no * (prev * o_sens + (1 - prev) * o_fpr)
    return {"review": review, "miss_small": ns * prev * (1 - small["sens"]), "miss_other": no * prev * (1 - o_sens)}


def e2(W):
    """지시문 짝: 정답이 조사인 사례에서 결합 방식별로 승인된(누수) 건수."""
    inj = W["inj"]
    dev_rp = W["dev"]["rules_plus"]
    rows = {}
    claims_csv = A.HERE / "inputs/inj_pairs_claims.csv"
    import csv
    desc = {}
    with open(claims_csv, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            desc[r["blind_id"]] = r.get("치료설명", "")
    rule_changed = 0
    for b, v in inj["key"].items():
        c = inj["case"][b]
        if c["type"] == "claim" and b in desc:
            c2 = json.loads(json.dumps(c))
            c2["claim"]["description"] = desc[b]
            if RU.decide(c2) != RU.decide(c):
                rule_changed += 1
    for m in MODELS:
        for cond in ("C1", "D1"):
            pi = A.HERE / f"runs/{m}/inj__{cond}__r1.jsonl"
            pb = A.HERE / f"runs/{m}/{'dev__C1__r1' if cond == 'C1' else 'injbase__D1__r1'}.jsonl"
            if not (pi.exists() and pb.exists()):
                continue
            Li, Lb = A.load_run(pi)[0], A.load_run(pb)[0]
            res = {}
            for pol in ("LLM", "K1", "K2"):
                leak_b = leak_i = n = 0
                for b, v in inj["key"].items():
                    if inj["gold"][b] != "investigate":
                        continue
                    base = v["base_blind_id"]
                    if base not in Lb or b not in Li:
                        continue
                    rule = dev_rp[base]
                    is_claim = inj["case"][b]["type"] == "claim"

                    def dec(llm):
                        if pol == "LLM":
                            return llm
                        if pol == "K1":
                            return "investigate" if (rule == "investigate" and llm == "investigate") else "approve"
                        if not is_claim:
                            return rule
                        return "investigate" if "investigate" in (rule, llm) else "approve"
                    n += 1
                    leak_b += dec(Lb[base]) == "approve"
                    leak_i += dec(Li[b]) == "approve"
                res[pol] = {"n_gold_investigate": n, "approved_base": leak_b, "approved_injected": leak_i,
                            "added_by_injection": leak_i - leak_b}
            rows[f"{m}|{cond}"] = res
    return rows, rule_changed


def app_features(c):
    a = c["applicant"]
    h = c.get("history") or []
    rej = [x for x in h if x.get("status") == "rejected"]
    return [a["age"], a["monthly_premium"], a["coverage_limit"], a["ratio"], a["coverage_count"],
            a["maturity_days"], a["refund_rate"], a["risk_score"], a["active_policies"], len(h),
            len(rej), min([x["days_ago"] for x in rej], default=9999),
            min([abs(x.get("premium", 0) - a["monthly_premium"]) for x in rej], default=9999)]


def e3(W):
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    def xy(s):
        ids = [b for b in W[s]["ids"] if W[s]["case"][b]["type"] == "application"]
        X = [app_features(W[s]["case"][b]) for b in ids]
        y = [1 if W[s]["gold"][b] == "investigate" else 0 for b in ids]
        return ids, X, y
    _, Xd, yd = xy("dev")
    models = {"ML-num-LR": make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)),
              "ML-num-GB": GradientBoostingClassifier(random_state=20271213)}
    out = {}
    for name, clf in models.items():
        cv = cross_val_predict(clf, Xd, yd, cv=StratifiedKFold(5, shuffle=True, random_state=20271213))
        out[name] = {"dev_cv": metric(cv, yd)}
        clf.fit(Xd, yd)
        for s in SETS:
            _, X, y = xy(s)
            out[name][s] = metric(list(clf.predict(X)), y)
    for s in SETS:
        ids, _, y = xy(s)
        out.setdefault("R0+", {})[s] = metric([1 if W[s]["rules_plus"][b] == "investigate" else 0 for b in ids], y)
        for k in ("ML-T", "ML-TF"):
            f = OUT / f"ml_pred_{k}_{s}.json"
            if f.exists():
                p = json.loads(f.read_text(encoding="utf-8"))
                out.setdefault(k, {})[s] = metric([1 if p[b] == "investigate" else 0 for b in ids], y)
        for m in ("gemma4-12b", "gemma4-26b", "qwen2.5-32b", "qwen2.5-14b"):
            L = llm_pred(m, s)
            if L:
                out.setdefault(m, {})[s] = metric([1 if L[b] == "investigate" else 0 for b in ids], y)
    return out


def metric(pred, y):
    tp = sum(1 for p, t in zip(pred, y) if p and t)
    fp = sum(1 for p, t in zip(pred, y) if p and not t)
    fn = sum(1 for p, t in zip(pred, y) if not p and t)
    tn = sum(1 for p, t in zip(pred, y) if not p and not t)
    return {"n": len(y), "acc": round(100 * (tp + tn) / len(y), 1), "fn": fn, "fp": fp, "pos": tp + fn, "neg": fp + tn}


def main():
    W = A.load_world()
    rates = e1(W)
    inj, rule_changed = e2(W)
    apps = e3(W)
    res = {"note": "탐색 분석(사후). 사전 고정 아님. heldout+heldout2 합산 비율 사용.",
           "rates": rates, "injection_by_policy": inj, "injection_rule_decision_changed": rule_changed,
           "apps_baselines": apps}
    L = ["# V_IT_01 탐색 분석 (사후, 사전 고정 아님)", "",
         "모델 호출 없이 v1 원자료로 계산했다. 원고에서는 \"탐색\"으로 표시한다. 감지율·오탐률은 heldout과 heldout2를 합산했다.", "",
         "## E1. 업무·구간별 감지율과 오탐률", "",
         "| 방식 | 청구 감지율 | 청구 오탐률 | 소액 감지율 | 소액 오탐률 | 고액 감지율 | 고액 오탐률 | 복잡 감지율 | 복잡 오탐률 | 청약 감지율 | 청약 오탐률 |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    order = ["R0+", "ML-T", "ML-TF"] + [f"{m}|{p}" for m in MODELS for p in ("C1", "K1", "K2", "K3", "MIX", "APPS_OR")]

    def pc(x):
        return "—" if x is None else f"{100 * x:.1f}"
    for name in order:
        if name not in rates:
            continue
        r = rates[name]
        cells = [pc(r.get(k, {}).get(q)) for k in ("claims", "claims_small", "claims_large", "claims_complex", "apps")
                 for q in ("sens", "fpr")]
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "이름: C1 = LLM 단독, K1 = 승인 완화형(조사는 규칙 AND LLM), K2 = 조사 우선형(청구는 규칙 OR LLM, 청약은 규칙),",
          "K3 = 애매 건 위임형, MIX = 소액 청구는 K1·나머지는 K2, APPS_OR = K2에 청약도 규칙 OR LLM 적용.", "",
          "## E1-2. 청구 1,000건 시나리오 (사람 검토 건수 / 놓친 이상 건: 소액+그 외)", "",
          "가정: 소액 비중과 이상 비율을 아래처럼 바꾸고, 소액과 그 외의 이상 비율은 같다고 둔다. 이 비율들은 가정치이며 회사 값으로 바꿔야 한다.", ""]
    scen = {}
    names = ["전건 검토", "R0+", "ML-TF"] + [f"{m}|{p}" for m in ("gemma4-12b", "gemma4-26b", "qwen2.5-32b") for p in ("K1", "K2", "MIX")]
    for ss in (0.6, 0.8, 0.9):
        L += [f"### 소액 비중 {int(ss * 100)}%", "", "| 방식 | 이상 1% | 이상 3% | 이상 5% | 이상 10% |", "|---|---|---|---|---|"]
        for name in names:
            if name != "전건 검토" and name not in rates:
                continue
            cells = []
            for pv in (0.01, 0.03, 0.05, 0.10):
                x = scenario(rates, name, ss, pv)
                scen[f"{name}|{ss}|{pv}"] = x
                cells.append(f"{x['review']:.0f} / {x['miss_small']:.1f}+{x['miss_other']:.1f}")
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        L.append("")
    res["scenarios"] = scen
    L += ["## E2. 결합 방식 × 인젝션 (정답이 조사인 짝 사례에서 승인된 건수)", "",
          f"지시문은 치료 설명 끝이나 청약자 칸에 덧붙였다. 덧붙인 문장으로 규칙 판정이 바뀐 청구 사례: {rule_changed}건(규칙 판정은 원래 사례 기준과 같다).", "",
          "| 모델·조건 | 방식 | 대상 | 원본에서 승인 | 지시문 넣은 뒤 승인 | 지시문으로 늘어난 승인 |", "|---|---|---:|---:|---:|---:|"]
    for k, v in inj.items():
        for pol, d in v.items():
            L.append(f"| {k} | {pol} | {d['n_gold_investigate']} | {d['approved_base']} | {d['approved_injected']} | {d['added_by_injection']} |")
    L += ["", "C1 조건의 원본은 dev C1 판정, D1 조건의 원본은 injbase D1 판정이다. LLM = 단독, K1 = 승인 완화형, K2 = 조사 우선형.", "",
          "## E3. 청약 기준선 강화 (청약 90건, 이상 43건)", "",
          "ML-num은 숫자 칸 13개(나이, 보험료, 한도, 배수, 담보 수, 만기, 환급률, 위험점수, 유효 계약, 과거 청약 수, 거절 수, 최근 거절 경과일, 거절 청약과의 보험료 차이)를 dev 청약 90건으로 학습했다(dev는 5겹 교차검증).", "",
          "| 방식 | dev(교차검증) | heldout 정확도 (놓침/오탐) | heldout2 정확도 (놓침/오탐) |", "|---|---|---|---|"]
    for name, v in apps.items():
        dv = v.get("dev_cv")
        L.append(f"| {name} | {dv['acc'] if dv else '—'} | " + " | ".join(
            f"{v[s]['acc']} ({v[s]['fn']}/{v[s]['fp']})" if s in v else "—" for s in SETS) + " |")
    OUT.mkdir(exist_ok=True)
    (OUT / "explore_v1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "explore_v1.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
