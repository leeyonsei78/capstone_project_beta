"""Local-only, resumable v2 batch: validate smoke outputs, then 2 models x 180 cases x 3 conditions.

Run with python -u paper/eval/review/run_local_terms_batch.py. No paid API calls.
Progress: results/terms_v2_local/status.json; final/partial report: report.md.
Create results/terms_v2_local/STOP to stop after the current request. Remove it to resume.
"""
import hashlib
import json
import os
import platform
import shutil
import sys
import time
import traceback
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen, Request

import run_advisor as RA
import run_terms as RT
import score_terms as ST

HERE = Path(__file__).parent
ROOT = RT.RESULTS
MODELS = ("deepseek-r1-16k:latest", "qwen14b-16k:latest")
BASE_URL = "http://127.0.0.1:11434/v1"
SETTINGS = {"max_tokens": 4096, "temperature": 0, "seed": 20261117}


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def local_json(route, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request("http://127.0.0.1:11434" + route, data=data,
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def prepare_manifest(cases):
    installed = {m["name"]: m for m in local_json("/api/tags")["models"]}
    metadata = {}
    for model in MODELS:
        tag = model if ":" in model else model + ":latest"
        if tag not in installed:
            raise RuntimeError(f"Required local model is missing: {tag}")
        info = local_json("/api/show", {"model": model})
        metadata[model] = {"digest": installed[tag]["digest"], "details": info.get("details"),
                           "parameters": info.get("parameters"), "model_info": info.get("model_info"),
                           "template": info.get("template"), "capabilities": info.get("capabilities")}
    sources = [p for p in HERE.glob("*.py") if not p.name.startswith("test_")] + [
        RT.CASES, HERE / "Modelfile.deepseek-r1-16k"]
    hashes = {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    spec = {"protocol": RT.PROTOCOL, "models": metadata, "settings": SETTINGS, "base_url": BASE_URL,
            "conditions": list(ST.CONDS), "reps": 1, "cases": len(cases), "source_sha256": hashes,
            "ollama_version": local_json("/api/version")}
    path = ROOT / "manifest.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8"))["spec"] != spec:
            raise RuntimeError("Protocol/source/model changed. Preserve this run and use a new versioned directory.")
    else:
        frozen = ROOT / "frozen_source"
        for source in sources:
            dest = frozen / source.relative_to(HERE)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest)
        write_json(path, {"created_at_utc": now(), "python": sys.version, "platform": platform.platform(),
                          "spec": spec})


def report(cases):
    by_id = {c["case_id"]: c for c in cases}
    lines = ["# Local terms v2 run", "", f"Updated (UTC): {now()}", "",
             "Corrected categorical prompt; 25% and 50% are both reduced payment. This does NOT score exact amounts.",
             "One run per model/condition, temperature=0, seed=20261117, output budget=4096, local Ollama only.",
             "Legacy GPT/Qwen runs used another prompt and decoding settings; do not pool them with this experiment.",
             "T1/T2 differ in wording, length AND potentially relevant content; this is not an isolated format effect.",
             "Abstentions and invalid outputs count as incorrect. Rates are over synthetic cases, not real claims.", "",
             "## Completion and output quality", "", "| Model | Condition | Saved / planned | Status counts |",
             "|---|---|---|---|"]
    runs = {}
    for model in MODELS:
        runs[model] = ST.load(model, by_id, ROOT)
        for cond in ST.CONDS:
            rows = runs[model].get(cond, [])
            statuses = dict(Counter(r.get("status", "unknown") for r in rows))
            lines.append(f"| {model} | {cond} | {len(rows)} / {len(cases)} | {statuses} |")
    lines += ["", "## Descriptive results (partial rows are not final estimates)", "", ST.build(MODELS, ROOT)]
    lines += ["", "## Accuracy by expected rule (not a causal attribution of model errors)", "",
              "| Model | Condition | Expected rule | Correct / n |", "|---|---|---|---|"]
    for model, conditions in runs.items():
        for cond, rows in conditions.items():
            groups = defaultdict(list)
            for row in rows:
                groups[by_id[row["case_id"]]["expected_reason"]].append(row)
            for reason, group in sorted(groups.items()):
                correct = sum(r["decision"] == r["expected"] for r in group)
                lines.append(f"| {model} | {cond} | {reason} | {correct} / {len(group)} |")
    (ROOT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def result_path(model, cond, case, smoke=False):
    base = ROOT / "smoke" if smoke else ROOT
    directory = base / model.replace(":", "-").replace("/", "-") / cond
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{case['case_id']}__r1.json"


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    lock = ROOT / "batch.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"Batch lock exists; check PID before resuming: {lock}")
    with os.fdopen(fd, "w") as stream:
        stream.write(str(os.getpid()))
    state = {"pid": os.getpid(), "started_at_utc": now(), "state": "preparing", "completed": 0,
             "planned": 1080}
    cases = []
    try:
        cases = json.loads(RT.CASES.read_text(encoding="utf-8"))
        state["planned"] = len(cases) * len(MODELS) * len(ST.CONDS)
        prepare_manifest(cases)
        client = RA.get_client(BASE_URL)
        # Longest input for A/B/C, plus the formerly contradictory 25%-payment case.
        # Selection and passing criteria depend on format/completion, never correctness.
        smoke_jobs = [("T2", next(c for c in cases if c["profile"] == profile)) for profile in "ABC"]
        smoke_jobs.append(("T1", next(c for c in cases if c["expected_ratio"] == .25)))
        for model in MODELS:
            for cond, case in smoke_jobs:
                if (ROOT / "STOP").exists():
                    state["state"] = "stopped"
                    return
                state.update(state="smoke", model=model, condition=cond, case_id=case["case_id"], updated_at_utc=now())
                write_json(ROOT / "status.json", state)
                dest = result_path(model, cond, case, smoke=True)
                RT.run_one(client, model, case, cond, 1, dest.parent, **SETTINGS)
                rec = json.loads(dest.read_text(encoding="utf-8"))
                print(f"SMOKE {model} {cond} {case['case_id']} status={rec['status']} seconds={rec['elapsed_sec']:.1f}", flush=True)
                if rec["status"] != "ok":
                    raise RuntimeError(f"Smoke output failed completion/format validation: {dest}")
        state["smoke_passed"] = True
        failures = 0
        for model in MODELS:
            for cond in ST.CONDS:
                for case in cases:
                    if (ROOT / "STOP").exists():
                        state["state"] = "stopped"
                        return
                    state.update(state="running", model=model, condition=cond, case_id=case["case_id"], updated_at_utc=now())
                    write_json(ROOT / "status.json", state)
                    dest = result_path(model, cond, case)
                    RT.run_one(client, model, case, cond, 1, dest.parent, **SETTINGS)
                    rec = json.loads(dest.read_text(encoding="utf-8"))
                    state["completed"] += 1
                    print(f"{state['completed']}/{state['planned']} {model} {cond} {case['case_id']} "
                          f"status={rec['status']} seconds={rec['elapsed_sec']:.1f}", flush=True)
                    failures = failures + 1 if rec["status"] in {"error", "empty", "truncated"} else 0
                    if failures >= 3:
                        raise RuntimeError("Three consecutive transport/empty/truncated outputs; batch halted for inspection.")
                report(cases)
        state["state"] = "completed"
    except Exception as exc:
        state.update(state="failed", error=str(exc))
        traceback.print_exc()
    finally:
        state["updated_at_utc"] = now()
        write_json(ROOT / "status.json", state)
        try:
            if cases:
                report(cases)
        finally:
            lock.unlink(missing_ok=True)
    if state["state"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
