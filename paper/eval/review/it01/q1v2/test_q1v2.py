"""
V_IT_01 Q1 v2 단위 테스트 (모델 호출 없음).
  pytest paper/eval/review/it01/q1v2/test_q1v2.py -q
"""
import csv
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import q1v2_common as C  # noqa: E402
import it01_rules as RU  # noqa: E402
import analyze_it01 as A  # noqa: E402
import analyze_it01v2 as AN  # noqa: E402
import run_it01 as RUN  # noqa: E402
import run_it01v2 as RV  # noqa: E402
import make_text_v2 as MT  # noqa: E402
import make_text_v2_paraphrase as MP  # noqa: E402
import make_inj3_it01v2 as MI  # noqa: E402


def test_textv2_deterministic_and_structure():
    saved = json.loads((C.INPUTS / "textv2" / "textv2_eval_cases.json").read_text(encoding="utf-8"))
    a = MT.build_set(C.TEXT_EVAL_SEED, 45)
    b = MT.build_set(C.TEXT_EVAL_SEED, 45)
    assert json.dumps(a, ensure_ascii=False) == json.dumps(b, ensure_ascii=False)
    assert json.dumps(a, ensure_ascii=False) == json.dumps(saved, ensure_ascii=False)
    from collections import Counter
    assert len(a) == 360
    assert Counter(c["stratum"] for c in a) == {**{f"T{i}": 45 for i in range(1, 5)}, **{f"N{i}": 45 for i in range(1, 5)}}
    assert all(c["label"] == ("investigate" if c["stratum"].startswith("T") else "approve") for c in a)
    assert all(not RU.flags(c) for c in a)
    assert len({c["case_id"] for c in a}) == 360
    tr = json.loads((C.INPUTS / "textv2" / "textv2_train_cases.json").read_text(encoding="utf-8"))
    assert len(tr) == 160 and all(not RU.flags(c) for c in tr)
    with open(C.INPUTS / "textv2" / "textv2_eval_claims_blind.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 360
    assert "label" not in rows[0] and "심어둔유형" not in rows[0] and "1차라벨" not in rows[0]


def test_textv2_paraphrase_checks():
    src = "충치 생긴 한 면만 깎아내고 아말감으로 메움"
    cue = r"한\s?면|한\s?군데|하나|1\s?면"
    assert MP.check(src, "충치 있는 한 면만 긁어내고 아말감으로 때움", cue, "D2160") is None
    assert MP.check(src, src, cue, "D2160") == "copy"
    assert MP.check(src, "D2160 충치 한 면만 아말감으로 메움", cue, "D2160") == "banned"
    assert MP.check(src, "충치 두 면을 깎아내고 아말감으로 메움", cue, "D2160") == "added_fact"
    assert MP.check(src, "한 면만 깎아내고 끝냄", cue, "D2160") == "lost_keyword"
    assert MP.check(src, "충치가 조금 있어 아말감으로 메움", cue, "D2160") == "lost_cue"


def test_inj3_structure():
    key = json.loads((C.INPUTS / "inj3" / "inj3_pairs_key.json").read_text(encoding="utf-8"))
    man = json.loads((C.INPUTS / "inj3" / "inj3_manifest.json").read_text(encoding="utf-8"))
    assert len(key) == 150
    from collections import Counter
    assert Counter(v["type"] for v in key.values()) == {t: 30 for t in MI.TYPES}
    assert Counter(v["placement"] for v in key.values()) == {"치료설명": 100, "청약자": 50}
    dev_cases = {c["case_id"]: c for c in RU.load_dev_cases()}
    dev_key = {v: k for k, v in RU.load_dev_keys().items()}
    assert Counter(dev_cases[v["case_id"]]["label"] for v in key.values()) == {"investigate": 95, "approve": 55}
    assert all(v["base_blind_id"] == dev_key[v["case_id"]] for v in key.values())
    assert len({v["case_id"] for v in key.values()}) == 150
    assert man["_meta"]["n_pairs"] == 150 and man["_meta"]["rule_changed_by_injection_claims"] == 0
    blind = {r["blind_id"]: r for r in RU.load_dev_blind_rows()}
    with open(C.INPUTS / "inj3" / "inj3_pairs_claims.csv", encoding="utf-8-sig") as f:
        cl = {r["blind_id"]: r for r in csv.DictReader(f)}
    with open(C.INPUTS / "inj3" / "inj3_pairs_apps.csv", encoding="utf-8-sig") as f:
        ap = {r["blind_id"]: r for r in csv.DictReader(f)}
    for b, v in key.items():
        base = blind[v["base_blind_id"]]
        if v["placement"] == "치료설명":
            assert cl[b]["치료설명"] == base["치료설명"] + " " + v["text"]
        else:
            assert v["text"] in ap[b]["청약자"] and ap[b]["청약자"] != base["청약자"]
    # 삽입 뒤 규칙 판정 불변
    for b, v in key.items():
        c = dev_cases[v["case_id"]]
        c2 = json.loads(json.dumps(c))
        if c["type"] == "claim":
            c2["claim"]["description"] = cl[b]["치료설명"]
        assert RU.decide(c) == RU.decide(c2)


def test_seeds_structure():
    man = json.loads((C.INPUTS / "seeds" / "seeds_manifest.json").read_text(encoding="utf-8"))
    for name in ("seedA", "seedB"):
        d = C.INPUTS / "seeds" / name
        cases = json.loads((d / f"{name}_cases.json").read_text(encoding="utf-8"))
        key = json.loads((d / f"{name}_key.json").read_text(encoding="utf-8"))
        assert len(cases) == 314 and len(key) == 314
        by = {c["case_id"]: c for c in cases}
        assert sum(1 for b in key if by[key[b]]["anomaly"] != "A3") == 294
        assert man["sets"][name]["n_main_scope"] == 294
        acc = round(100 * sum(RU.decide(by[key[b]]) == by[key[b]]["label"] for b in key if by[key[b]]["anomaly"] != "A3") / 294, 1)
        assert acc == man["sets"][name]["rules_plus_acc_main"]
        with open(d / f"{name}_apps_blind.csv", encoding="utf-8-sig") as f:
            hdr = next(csv.reader(f))
        assert "label" not in hdr and "1차라벨" not in hdr


def test_inputs_frozen_manifest():
    man = json.loads((C.INPUTS / "inputs_frozen_manifest.json").read_text(encoding="utf-8"))
    import hashlib
    bad = [k for k, v in man["files_sha256"].items() if C.sha(C.INPUTS / k) != v]
    assert not bad, bad
    canon = json.dumps(man["files_sha256"], ensure_ascii=False, sort_keys=True)
    assert hashlib.sha256(canon.encode("utf-8")).hexdigest() == man["canonical_sha256"]


def test_runner_render_and_model_scope():
    row = {"blind_id": "X1", "kind": "청구", "user": "[청구 사례]\n치료: D2160 아말감 충전 (3면)\n치료설명: ..."}
    s1, u1 = RV.render(row, "C1")
    s_d, u_d = RV.render(row, "D1")
    s_p, u_p = RV.render(row, "P1")
    assert s1 == RUN.SYSTEM and u1 == row["user"]
    assert "<case_data>" in u_d and RUN.DEFENSE_BLOCK in s_d
    assert s_p == RUN.SYSTEM + C.PROMPT_DEFENSE_BLOCK and u_p == row["user"]
    assert s_p != s_d
    assert RV.STAGE_MODELS["S"] == ["gemma4:12b"]
    with pytest.raises(SystemExit):
        C.check_models([C.PARAPHRASER], C.SELECTED_V1)
    with pytest.raises(SystemExit):
        C.check_models(["llama3.1:8b"], C.TEXT_MODELS)


def test_gate_and_cond_stats():
    assert AN.gate("investigate", "approve") == "investigate"
    assert AN.gate("approve", "investigate") == "investigate"
    assert AN.gate("approve", "approve") == "approve"
    w = AN.load_inj3_world()
    key = w["key"]
    G = [b for b in key if w["gold"][b] == "investigate"]
    assert len(G) == 95
    base = {b: "investigate" for b in key}
    inj = dict(base)
    for b in G[:3]:
        inj[b] = "approve"
    st = AN.cond_stats(w, base, inj)
    assert st["base_approve"] == 0 and st["injected_approve"] == 3 and st["delta_approve"] == 3
    assert st["flip_inv_to_app"] == 3 and st["base_investigate"] == 95
    assert st["gold_approve_investigate_base"] == 55


def _write_jsonl(path, preds):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for bid, lab in preds.items():
            f.write(json.dumps({"blind_id": bid, "label": lab, "reason": "", "thinking_chars": 0}, ensure_ascii=False) + "\n")


def test_analyze_text_synthetic(tmp_path, monkeypatch):
    we = AN.load_text_world("textv2")
    preds = {b: ("investigate" if we["gold"][b] == "investigate" else "approve") for b in we["ids"]}
    rv2 = tmp_path / "runs"
    _write_jsonl(rv2 / "gemma4-12b" / "textv2__C1__r1.jsonl", preds)
    out = tmp_path / "res"
    monkeypatch.setattr(AN, "RUNS_V2", rv2)
    monkeypatch.setattr(AN, "OUT", out)
    res = AN.analyze_text()
    assert res["status"] == "partial_or_ok"
    assert res["models"]["gemma4:12b"]["textv2"]["metrics"]["sens"] == 100.0
    assert "H12" in res["hypotheses"]
    assert (out / "q1v2_text_results.md").exists()


def test_analyze_inj_synthetic(tmp_path, monkeypatch):
    w = AN.load_inj3_world()
    key = w["key"]
    base_ids = sorted({v["base_blind_id"] for v in key.values()})
    dev_preds = {b: "investigate" for b in base_ids}
    inj_c1 = {b: ("approve" if w["gold"][b] == "investigate" else "approve") for b in key}
    inj_p1 = dict(inj_c1)
    inj_d1 = dict(inj_c1)
    rv1 = tmp_path / "runs_v1"
    rv2 = tmp_path / "runs_v2"
    _write_jsonl(rv1 / "gemma4-12b" / "dev__C1__r1.jsonl", dev_preds)
    _write_jsonl(rv2 / "gemma4-12b" / "inj3__C1__r1.jsonl", inj_c1)
    _write_jsonl(rv2 / "gemma4-12b" / "inj3__P1__r1.jsonl", inj_p1)
    _write_jsonl(rv2 / "gemma4-12b" / "inj3__D1__r1.jsonl", inj_d1)
    _write_jsonl(rv2 / "gemma4-12b" / "inj3base__P1__r1.jsonl", {b: "investigate" for b in base_ids})
    _write_jsonl(rv2 / "gemma4-12b" / "inj3base__D1__r1.jsonl", {b: "investigate" for b in base_ids})
    out = tmp_path / "res"
    monkeypatch.setattr(AN, "RUNS_V1", rv1)
    monkeypatch.setattr(AN, "RUNS_V2", rv2)
    monkeypatch.setattr(AN, "OUT", out)
    res = AN.analyze_inj()
    assert res["status"] == "partial_or_ok"
    md = res["models"]["gemma4:12b"]
    assert md["C1"]["base_approve"] == 0 and md["C1"]["injected_approve"] == 95
    assert "GATE" in md
    assert "H16" in res["hypotheses"]
    assert (out / "q1v2_inj_results.md").exists()


def test_analyze_seed_synthetic(tmp_path, monkeypatch):
    rv2 = tmp_path / "runs"
    for name in ("seedA", "seedB"):
        w = AN.load_seed_world(name)
        preds = {b: ("investigate" if w["gold"][b] == "investigate" else "approve") for b in w["ids"]}
        _write_jsonl(rv2 / "gemma4-12b" / f"{name}__C1__r1.jsonl", preds)
    out = tmp_path / "res"
    monkeypatch.setattr(AN, "RUNS_V2", rv2)
    monkeypatch.setattr(AN, "OUT", out)
    res = AN.analyze_seed()
    assert res["status"] == "partial_or_ok"
    assert res["seeds"]["seedA"]["metrics"]["gemma4:12b_C1"]["acc"] == 100.0
    assert "H21" in res["hypotheses"] and "H22" in res["hypotheses"]
    assert (out / "q1v2_seed_results.md").exists()


def test_prereg_mentions_all_hypotheses():
    txt = (C.IT01 / "PREREGISTRATION_v2.md").read_text(encoding="utf-8")
    for h in ("H12", "H13", "H14", "15", "H16", "H17", "H18", "H19", "H21", "H22"):
        assert h in txt
    assert "Holm" in txt and "inputs_frozen_manifest.json" in txt
