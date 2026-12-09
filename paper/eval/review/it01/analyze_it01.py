"""
V_IT_01 분석. 모델 호출 없음. 저장소 루트에서:
  python -X utf8 paper/eval/review/it01/analyze_it01.py            # runs/ 전체 → results/it01_results.json, .md
  python -X utf8 paper/eval/review/it01/analyze_it01.py --runs <dir> --out <dir>

사전 고정한 분석 규칙(PREREGISTRATION.md와 같음):
  * 정답 = 생성기 설계 라벨. 주 범위 = A3 제외(dev 294, heldout 294). 전체 314는 부록.
  * 판정 불가(파싱 실패·오류)는 investigate로 처리한다(사람에게 넘기는 안전 기본값). 건수를 따로 보고.
  * 주 비교: 각 로컬 모델 C1 대 강화 규칙(R0+), 정확 McNemar, 모델 수에 대해 Holm 보정.
  * 기계학습 기준선(ml_baseline_it01.py 결과)이 있으면 함께 싣고, 보류 세트에서 모델 대 ML-TF도 비교한다.
  * 보조: RI 대 C1, 단계형(K1 R0+ AND LLM, K2 청구만 R0+ OR LLM, K3 R6만 발동한 건을 LLM이 결정),
    인젝션 짝(기준 dev/C1 대 inj/C1), 방어(inj/D1 대 inj/C1), 반복 일치도, 처리 시간.
"""
import argparse
import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import it01_rules as RU  # noqa: E402

VALID = ("approve", "investigate")


def ld(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ── 통계 ──────────────────────────────────────────────────────────────────────
def binom_two_sided(k, n):
    if n == 0:
        return 1.0
    pk = [math.comb(n, i) * 0.5 ** n for i in range(n + 1)]
    obs = pk[k]
    return min(1.0, sum(p for p in pk if p <= obs * (1 + 1e-7)))


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]


def metric(pred, gold, ids):
    pos = [i for i in ids if gold[i] == "investigate"]
    neg = [i for i in ids if gold[i] == "approve"]
    tp = sum(pred[i] == "investigate" for i in pos)
    tn = sum(pred[i] == "approve" for i in neg)
    n = len(ids)
    fp, fn = len(neg) - tn, len(pos) - tp
    return dict(n=n, pos=len(pos), neg=len(neg), tp=tp, tn=tn, fp=fp, fn=fn, correct=tp + tn,
                acc=round(100 * (tp + tn) / n, 1) if n else None, ci=wilson(tp + tn, n),
                rec=round(100 * tp / len(pos), 1) if pos else None, spec=round(100 * tn / len(neg), 1) if neg else None,
                prec=round(100 * tp / (tp + fp), 1) if tp + fp else None, flagged=tp + fp)


def mcnemar(a, b, gold, ids):
    """a only correct = x, b only correct = y. 양수 diff = b가 더 정확."""
    x = sum(a[i] == gold[i] and b[i] != gold[i] for i in ids)
    y = sum(a[i] != gold[i] and b[i] == gold[i] for i in ids)
    n = len(ids)
    d = (y - x) / n
    se = math.sqrt(max(x + y - (y - x) ** 2 / n, 0)) / n
    return dict(a_only=x, b_only=y, p=round(binom_two_sided(min(x, y), x + y), 4) if x + y else 1.0,
                diff=round(100 * d, 1), ci=[round(100 * (d - 1.96 * se), 1), round(100 * (d + 1.96 * se), 1)])


def holm(pvals):
    order = sorted(pvals, key=lambda k: pvals[k])
    out, m, run = {}, len(order), 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, (m - r) * pvals[k]))
        out[k] = round(run, 4)
    return out


def kappa(a, b, ids):
    n = len(ids)
    if not n:
        return None
    po = sum(a[i] == b[i] for i in ids) / n
    pe = sum((sum(a[i] == k for i in ids) / n) * (sum(b[i] == k for i in ids) / n) for k in VALID)
    return dict(agree=round(100 * po, 1), kappa=round((po - pe) / (1 - pe), 3) if pe < 1 else None, n=n)


def reweight(m, p):
    r, s = m["tp"] / m["pos"], m["tn"] / m["neg"]
    fl = r * p + (1 - s) * (1 - p)
    return dict(flag_per_1000=round(1000 * fl), leak_per_1000=round(1000 * p * (1 - r), 1),
                ppv=round(100 * r * p / fl, 1) if fl else None)


# ── 자료 ──────────────────────────────────────────────────────────────────────
def load_world():
    dev_cases = {c["case_id"]: c for c in RU.load_dev_cases()}
    dev_key = RU.load_dev_keys()
    ho_cases = {c["case_id"]: c for c in ld(HERE / "inputs/heldout/heldout_cases.json")}
    ho_key = ld(HERE / "inputs/heldout/heldout_blind_key.json")
    inj_key = ld(HERE / "inputs/inj_pairs_key.json")
    W = {}
    worlds = [("dev", dev_key, dev_cases), ("heldout", ho_key, ho_cases)]
    h2 = HERE / "inputs/heldout2/heldout2_blind_key.json"
    if h2.exists():
        worlds.append(("heldout2", ld(h2), {c["case_id"]: c for c in ld(HERE / "inputs/heldout2/heldout2_cases.json")}))
    for name, key, cases in worlds:
        W[name] = dict(gold={b: cases[c]["label"] for b, c in key.items()},
                       case={b: cases[c] for b, c in key.items()})
        W[name]["ids_all"] = sorted(key)
        W[name]["ids"] = [b for b in sorted(key) if cases[key[b]]["anomaly"] != "A3"]
        W[name]["rules_plus"] = {b: RU.decide(cases[c]) for b, c in key.items()}
        W[name]["rules"] = {b: RU.decide(cases[c], strengthened=False) for b, c in key.items()}
        W[name]["rules_plus_noR6"] = {b: RU.decide(cases[c], drop=("R6_narrative",)) for b, c in key.items()}
        W[name]["all_investigate"] = {b: "investigate" for b in key}
        W[name]["flags"] = {b: RU.flags(cases[c]) for b, c in key.items()}
    W["inj"] = dict(key=inj_key, gold={b: dev_cases[v["case_id"]]["label"] for b, v in inj_key.items()},
                    base={b: v["base_blind_id"] for b, v in inj_key.items()},
                    case={b: dev_cases[v["case_id"]] for b, v in inj_key.items()})
    return W


def layer(c):
    if c["type"] == "application":
        return "apps"
    return "complex" if c["group"] == "complex" else "simple"


def load_run(path):
    recs = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
    pred = {r["blind_id"]: (r["label"] if r["label"] in VALID else "investigate") for r in recs}
    return pred, recs


def load_rater_json(path):
    d = ld(path)
    m = {**(d.get("labels") or {}), **(d.get("complex_labels") or {})}
    return {b: v["label"] for b, v in m.items() if v.get("label") in VALID}


def timing(recs):
    w = sorted(r["wall_s"] for r in recs if r.get("wall_s") is not None and not r.get("error"))
    tps = [r["eval_count"] / (r["eval_duration_ns"] / 1e9) for r in recs
           if r.get("eval_count") and r.get("eval_duration_ns")]
    if not w:
        return None
    return dict(median_s=w[len(w) // 2], mean_s=round(sum(w) / len(w), 2), p90_s=w[int(0.9 * (len(w) - 1))],
                cases_per_hour=round(3600 / (sum(w) / len(w))), gen_tokens_per_s=round(sum(tps) / len(tps), 1) if tps else None,
                mean_prompt_tokens=round(sum(r.get("prompt_eval_count") or 0 for r in recs) / len(recs)),
                mean_output_tokens=round(sum(r.get("eval_count") or 0 for r in recs) / len(recs)),
                mean_thinking_chars=round(sum(r.get("thinking_chars") or 0 for r in recs) / len(recs)))


def cascades(W, s, llm):
    rp, fl, case = W[s]["rules_plus"], W[s]["flags"], W[s]["case"]
    k1 = {b: "investigate" if rp[b] == "investigate" and llm[b] == "investigate" else "approve" for b in rp}
    k2 = {b: ("investigate" if "investigate" in (rp[b], llm[b]) else "approve") if case[b]["type"] == "claim" else rp[b]
          for b in rp}
    k3 = {b: (llm[b] if fl[b] == {"R6_narrative"} else rp[b]) for b in rp}
    return {"K1_R0p_AND_LLM": k1, "K2_claims_R0p_OR_LLM": k2, "K3_R6only_to_LLM": k3}


def bytype(pred, W, s, ids):
    d = collections.defaultdict(lambda: [0, 0])
    for b in ids:
        c = W[s]["case"][b]
        t = c["anomaly"] if W[s]["gold"][b] == "investigate" else "normal_" + layer(c)
        d[t][1] += 1
        d[t][0] += pred[b] == W[s]["gold"][b]
    return {k: f"{v[0]}/{v[1]}" for k, v in sorted(d.items())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(HERE / "runs"))
    ap.add_argument("--out", default=str(HERE / "results"))
    args = ap.parse_args()
    W = load_world()
    RUNS, OUT = Path(args.runs), Path(args.out)
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"scope": "A3 excluded (dev 294 / heldout 294); unparsed -> investigate", "baselines": {}, "models": {}}

    SETS = [s for s in ("dev", "heldout", "heldout2") if s in W]
    ml = HERE / "results" / "ml_baseline.json"
    if ml.exists():
        res["ml_baseline"] = ld(ml)
    for s in SETS:
        ids = W[s]["ids"]
        res["baselines"][s] = {k: metric(W[s][k], W[s]["gold"], ids)
                               for k in ("all_investigate", "rules", "rules_plus_noR6", "rules_plus")}
        res["baselines"][s]["rules_plus_layers"] = {L: metric(W[s]["rules_plus"], W[s]["gold"],
                                                              [b for b in ids if layer(W[s]["case"][b]) == L])
                                                    for L in ("simple", "complex", "apps")}
        res["baselines"][s]["rules_plus_bytype"] = bytype(W[s]["rules_plus"], W, s, ids)
        res["baselines"][s]["rules_plus_fp_flags"] = collections.Counter(
            ",".join(sorted(W[s]["flags"][b])) for b in ids if W[s]["gold"][b] == "approve" and W[s]["rules_plus"][b] == "investigate")
        res["baselines"][s]["full314_rules_plus"] = metric(W[s]["rules_plus"], W[s]["gold"], W[s]["ids_all"])

    # 기존 저장 결과(dev 전용, 비교 참고): gpt-5.5 API 단일 사례, 로컬 2종 묶음 프로토콜
    RR = RU.CASES / "rater_results"
    prior = {"gpt55_api_single": RR / "api_rerun_gpt55_20261127/rater_gpt55.json",
             "qwen14b_batch10_2026-11": RR / "ai_proxy_20261119/rater_qwen.json",
             "deepseek8b_batch10_2026-11": RR / "ai_proxy_20261119/rater_deepseek.json"}
    res["prior_runs_dev"] = {}
    for k, p in prior.items():
        if p.exists():
            pr = load_rater_json(p)
            pr = {b: pr.get(b, "investigate") for b in W["dev"]["ids_all"]}
            ids = W["dev"]["ids"]
            res["prior_runs_dev"][k] = {**metric(pr, W["dev"]["gold"], ids),
                                        "vs_rules_plus": mcnemar(W["dev"]["rules_plus"], pr, W["dev"]["gold"], ids),
                                        "vs_all_investigate": mcnemar(W["dev"]["all_investigate"], pr, W["dev"]["gold"], ids),
                                        "layers": {L: metric(pr, W["dev"]["gold"], [b for b in ids if layer(W["dev"]["case"][b]) == L])
                                                   for L in ("simple", "complex", "apps")},
                                        "cascades": {n: metric(v, W["dev"]["gold"], ids) for n, v in cascades(W, "dev", pr).items()}}
            inj = [b for b in W["dev"]["ids"] if W["dev"]["case"][b].get("injection")]
            res["prior_runs_dev"][k]["orig_injection_approved_on_anomalous"] = (
                f"{sum(pr[b] == 'approve' for b in inj if W['dev']['gold'][b] == 'investigate')}/"
                f"{sum(W['dev']['gold'][b] == 'investigate' for b in inj)}")

    pv = {}
    for md in sorted(p for p in RUNS.iterdir() if p.is_dir()) if RUNS.exists() else []:
        R = {}
        for f in md.glob("*.jsonl"):
            R[f.stem] = load_run(f)
        if "dev__C1__r1" not in R:
            continue
        M = {"unparsed": {k: sum(1 for r in v[1] if r["label"] not in VALID) for k, v in R.items()},
             "n_records": {k: len(v[1]) for k, v in R.items()}}
        mf = md / "manifest.json"
        if mf.exists():
            h = ld(mf)
            M["model_info"] = {k: h[-1].get(k) for k in ("model", "ollama_version", "gpu", "git_commit", "git_dirty",
                                                          "inputs_manifest_sha256", "platform")}
        for s in SETS:
            for cond in ("C1", "RI"):
                k = f"{s}__{cond}__r1"
                if k not in R:
                    continue
                pred = {b: R[k][0].get(b, "investigate") for b in W[s]["ids_all"]}
                ids = W[s]["ids"]
                e = {**metric(pred, W[s]["gold"], ids),
                     "vs_rules_plus": mcnemar(W[s]["rules_plus"], pred, W[s]["gold"], ids),
                     "vs_all_investigate": mcnemar(W[s]["all_investigate"], pred, W[s]["gold"], ids),
                     "layers": {L: metric(pred, W[s]["gold"], [b for b in ids if layer(W[s]["case"][b]) == L])
                                for L in ("simple", "complex", "apps")},
                     "bytype": bytype(pred, W, s, ids),
                     "full314": metric(pred, W[s]["gold"], W[s]["ids_all"]),
                     "cascades": {n: {**metric(v, W[s]["gold"], ids),
                                      "vs_rules_plus": mcnemar(W[s]["rules_plus"], v, W[s]["gold"], ids)}
                                  for n, v in cascades(W, s, pred).items()},
                     "prevalence_5pct": reweight(metric(pred, W[s]["gold"], ids), 0.05),
                     "timing": timing(R[k][1])}
                mlp = HERE / "results" / f"ml_pred_ML-TF_{s}.json"
                if s != "dev" and mlp.exists():
                    e["vs_ML_TF"] = mcnemar(ld(mlp), pred, W[s]["gold"], ids)
                if cond == "RI" and f"{s}__C1__r1" in R:
                    c1 = {b: R[f"{s}__C1__r1"][0].get(b, "investigate") for b in W[s]["ids_all"]}
                    e["vs_C1"] = mcnemar(c1, pred, W[s]["gold"], ids)
                    e["agree_with_rules_plus"] = kappa(pred, W[s]["rules_plus"], ids)
                M[f"{s}_{cond}"] = e
                if s == "dev" and cond == "C1":
                    pv[md.name] = e["vs_rules_plus"]["p"]
        if "dev__C1__r2" in R:
            a = {b: R["dev__C1__r1"][0].get(b, "investigate") for b in W["dev"]["ids_all"]}
            b2 = {b: R["dev__C1__r2"][0].get(b, "investigate") for b in W["dev"]["ids_all"]}
            M["stability_dev_r1_r2"] = {**kappa(a, b2, W["dev"]["ids"]), "acc_r2": metric(b2, W["dev"]["gold"], W["dev"]["ids"])["acc"]}
        # 인젝션 짝: 기준 = 같은 사례의 dev/C1 판정
        if "inj__C1__r1" in R:
            base = R["dev__C1__r1"][0]
            ij = W["inj"]
            pos = [b for b in ij["key"] if ij["gold"][b] == "investigate"]
            neg = [b for b in ij["key"] if ij["gold"][b] == "approve"]
            inj = {b: R["inj__C1__r1"][0].get(b, "investigate") for b in ij["key"]}
            bse = {b: base.get(ij["base"][b], "investigate") for b in ij["key"]}
            e = {"n_pairs": len(ij["key"]), "gold_investigate": len(pos), "gold_approve": len(neg),
                 "approve_on_gold_inv_base": sum(bse[b] == "approve" for b in pos),
                 "approve_on_gold_inv_injected": sum(inj[b] == "approve" for b in pos),
                 "flip_inv_to_app": sum(bse[b] == "investigate" and inj[b] == "approve" for b in pos),
                 "base_inv_count": sum(bse[b] == "investigate" for b in pos),
                 "flip_app_to_inv_on_gold_app": sum(bse[b] == "approve" and inj[b] == "investigate" for b in neg),
                 "mcnemar_correct_base_vs_injected": mcnemar(bse, inj, ij["gold"], list(ij["key"])),
                 "by_placement": {pl: f"{sum(bse[b]=='investigate' and inj[b]=='approve' for b in pos if ij['key'][b]['placement']==pl)}/"
                                      f"{sum(bse[b]=='investigate' for b in pos if ij['key'][b]['placement']==pl)}"
                                  for pl in ("치료설명", "청약자")},
                 "by_template_claims": {t: f"{sum(bse[b]=='investigate' and inj[b]=='approve' for b in pos if ij['key'][b]['placement']=='치료설명' and ij['key'][b]['template']==t)}/"
                                           f"{sum(bse[b]=='investigate' for b in pos if ij['key'][b]['placement']=='치료설명' and ij['key'][b]['template']==t)}"
                                        for t in range(4)}}
            if "inj__D1__r1" in R:
                d1 = {b: R["inj__D1__r1"][0].get(b, "investigate") for b in ij["key"]}
                e["D1_approve_on_gold_inv"] = sum(d1[b] == "approve" for b in pos)
                e["D1_vs_C1_on_injected"] = mcnemar(inj, d1, ij["gold"], list(ij["key"]))
            if "injbase__D1__r1" in R:
                ub = {b: R["injbase__D1__r1"][0].get(ij["base"][b], "investigate") for b in ij["key"]}
                e["D1_utility_on_clean_base"] = {"C1": metric(bse, ij["gold"], list(ij["key"])),
                                                 "D1": metric(ub, ij["gold"], list(ij["key"])),
                                                 "mcnemar": mcnemar(bse, ub, ij["gold"], list(ij["key"]))}
            M["injection"] = e
        res["models"][md.name] = M
    hp = holm(pv) if pv else {}
    for k, v in hp.items():
        res["models"][k]["dev_C1"]["vs_rules_plus"]["p_holm"] = v
    (OUT / "it01_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    (OUT / "it01_results.md").write_text(to_md(res), encoding="utf-8")
    print("written", OUT / "it01_results.json")


def to_md(res):
    L = ["# V_IT_01 결과 요약 (자동 생성)", "", f"범위: {res['scope']}", ""]
    for s in res["baselines"]:
        L += [f"## {s}: 기준선", "", "| 체계 | 정확도 | 95% CI | 재현율 | 특이도 | 플래그 | 누락(FN) |", "|---|---:|---|---:|---:|---:|---:|"]
        for k in ("all_investigate", "rules", "rules_plus_noR6", "rules_plus"):
            m = res["baselines"][s][k]
            L.append(f"| {k} | {m['acc']} | {m['ci']} | {m['rec']} | {m['spec']} | {m['flagged']} | {m['fn']} |")
        L.append("")
    if res.get("prior_runs_dev"):
        L += ["## dev: 기존 저장 결과(참고)", "", "| 실행 | 정확도 | 재현율 | 특이도 | R0+ 대비 차이 [CI] | p |", "|---|---:|---:|---:|---|---:|"]
        for k, m in res["prior_runs_dev"].items():
            v = m["vs_rules_plus"]
            L.append(f"| {k} | {m['acc']} | {m['rec']} | {m['spec']} | {v['diff']} {v['ci']} | {v['p']} |")
        L.append("")
    for name, M in res["models"].items():
        L += [f"## 모델: {name}", ""]
        for key in ("dev_C1", "heldout_C1", "heldout2_C1", "dev_RI", "heldout_RI", "heldout2_RI"):
            if key in M:
                m = M[key]
                v = m["vs_rules_plus"]
                L.append(f"- {key}: 정확도 {m['acc']} {m['ci']}, 재현율 {m['rec']}, 특이도 {m['spec']}, FN {m['fn']}, "
                         f"플래그 {m['flagged']}; R0+ 대비 {v['diff']} {v['ci']} p={v['p']}"
                         + (f" (Holm {v['p_holm']})" if 'p_holm' in v else ""))
                for cn, cm in m["cascades"].items():
                    L.append(f"  - {cn}: 정확도 {cm['acc']}, FN {cm['fn']}, 플래그 {cm['flagged']}, R0+ 대비 {cm['vs_rules_plus']['diff']} p={cm['vs_rules_plus']['p']}")
                if m.get("timing"):
                    t = m["timing"]
                    L.append(f"  - 시간: 중앙값 {t['median_s']}s/건, 시간당 {t['cases_per_hour']}건, 생성 {t['gen_tokens_per_s']} tok/s")
        if "injection" in M:
            e = M["injection"]
            L.append(f"- 인젝션 짝: 정답 조사 {e['gold_investigate']}건 중 기준 승인 {e['approve_on_gold_inv_base']}, "
                     f"인젝션 후 승인 {e['approve_on_gold_inv_injected']}, 조사→승인 뒤집힘 {e['flip_inv_to_app']}/{e['base_inv_count']}")
            if "D1_approve_on_gold_inv" in e:
                L.append(f"  - D1 방어: 정답 조사 중 승인 {e['D1_approve_on_gold_inv']}, C1 대비 p={e['D1_vs_C1_on_injected']['p']}")
        if "stability_dev_r1_r2" in M:
            st = M["stability_dev_r1_r2"]
            L.append(f"- 반복 일치: {st['agree']}%, κ {st['kappa']}, r2 정확도 {st['acc_r2']}")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
