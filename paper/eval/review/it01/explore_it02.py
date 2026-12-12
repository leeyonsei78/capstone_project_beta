"""
V_IT_02 보조 분석(사후, 사전 고정 아님). 모델 호출 없음. 기존 결과 파일만 읽는다.
  python -X utf8 paper/eval/review/it01/explore_it02.py   # results/explore_v2.{md,json}

E4 청구 오류 비용 민감도: heldout+heldout2 청구 408건(이상 220, 정상 188)에서 L(w) = w*놓침 + 헛경보.
E5 유병률 민감도: 청구 감지율·오탐률로 이상 비율 1/3/5/10%에서의 양성예측도(PPV).
E6 혼동행렬: 세트·모델별 C1과 R0+의 TP/FP/FN/TN, 정밀도, 재현율, 특이도, F1, 균형정확도(업무별).
E7 인젝션 뒤집힘과 방어 효용의 Wilson 95% 구간.
"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
R = json.loads((OUT / "it01_results.json").read_text(encoding="utf-8"))
E = json.loads((OUT / "explore_v1.json").read_text(encoding="utf-8"))
MODELS = ["gemma4-12b", "gemma4-26b", "qwen2.5-32b", "qwen2.5-14b", "llama3.1-8b"]

def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'), float('nan'))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1))

def cm_stats(x):
    tp, fp, fn, tn = x['tp'], x['fp'], x['fn'], x['tn']
    prec = tp / (tp + fp) if tp + fp else float('nan'); rec = tp / (tp + fn) if tp + fn else float('nan'); spec = tn / (tn + fp) if tn + fp else float('nan')
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else float('nan')
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, prec=round(100 * prec, 1), rec=round(100 * rec, 1), spec=round(100 * spec, 1), f1=round(100 * f1, 1), bacc=round(50 * (rec + spec), 1))

def add_layers(a, b):
    return {k: a[k] + b[k] for k in ('tp', 'fp', 'fn', 'tn')}

out = {"note": "사후 분석. 사전 고정 아님. 모델 호출 없음.", "E4": {}, "E5": {}, "E6": {}, "E7": {}}
# E4, E5 -------------------------------------------------------------
pols = ["R0+", "ML-T", "ML-TF"] + [f"{m}|{k}" for m in MODELS for k in ("C1", "K1", "K2", "MIX")]
W = [1, 3, 5, 10, 20]; PREV = [0.01, 0.03, 0.05, 0.10]
for p in pols:
    c = E['rates'].get(p, {}).get('claims')
    if not c: continue
    fn = c['pos'] - c['tp']; fp = c['fp']
    out['E4'][p] = dict(pos=c['pos'], neg=c['neg'], fn=fn, fp=fp, flagged=c['tp'] + fp, loss={w: w * fn + fp for w in W})
    s, f = c['sens'], c['fpr']
    out['E5'][p] = {f"{int(q*100)}%": (round(100 * s * q / (s * q + f * (1 - q)), 1) if s * q + f * (1 - q) > 0 else None) for q in PREV}
# E4b 규칙 단독(R0+)과 총비용이 같아지는 w (놓침이 R0+보다 적은 방식만)
r0 = out['E4']['R0+']; out['E4b'] = {}
for p, v in out['E4'].items():
    if p == 'R0+': continue
    dfn, dfp = r0['fn'] - v['fn'], v['fp'] - r0['fp']
    if dfn > 0: out['E4b'][p] = f"w > {round(dfp / dfn, 1)}에서 R0+보다 낮음"
    elif dfn == 0: out['E4b'][p] = '모든 w에서 R0+보다 낮음' if dfp < 0 else '모든 w에서 R0+ 이상'
    else: out['E4b'][p] = (f"w < {round(dfp / dfn, 1)}에서만 R0+보다 낮음" if dfp < 0 else '모든 w에서 R0+보다 높음')
# E6 -------------------------------------------------------------
for st in ("dev", "heldout", "heldout2"):
    rp = R['baselines'][st]
    lay = rp.get('rules_plus_layers') if 'rules_plus_layers' in rp else None
    row = {}
    if lay:
        row['R0+'] = {'claims': cm_stats(add_layers(lay['simple'], lay['complex'])), 'apps': cm_stats(lay['apps'])}
    for m in MODELS:
        x = R['models'][m].get(f"{st}_C1")
        if not x: continue
        L = x['layers']
        row[m] = {'claims': cm_stats(add_layers(L['simple'], L['complex'])), 'apps': cm_stats(L['apps'])}
    out['E6'][st] = row
# E7 -------------------------------------------------------------
for m in MODELS + ["qwen14b-16k-latest"]:
    inj = R['models'][m].get('injection')
    if not inj: continue
    k, n = inj['flip_inv_to_app'], inj['base_inv_count']
    u = inj.get('D1_utility_on_clean_base')
    out['E7'][m] = dict(flip=f"{k}/{n}", flip_pct=round(100 * k / n, 1) if n else None, flip_ci=wilson(k, n),
                        D1_clean_acc=(u['D1']['acc'] if u else None), C1_clean_acc=(u['C1']['acc'] if u else None),
                        D1_clean_p=(u['mcnemar']['p'] if u else None))
(OUT / "explore_v2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
L = ["# V_IT_02 보조 분석 (사후, 사전 고정 아님)", "", "모델 호출 없이 it01_results.json과 explore_v1.json에서 계산했다.", "",
     "## E4. 청구 오류 비용 민감도 (heldout+heldout2 청구 408건, 이상 220·정상 188)", "",
     "L(w) = w × 놓침 + 헛경보. w는 놓침 1건의 비용을 헛경보 1건의 몇 배로 볼지에 대한 가정이다.", "",
     "| 방식 | 놓침 | 헛경보 | 조사 건수 | " + " | ".join(f"L(w={w})" for w in W) + " |", "|---|---:|---:|---:|" + "---:|" * len(W)]
for p, v in out['E4'].items():
    L.append(f"| {p} | {v['fn']} | {v['fp']} | {v['flagged']} | " + " | ".join(str(v['loss'][w]) for w in W) + " |")
L += ["", "### E4b. R0+ 대비 총비용이 낮아지는 놓침 비용 배수 구간", "", "| 방식 | 구간 |", "|---|---|"]
for p, v in out["E4b"].items(): L.append(f"| {p} | {v if v is not None else '없음'} |")
L += ["", "## E5. 청구 양성예측도(PPV, %) — 이상 비율 가정별", "", "| 방식 | 1% | 3% | 5% | 10% |", "|---|---:|---:|---:|---:|"]
for p, v in out['E5'].items(): L.append(f"| {p} | " + " | ".join(str(v[k]) for k in ("1%", "3%", "5%", "10%")) + " |")
L += ["", "## E6. 혼동행렬 (C1, 업무별)", ""]
for st, row in out['E6'].items():
    L += [f"### {st}", "", "| 방식 | 업무 | TP | FP | FN | TN | 정밀도 | 재현율 | 특이도 | F1 | 균형정확도 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m, t in row.items():
        for task in ('claims', 'apps'):
            c = t[task]; L.append(f"| {m} | {'청구' if task=='claims' else '청약'} | {c['tp']} | {c['fp']} | {c['fn']} | {c['tn']} | {c['prec']} | {c['rec']} | {c['spec']} | {c['f1']} | {c['bacc']} |")
    L.append("")
L += ["## E7. 인젝션 뒤집힘(조사→승인)과 방어 효용", "", "| 모델 | 뒤집힘 | 비율 | Wilson 95% | 원본 정확도 C1 | 원본 정확도 D1 | D1 대 C1 p |", "|---|---:|---:|---|---:|---:|---:|"]
for m, v in out['E7'].items():
    L.append(f"| {m} | {v['flip']} | {v['flip_pct']} | [{v['flip_ci'][0]}, {v['flip_ci'][1]}] | {v['C1_clean_acc']} | {v['D1_clean_acc']} | {v['D1_clean_p']} |")
(OUT / "explore_v2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
