"""
V_IT_01 Q1 추가 실험 6) 다중 시드 재생성 — 새 시드 2개 세트 생성기. 모델 호출 없음, 결정적.

  python -X utf8 paper/eval/review/it01/q1v2/make_seed_v2.py
  -> paper/eval/review/it01/q1v2/inputs/seeds/seedA, seedB

같은 생성기(gen_cases.py + gen_complex_cases.py, 원래 치료설명 템플릿)로 새 시드 2개를 뽑는다.
  seedA: 청구·청약 20351115, 복잡 청구 20351116
  seedB: 청구·청약 20361115, 복잡 청구 20361116
각 세트 314건(주 범위 294: A3 20건 제외). 정답은 생성기 설계 라벨이다.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import q1v2_common as C  # noqa: E402
import it01_rules as RU  # noqa: E402
import prepare_it01 as PR  # noqa: E402
import gen_cases as G  # noqa: E402
import gen_complex_cases as GX  # noqa: E402

OUT = C.INPUTS / "seeds"
SETS = {
    "seedA": {"claims_seed": C.SEED_A_CLAIMS, "complex_seed": C.SEED_A_COMPLEX,
              "prefixes": ("UA", "UB", "UC"), "case_prefix": "S1-"},
    "seedB": {"claims_seed": C.SEED_B_CLAIMS, "complex_seed": C.SEED_B_COMPLEX,
              "prefixes": ("VA", "VB", "VC"), "case_prefix": "S2-"},
}


def build(name, cfg):
    claims, apps = G.generate(cfg["claims_seed"])
    cx = GX.generate(cfg["complex_seed"])
    for c in claims + apps + cx:
        c["case_id"] = cfg["case_prefix"] + c["case_id"]
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    rng = random.Random(cfg["claims_seed"] + 1)
    rc, kc = PR.blind(claims, PR.claim_cells, cfg["prefixes"][0], rng)
    ra, ka = PR.blind(apps, PR.app_cells, cfg["prefixes"][1], rng)
    rx, kx = PR.blind(cx, PR.cx_cells, cfg["prefixes"][2], rng)
    PR.write_csv(d / f"{name}_claims_blind.csv", PR.CLAIM_HEAD, rc)
    PR.write_csv(d / f"{name}_apps_blind.csv", PR.APP_HEAD, ra)
    PR.write_csv(d / f"{name}_claims_complex_blind.csv", PR.CLAIM_HEAD, rx)
    allc = claims + apps + cx
    key = {**kc, **ka, **kx}
    (d / f"{name}_cases.json").write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (d / f"{name}_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    by = {c["case_id"]: c for c in allc}
    flags = {b: sorted(RU.flags(by[cid])) for b, cid in key.items()}
    (d / f"{name}_rule_flags.json").write_text(json.dumps(flags, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    main_ids = [b for b in key if by[key[b]]["anomaly"] != "A3"]
    return {
        "name": name, "seeds": {"claims_apps": cfg["claims_seed"], "complex": cfg["complex_seed"]},
        "n_cases": len(allc), "n_main_scope": len(main_ids),
        "by_label": dict(Counter(c["label"] for c in allc)),
        "by_anomaly": dict(Counter(c["anomaly"] for c in allc)),
        "rules_plus_acc_main": round(100 * sum(RU.decide(by[key[b]]) == by[key[b]]["label"] for b in main_ids) / len(main_ids), 1),
        "files_sha256": C.manifest_hashes([p for p in d.glob("*") if p.is_file()], d),
    }


def main():
    meta = {"sets": {}}
    for name, cfg in SETS.items():
        meta["sets"][name] = build(name, cfg)
    (OUT / "seeds_manifest.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: {kk: v[kk] for kk in ("seeds", "n_cases", "n_main_scope", "rules_plus_acc_main")} for k, v in meta["sets"].items()}, ensure_ascii=False))
    print("->", OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
