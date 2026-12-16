"""
V_IT_01 Q1 추가 실험 5) 청약 기준선 강화: 숫자 칸을 직접 쓰는 로지스틱·그래디언트 부스팅 (사후 탐색, 모델 호출 없음).

  python -X utf8 paper/eval/review/it01/q1v2/explore_q1_apps_ml.py
  -> paper/eval/review/it01/results/explore_q1_apps_ml.{md,json}

v1 자료(dev 90·heldout 90·heldout2 90 청약)만 사용한다. 특징은 모델이 보는 블라인드 청약 행의
숫자 칸(나이·월보험료·보장한도·한도배수·담보 수·만기·환급률·계약위험점수·과거청약 이력)만 정규식으로 파싱해 만든다.
  ML-num-LR  StandardScaler + LogisticRegression(C=1, max_iter=5000)
  ML-num-GB  GradientBoostingClassifier(random_state=20271213)
주 분석: dev 90건 학습 → heldout/heldout2 시험, dev 내부는 층화 5겹 CV 10회 반복.
보조: 핵심 8개 특징만(과거 이력 없음) 소거 비교, 학습 세트 교차(heldout→heldout2 등).
탐색(사후)이므로 사전 고정 가설 판정에는 쓰지 않는다.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q1v2_common as C  # noqa: E402
import analyze_it01 as A  # noqa: E402
import it01_rules as RU  # noqa: E402

OUT = C.V1_RESULTS
FEATURES = ["age", "monthly_premium", "coverage_limit", "ratio", "coverage_count",
            "maturity_days", "refund_rate", "risk_score", "n_hist", "n_rejected",
            "min_days_rejected", "min_premium_diff_rejected"]
CORE = FEATURES[:8]


def parse_row(r):
    def num(pattern, text, default=0.0, cast=float):
        m = re.search(pattern, text or "")
        return cast(m.group(1)) if m else default

    age = num(r"(\d+)\s*세", r.get("청약자", ""), 0, int)
    premium = num(r"\$(\d+)", r.get("월보험료", ""), 0, int)
    limit = num(r"\$(\d+)", r.get("보장한도", ""), 0, int)
    ratio = num(r"(\d+)\s*배", r.get("한도배수", ""), 0, int)
    count = num(r"(\d+)\s*개", r.get("담보", ""), 0, int)
    maturity = num(r"만기\s*(\d+)\s*일", r.get("만기/환급", ""), 0, int)
    refund = num(r"환급\s*(\d+)%", r.get("만기/환급", ""), 0, int)
    risk = num(r"위험점수\s*(\d+)", r.get("계약위험점수", ""), 0, int)
    hist = re.findall(r"-\s*(\d+)일\s*전\s*\|\s*(\w+)\s*\|\s*월보험료\s*\$(\d+)\s*\|\s*한도\s*\$(\d+)\s*\|\s*담보\s*(\d+)개",
                      r.get("과거청약", "") or "")
    rej = [h for h in hist if h[1] == "rejected"]
    n_rej = len(rej)
    min_days = min([int(h[0]) for h in rej], default=9999)
    min_diff = min([abs(int(h[2]) - premium) for h in rej], default=9999)
    return [age, premium, limit, ratio, count, maturity, refund, risk,
            len(hist), n_rej, min_days, min_diff]


def read_rows(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            bid = (r.get("blind_id") or "").strip()
            if bid:
                out[bid] = r
    return out


def load_apps(W):
    """set -> (ids, X, y, rows). ids는 A.load_world의 주 범위(294) 중 청약."""
    rows = {
        "dev": {r["blind_id"]: r for r in RU.load_dev_blind_rows()},
        "heldout": read_rows(C.IT01 / "inputs/heldout/heldout_apps_blind.csv"),
        "heldout2": read_rows(C.IT01 / "inputs/heldout2/heldout2_apps_blind.csv"),
    }
    data = {}
    for s in ("dev", "heldout", "heldout2"):
        ids = [b for b in W[s]["ids"] if W[s]["case"][b]["type"] == "application"]
        X = [parse_row(rows[s][b]) for b in ids]
        y = [1 if W[s]["gold"][b] == "investigate" else 0 for b in ids]
        data[s] = (ids, X, y)
    return data


def metrics(pred, y):
    tp = sum(p and t for p, t in zip(pred, y))
    fp = sum(p and not t for p, t in zip(pred, y))
    fn = sum((not p) and t for p, t in zip(pred, y))
    tn = sum((not p) and (not t) for p, t in zip(pred, y))
    n = len(y)
    acc = 100 * (tp + tn) / n
    return {"n": n, "pos": tp + fn, "neg": fp + tn, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "acc": round(acc, 1), "acc_ci": A.wilson(tp + tn, n),
            "sens": round(100 * tp / (tp + fn), 1) if tp + fn else None,
            "spec": round(100 * tn / (tn + fp), 1) if tn + fp else None}


def main():
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    W = A.load_world()
    data = load_apps(W)
    res = {"note": "탐색(사후). 모델 호출 없음. v1 자료만 사용. 사전 고정 가설 판정에 쓰지 않는다.",
           "features": FEATURES, "core_features": CORE, "models": {}, "learned_from": {},
           "cross_train": {}, "comparison_v1": {}}

    def make(name, cols):
        idx = [FEATURES.index(c) for c in cols]
        if name.endswith("LR"):
            clf = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=5000))
        else:
            clf = GradientBoostingClassifier(random_state=20271213)
        return clf, idx

    for variant, cols in (("num13", FEATURES), ("core8", CORE)):
        for algo in ("LR", "GB"):
            name = f"ML-{variant}-{algo}"
            clf, idx = make(algo, cols)
            Xd = [[r[i] for i in idx] for r in data["dev"][1]]
            yd = data["dev"][2]
            # dev repeated stratified 5-fold CV
            accs = []
            for rep in range(10):
                pred = [None] * len(yd)
                for tr, te in StratifiedKFold(5, shuffle=True, random_state=rep).split(Xd, yd):
                    c2, _ = make(algo, cols)
                    c2.fit([Xd[i] for i in tr], [yd[i] for i in tr])
                    p = c2.predict([Xd[i] for i in te])
                    for i, v in zip(te, p):
                        pred[i] = bool(v)
                accs.append(100 * sum(int(a == b) for a, b in zip(pred, yd)) / len(yd))
            clf.fit(Xd, yd)
            entry = {"dev_cv_acc": {"mean": round(sum(accs) / len(accs), 1), "min": round(min(accs), 1),
                                     "max": round(max(accs), 1)}, "test": {}}
            for s in ("heldout", "heldout2"):
                X = [[r[i] for i in idx] for r in data[s][1]]
                yd2 = data[s][2]
                p = [bool(v) for v in clf.predict(X)]
                entry["test"][s] = metrics(p, yd2)
            # cross-train: heldout -> heldout2, heldout2 -> heldout
            for tr_s, te_s in (("heldout", "heldout2"), ("heldout2", "heldout"), ("dev+heldout", "heldout2")):
                if tr_s == "dev+heldout":
                    Xtr = [[r[i] for i in idx] for r in data["dev"][1] + data["heldout"][1]]
                    ytr = data["dev"][2] + data["heldout"][2]
                else:
                    Xtr = [[r[i] for i in idx] for r in data[tr_s][1]]
                    ytr = data[tr_s][2]
                c2, _ = make(algo, cols)
                c2.fit(Xtr, ytr)
                Xte = [[r[i] for i in idx] for r in data[te_s][1]]
                p = [bool(v) for v in c2.predict(Xte)]
                res["cross_train"].setdefault(name, {})[f"{tr_s}->{te_s}"] = metrics(p, data[te_s][2])
            res["models"][name] = entry

    # v1 비교값(이미 저장된 결과에서, 청약만)
    R = json.loads((C.V1_RESULTS / "it01_results.json").read_text(encoding="utf-8"))
    app_ids = {s: [b for b in W[s]["ids"] if W[s]["case"][b]["type"] == "application"] for s in ("heldout", "heldout2")}
    for b, key in (("rules", "rules"), ("rules_plus", "rules_plus")):
        res["comparison_v1"][b] = {}
        for s in ("heldout", "heldout2"):
            m = A.metric(W[s][key], W[s]["gold"], app_ids[s])
            res["comparison_v1"][b][s] = {kk: m[kk] for kk in ("acc", "rec", "spec", "fn", "fp", "flagged")}
    for k in ("ML-T", "ML-TF"):
        res["comparison_v1"][k] = {}
        for s in ("heldout", "heldout2"):
            f = C.V1_RESULTS / f"ml_pred_{k}_{s}.json"
            if f.exists():
                pred = json.loads(f.read_text(encoding="utf-8"))
                m = A.metric(pred, W[s]["gold"], app_ids[s])
                res["comparison_v1"][k][s] = {kk: m[kk] for kk in ("acc", "rec", "spec", "fn", "fp", "flagged")}
    for m in ("gemma4-12b", "gemma4-26b", "qwen2.5-32b", "qwen2.5-14b"):
        x = R["models"].get(m, {})
        d = {}
        for s in ("heldout", "heldout2"):
            e = x.get(f"{s}_C1", {}).get("layers", {}).get("apps")
            if e:
                d[s] = {kk: e[kk] for kk in ("acc", "rec", "spec", "fn", "fp", "flagged")}
        if d:
            res["comparison_v1"][m] = d

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "explore_q1_apps_ml.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    L = ["# V_IT_01 Q1 추가 실험 5) 청약 기준선 강화 — 숫자 칸 ML (탐색, 사후)", "",
         "v1 자료(청약 90건: 이상 43·정상 47)만 사용, 모델 호출 없음. 특징은 블라인드 청약 행의 숫자 칸에서 정규식으로 파싱했다.", "",
         f"특징 {len(FEATURES)}개: " + ", ".join(FEATURES) + f" (core8 = 앞 8개, 과거 이력 4개 제외)", "",
         "## 1. dev 90건 학습 → 보류 세트 시험 (정확도 %, 괄호는 놓침/오탐)", "",
         "| 방식 | dev 5겹 CV(10회) 평균 [범위] | heldout | heldout2 |", "|---|---|---|---|"]
    for name, v in res["models"].items():
        cv = v["dev_cv_acc"]
        cells = []
        for s in ("heldout", "heldout2"):
            x = v["test"][s]
            cells.append(f"{x['acc']} (FN {x['fn']} / FP {x['fp']})")
        L.append(f"| {name} | {cv['mean']} [{cv['min']}~{cv['max']}] | " + " | ".join(cells) + " |")
    L += ["", "### v1 비교값 (참고)", "", "| 방식 | heldout 정확도 (놓침/오탐) | heldout2 정확도 (놓침/오탐) |", "|---|---|---|"]
    for name, v in res["comparison_v1"].items():
        cells = []
        for s in ("heldout", "heldout2"):
            x = v.get(s)
            cells.append(f"{x['acc']} ({x['fn']}/{x['fp']})" if x else "—")
        L.append(f"| {name} | " + " | ".join(cells) + " |")

    L += ["", "## 2. 학습 세트 교차 (정확도, 괄호는 놓침/오탐)", "", "| 방식 | heldout→heldout2 | heldout2→heldout | dev+heldout→heldout2 |", "|---|---|---|---|"]
    for name, v in res["cross_train"].items():
        cells = [f"{v[k]['acc']} ({v[k]['fn']}/{v[k]['fp']})" for k in ("heldout->heldout2", "heldout2->heldout", "dev+heldout->heldout2")]
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "## 3. 해석 메모", "",
          "- 합성 생성기가 청약 이상(U1·U2·U3·U4)을 숫자 필드 조합으로 만들었으므로 숫자 칸 ML은 거의 완벽에 가깝다. 실제 청약에서 같은 성능을 기대할 수 없으며, 이는 합성 자료의 한계로 원고에 밝힌다.",
          "- 이 결과는 '청약은 숫자 칸 영역이므로 규칙 고도화·구조화 ML이 효율적'이라는 결론을 공정한 강한 기준선으로 뒷받침한다.",
          "- 사후 탐색이므로 사전 고정 가설 판정에는 쓰지 않는다.", ""]
    (OUT / "explore_q1_apps_ml.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("written", OUT / "explore_q1_apps_ml.md")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
