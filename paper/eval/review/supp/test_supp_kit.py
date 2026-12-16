"""Offline tests for the V9.1 supplementary kit. No Ollama, no network, no model calls.

A fake `/api/chat` returns syntactically valid but arbitrary labels, so the transport, audit,
resume, export and analysis paths can be exercised on a machine without a GPU. The fake labels
carry no scientific meaning.

  python -m pytest -q paper/eval/review/supp/test_supp_kit.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW))
sys.path.insert(0, str(HERE))

import analyze_supp_models as analyze          # noqa: E402
import evaluate_v9 as ev                       # noqa: E402
import gen_supp_seed_cases as gen              # noqa: E402
import recompute_agent_vs_rules as archive     # noqa: E402
import run_supp_local_raters as runner         # noqa: E402
import validate_supp_local_raters as validate   # noqa: E402

FROZEN = REVIEW / "cases"
SENTINEL = "\u2063"    # an unexpected character, so a stripped block can be detected


def fake_labels(batch, inverted=False):
    out = []
    for index, case in enumerate(batch):
        label = "investigate" if (index % 2 == 0) != inverted else "approve"
        out.append([case["id"], label, 3, "가짜 판정"])
    return json.dumps({"labels": out}, ensure_ascii=False)


def install_fake_ollama(monkeypatch, bad_batch=None):
    calls = {"chat": 0, "models": []}

    def fake_http_json(host, path, payload=None, timeout=None):
        if path == "/api/version":
            return {"version": "fake-0.0"}
        if path == "/api/tags":
            return {"models": [{"name": "fake:1b", "digest": "deadbeef", "size": 1,
                                "details": {"parameter_size": "1B"}}]}
        if path == "/api/chat":
            if not payload.get("messages"):
                return {"done": True}
            calls["chat"] += 1
            batch = json.loads(payload["messages"][-1]["content"])
            if bad_batch is not None and batch[0]["id"] == bad_batch:
                return {"message": {"role": "assistant", "content": "not json at all"},
                        "done": True}
            text = f"{SENTINEL}<think>reasoning that must not leak</think>\n" + fake_labels(batch)
            return {"message": {"role": "assistant", "content": text}, "done": True,
                    "prompt_eval_count": 100, "eval_count": 50, "done_reason": "stop"}
        raise AssertionError(f"unexpected path {path}")

    monkeypatch.setattr(runner, "http_json", fake_http_json)
    return calls


# ── inputs ───────────────────────────────────────────────────────────────────
def test_load_cases_rebuilds_314_rows():
    dataset_id, rows, hashes = runner.load_cases(FROZEN)
    assert dataset_id == "ba8fa95bcf83"
    assert len(rows) == 314 == len({r["id"] for r in rows})
    assert sum(r["id"].startswith("RX") for r in rows) == 74
    assert sum(r["type"] == "apps" for r in rows) == 90
    assert set(hashes) == set(runner.SHEETS)


def test_rebuilt_rows_equal_archived_requests():
    _, rows, _ = runner.load_cases(FROZEN)
    report = runner.verify_against_audit(FROZEN, rows)
    for rater in ("qwen", "deepseek"):
        assert report[rater]["available"] is True
        assert report[rater]["batches"] == 32
        assert report[rater]["same_id_set"] is True
        assert report[rater]["fact_mismatches"] == []
        assert report[rater]["same_system_prompt"] is True


def test_order_is_fixed_across_models():
    # every model run reloads the same rows in the same order before the shared shuffle
    first = [r["id"] for r in runner.ordered_rows(runner.load_cases(FROZEN)[1])]
    second = [r["id"] for r in runner.ordered_rows(runner.load_cases(FROZEN)[1])]
    assert first == second                      # same loader order and key -> same batches


# ── parsing ──────────────────────────────────────────────────────────────────
def test_strip_thinking_and_parse():
    text = "<think>hidden" + SENTINEL + "</think>\n" + '{"labels": [["A1", "approve", 3, "x"]]}'
    stripped, removed = runner.strip_thinking(text)
    assert SENTINEL not in stripped and "hidden" not in stripped and removed > 0
    assert runner.extract_json(stripped)["labels"][0][0] == "A1"
    # prose outside the block is left alone: only the reasoning block is dropped
    kept, _ = runner.strip_thinking("prefix" + SENTINEL + "<think>x</think>tail")
    assert kept == "prefix" + SENTINEL + "tail"


def test_extract_json_tolerates_code_fence_and_prose():
    payload = {"labels": [["A1", "approve", 3, "x"]]}
    assert runner.extract_json("```json\n" + json.dumps(payload) + "\n```") == payload
    assert runner.extract_json("Here you go " + json.dumps(payload) + " ok") == payload


def test_normalize_rejects_wrong_count():
    ids = ["A1"]
    with pytest.raises(AssertionError):
        runner.normalize_labels({"labels": [["A1", "maybe", 3, "x"]]}, ids)
    with pytest.raises(AssertionError):
        runner.normalize_labels({"labels": [["A1", "approve", 3, "x"], ["A2", "approve", 3, "y"]]}, ids)


# ── runner end to end on the fake host ───────────────────────────────────────
def test_run_writes_audit_export_and_resumes_without_new_calls(tmp_path, monkeypatch):
    calls = install_fake_ollama(monkeypatch)
    out = tmp_path / "out"
    runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    export = json.loads((out / "rater_fake_1b.json").read_text(encoding="utf-8"))
    assert export["provenance"]["complete"] is True
    assert len(export["labels"]) == 240 and len(export["complex_labels"]) == 74
    assert export["rater"]["id"] == "AI_SUPP_FAKE_1B"
    assert export["provenance"]["model_details"]["digest"] == "deadbeef"
    assert len(list((out / "audit" / "fake_1b").glob("batch_*.json"))) == 32
    log = json.loads((out / "audit" / "fake_1b" / "run_log.json").read_text(encoding="utf-8"))
    assert log["complete"] is True and log["labels"] == 314
    first_round = calls["chat"]
    assert first_round == 32

    # resume: every batch is reused, so the model is not asked again for any label batch
    runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    assert calls["chat"] == first_round              # the keep_alive release call has no messages


def test_export_reads_back_through_the_v9_loader(tmp_path, monkeypatch):
    install_fake_ollama(monkeypatch)
    out = tmp_path / "out"
    runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    keys = archive.load("blind_key.json") | archive.load("blind_key_complex.json")
    dataset_id, preds = ev.match_saved_export(out / "rater_fake_1b.json", keys)
    assert dataset_id == "ba8fa95bcf83"
    assert set(preds) == {c["case_id"] for c in archive.CASES_ALL}
    assert set(preds.values()) <= {"approve", "investigate"}


def test_unparseable_batch_is_kept_and_aborts(tmp_path, monkeypatch):
    _, rows, _ = runner.load_cases(FROZEN)
    first_id = runner.ordered_rows(rows)[0]["id"]
    install_fake_ollama(monkeypatch, bad_batch=first_id)
    out = tmp_path / "out"
    with pytest.raises(SystemExit):
        runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    failures = list((out / "audit" / "failures").glob("fake_1b_000.json"))
    assert failures, "the rejected batch must be preserved for inspection"
    assert not (out / "audit" / "fake_1b" / "batch_000.json").exists()


def test_supplementary_exports_are_committable():
    """Predictions and raw responses may be published; answer keys and human labels never are."""
    text = (FROZEN / ".gitignore").read_text(encoding="utf-8")
    assert "rater_results/*" in text
    assert "!rater_results/v9_1_supp_models/" in text


def test_validator_accepts_a_complete_run(tmp_path, monkeypatch):
    install_fake_ollama(monkeypatch)
    out = tmp_path / "out"
    runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    report = validate.validate_model("fake_1b", FROZEN, out, 10)
    assert report["labels"] == 314 and report["batches"] == 32
    assert report["counts"]["approve"] + report["counts"]["investigate"] == 314


def test_validator_rejects_a_changed_request(tmp_path, monkeypatch):
    install_fake_ollama(monkeypatch)
    out = tmp_path / "out"
    runner.run_model("fake:1b", "fake_1b", "http://fake", FROZEN, out, 10, 2, False)
    path = out / "audit" / "fake_1b" / "batch_000.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["request"]["options"]["temperature"] = 0.7      # a different condition must not pass
    path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(SystemExit):
        validate.validate_model("fake_1b", FROZEN, out, 10)


# ── seed generator ───────────────────────────────────────────────────────────
def test_seed_generator_refuses_the_frozen_directory(tmp_path):
    with pytest.raises(SystemExit):
        gen.check_target(FROZEN)
    with pytest.raises(SystemExit):
        gen.check_target(FROZEN / "nested")
    (tmp_path / "busy").mkdir()
    (tmp_path / "busy" / "x").write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit):
        gen.check_target(tmp_path / "busy")


def test_seed_generator_output_shape(tmp_path):
    target = tmp_path / "seed_1"
    target.mkdir()
    manifest = gen.generate(1, target)
    assert manifest["counts"] == {"basic_claims": 150, "applications": 90,
                                  "complex_claims": 74, "total": 314}
    _, rows, _ = runner.load_cases(target)          # the same loader accepts a seed set
    assert len(rows) == 314
    assert set(manifest["withheld_answer_files_sha256"]) == set(gen.ANSWER_FILES)
    assert all(len(v) == 64 for v in manifest["withheld_answer_files_sha256"].values())
    gitignore = (target / ".gitignore").read_text(encoding="utf-8")
    assert "cases_*.json" in gitignore and "blind_key*.json" in gitignore


# ── analysis reproduces V9 ───────────────────────────────────────────────────
def test_analysis_reproduces_v9_primary_numbers(tmp_path):
    keys = analyze.blind_keys()
    proxy = FROZEN / "rater_results" / "ai_proxy_20261119"
    exports = {"qwen14b-16k (archived)": analyze.load_export(proxy / "rater_qwen.json", keys)}
    report = analyze.build({}, exports)
    metrics = report["metrics_294"]
    assert metrics["R0 legacy rules"]["correct"] == 182
    assert metrics["R1 structured rules"]["correct"] == 259
    assert metrics["R2 R1 + family lexicon"]["correct"] == 282
    assert metrics["gpt-5.5 (archived C1 blind)"]["correct"] == 213
    assert metrics["qwen14b-16k (archived)"]["correct"] == 160
    assert report["confirmatory_vs_R2"]["family_size"] == 1
    assert "Accuracy, recall and specificity" in analyze.to_markdown(report)


def test_incomplete_export_is_excluded_not_imputed(tmp_path):
    keys = analyze.blind_keys()
    proxy = FROZEN / "rater_results" / "ai_proxy_20261119"
    partial = json.loads((proxy / "rater_qwen.json").read_text(encoding="utf-8"))
    partial["labels"] = dict(list(partial["labels"].items())[:100])
    partial["provenance"]["complete"] = False
    path = tmp_path / "rater_partial.json"
    path.write_text(json.dumps(partial, ensure_ascii=False), encoding="utf-8")
    report = analyze.build({}, {"partial": analyze.load_export(path, keys)})
    assert report["models"] == []
    assert report["incomplete_or_excluded"][0]["arm"] == "partial"
