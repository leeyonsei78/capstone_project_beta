"""
V_IT_01 기계학습 기준선. LLM 호출 없음. scikit-learn 필요(pip install scikit-learn).
저장소 루트에서:
  python -X utf8 paper/eval/review/it01/ml_baseline_it01.py      # results/ml_baseline.json, .md

사전 고정 설정(2026-12-09, LLM 실행 전 확정):
  입력      모델이 보는 것과 같은 블라인드 사례 문장 전체(run_it01.load_set 렌더링). 정답·사례 id는 넣지 않는다.
  ML-T      문자 n-gram TF-IDF(char_wb, 2~4, min_df 2, sublinear_tf) + 로지스틱 회귀(C=1, L2, max_iter 5000)
  ML-TF     ML-T 특징 + 강화 규칙 R0+ 발동 플래그(원-핫). '규칙 결과를 학습으로 결합'한 기준선
  학습      dev 주 범위 294건 전부. 임계값 0.5 고정(조정 없음)
  시험      heldout 294건, heldout2 294건(있을 때). dev 내부 성능은 층화 5겹 교차검증 10회 반복으로 별도 보고
  비교      시험 세트에서 R0+ 대비 정확 McNemar
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import analyze_it01 as A  # noqa: E402
import run_it01 as RUN    # noqa: E402

try:
    import numpy as np
    from scipy.sparse import csr_matrix, hstack
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
except ImportError:
    raise SystemExit("scikit-learn이 필요합니다: pip install scikit-learn")

FLAGS = sorted(RUN.FLAG_TEXT)


def texts(set_name):
    return {r["blind_id"]: r["user"] for r in RUN.load_set(set_name)}


def flag_matrix(ids, flags):
    return csr_matrix(np.array([[1.0 if f in flags[b] else 0.0 for f in FLAGS] for b in ids]))


def fit_predict(tr_text, tr_y, te_text, tr_flags=None, te_flags=None):
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=2, sublinear_tf=True)
    Xtr, Xte = vec.fit_transform(tr_text), vec.transform(te_text)
    if tr_flags is not None:
        Xtr, Xte = hstack([Xtr, tr_flags]).tocsr(), hstack([Xte, te_flags]).tocsr()
    clf = LogisticRegression(C=1.0, max_iter=5000)
    clf.fit(Xtr, tr_y)
    return clf.predict_proba(Xte)[:, 1]


def main():
    W = A.load_world()
    sets = ["dev", "heldout"] + (["heldout2"] if "heldout2" in W else [])
    T = {s: texts(s) for s in sets}
    dev_ids = W["dev"]["ids"]
    y = np.array([1 if W["dev"]["gold"][b] == "investigate" else 0 for b in dev_ids])
    res = {"settings": __doc__.split("사전 고정 설정")[1].strip(), "n_train": len(dev_ids)}
    for variant in ("ML-T", "ML-TF"):
        use_f = variant == "ML-TF"
        out = {}
        # dev 내부: 반복 층화 5겹
        accs = []
        for rep in range(10):
            pred = np.zeros(len(dev_ids))
            for tr, te in StratifiedKFold(5, shuffle=True, random_state=rep).split(dev_ids, y):
                trb = [dev_ids[i] for i in tr]
                teb = [dev_ids[i] for i in te]
                p = fit_predict([T["dev"][b] for b in trb], y[tr], [T["dev"][b] for b in teb],
                                flag_matrix(trb, W["dev"]["flags"]) if use_f else None,
                                flag_matrix(teb, W["dev"]["flags"]) if use_f else None)
                pred[te] = p >= 0.5
            accs.append(float((pred == y).mean()))
        out["dev_cv_acc"] = {"mean": round(100 * sum(accs) / len(accs), 1), "min": round(100 * min(accs), 1),
                             "max": round(100 * max(accs), 1)}
        for s in sets[1:]:
            ids = W[s]["ids"]
            p = fit_predict([T["dev"][b] for b in dev_ids], y, [T[s][b] for b in ids],
                            flag_matrix(dev_ids, W["dev"]["flags"]) if use_f else None,
                            flag_matrix(ids, W[s]["flags"]) if use_f else None)
            pred = {b: ("investigate" if pi >= 0.5 else "approve") for b, pi in zip(ids, p)}
            m = A.metric(pred, W[s]["gold"], ids)
            out[s] = {**m, "vs_rules_plus": A.mcnemar(W[s]["rules_plus"], pred, W[s]["gold"], ids),
                      "layers": {L: A.metric(pred, W[s]["gold"], [b for b in ids if A.layer(W[s]["case"][b]) == L])
                                 for L in ("simple", "complex", "apps")},
                      "bytype": A.bytype(pred, W, s, ids)}
            (HERE / "results").mkdir(exist_ok=True)
            (HERE / "results" / f"ml_pred_{variant}_{s}.json").write_text(json.dumps(pred, ensure_ascii=False, indent=0),
                                                                           encoding="utf-8", newline="\n")
        res[variant] = out
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "ml_baseline.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    L = ["# 기계학습 기준선", ""]
    for v in ("ML-T", "ML-TF"):
        o = res[v]
        L.append(f"## {v}\n- dev 5겹 CV 정확도 평균 {o['dev_cv_acc']['mean']} (범위 {o['dev_cv_acc']['min']}~{o['dev_cv_acc']['max']})")
        for s in sets[1:]:
            m = o[s]
            L.append(f"- {s}: 정확도 {m['acc']} {m['ci']}, 재현율 {m['rec']}, 특이도 {m['spec']}, 누락 {m['fn']}, 조사 {m['flagged']}; "
                     f"R0+ 대비 {m['vs_rules_plus']['diff']} {m['vs_rules_plus']['ci']} p={m['vs_rules_plus']['p']}")
        L.append("")
    (HERE / "results" / "ml_baseline.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
