"""V9.1 supplementary arm: additional open-weight models on the frozen 314-case C1-blind inputs.

Why a new runner (run_ai_blind_raters.py cannot be reused as written)
--------------------------------------------------------------------
`run_ai_blind_raters.py` assembles the 314 rows as "150 claims + 90 applications from
review_blind.html, then 74 complex claims from review_claims_complex_blind.csv". The committed
review_blind.html was later regenerated from all three sheets (dataset_id ba8fa95bcf83) and now
already carries the 74 RX rows, so the old function yields 388 duplicated rows and fails its
`assert len(rows) == 314`. This runner keeps the same prompt, schema, batch size, options and
output format, but rebuilds the inputs from the current files and proves they are the same cases
the archived runs saw (`--verify-inputs`).

Conditions kept identical to the archived qwen14b-16k / deepseek-r1-16k arms
--------------------------------------------------------------------------
system prompt (imported, not copied), batch size 10, JSON output format, think=false,
temperature 0, num_ctx 4096, num_predict 1600, one call per batch, no answer key, no tools.
Conditions that intentionally differ (and are recorded in each export's provenance):
  * option seed 20261217 instead of 20261119,
  * one shared row order for every new model ("ai-blind-20261119:supp"), so batch composition is
    identical across the new models; the archived runs shuffled per rater name.
Nothing about the case inputs, the instruction text or the label schema changes.

Usage (Windows, repository root, Ollama running)
-----------------------------------------------
  python -X utf8 paper/eval/review/supp/run_supp_local_raters.py --dry-run
        # no network: prints the plan, the input hashes and the archive cross-check
  python -X utf8 paper/eval/review/supp/run_supp_local_raters.py --preflight
        # network, no labels: /api/version, model presence, size, digest
  python -X utf8 paper/eval/review/supp/run_supp_local_raters.py --models gemma4:12b
  python -X utf8 paper/eval/review/supp/run_supp_local_raters.py --models gemma4:26b qwen2.5:32b

Every batch request and raw response is written under
`cases/rater_results/v9_1_supp_models/audit/<key>/batch_XXX.json`; the export
`rater_<key>.json` is rewritten after every batch, so an interrupted run resumes where it
stopped. A failed batch is kept under `failures/` and retried once with the identical request:
the prompt, the schema and the batch contents are never changed to make a batch pass.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent                      # paper/eval/review
sys.path.insert(0, str(REVIEW))

import run_ai_blind_raters as base        # noqa: E402  (SYSTEM prompt, validation, export format)

SYSTEM = base.SYSTEM
SHEETS = ("review_blind.html", "review_claims_blind.csv",
          "review_apps_blind.csv", "review_claims_complex_blind.csv")
ORDER_KEY = "ai-blind-20261119:supp"
BATCH_SIZE = 10
OPTIONS = {"temperature": 0, "seed": 20261217, "num_ctx": 4096, "num_predict": 1600}
DEFAULT_HOST = "http://127.0.0.1:11434"

# Declared candidate set (order = recommended run order; see V9_1_SUPPLEMENTARY_PREREGISTRATION.md).
# The first three are the preregistered set; llama3.1:8b is the labelled fallback.
DECLARED = ("gemma4:12b", "gemma4:26b", "qwen2.5:32b", "llama3.1:8b")
FALLBACK = "llama3.1:8b"
THINK_RE = re.compile(r"<think\b[^>]*>.*?</think\s*>|^\s*<think\b[^>]*>.*\Z", re.S)


# ── inputs ───────────────────────────────────────────────────────────────────
def sheet_hashes(cases_dir: Path) -> dict:
    return {name: hashlib.sha256((cases_dir / name).read_bytes()).hexdigest() for name in SHEETS}


def load_cases(cases_dir: Path):
    """Rebuild the 314 C1 rows: claims/applications from the HTML, complex claims from the CSV.

    RX rows are taken from the CSV only: the committed HTML merges them into its claims tab,
    and reading both would duplicate them.
    """
    html = (cases_dir / "review_blind.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const DATA = (.*);", html).group(1))
    rows = []
    for kind in ("claims", "apps"):
        for r in data[kind]["rows"]:
            if kind == "claims" and r["id"].startswith("RX"):
                continue
            rows.append({"id": r["id"], "type": kind,
                         "facts": dict(zip(data[kind]["cols"], r["cells"]))})
    with (cases_dir / "review_claims_complex_blind.csv").open(encoding="utf-8-sig", newline="") as f:
        import csv
        for r in csv.DictReader(f):
            rows.append({"id": r["blind_id"], "type": "complex_claims",
                         "facts": {k: v for k, v in r.items() if k not in (
                             "blind_id", "전문가라벨(approve/investigate)", "전문가메모",
                             "현실성(1-5)", "소요시간(초)")}})
    ids = {r["id"] for r in rows}
    if len(rows) != len(ids) or len(rows) != 314:
        raise SystemExit(f"expected 314 unique cases, got {len(rows)} rows / {len(ids)} ids "
                         f"from {cases_dir}")
    return data["dataset_id"], rows, sheet_hashes(cases_dir)


def ordered_rows(rows, order_key=ORDER_KEY):
    import random
    rows = [dict(r) for r in rows]
    random.Random(order_key).shuffle(rows)
    return rows


def verify_against_audit(cases_dir: Path, rows) -> dict:
    """Prove the rebuilt rows are the same cases the archived local runs saw.

    Reads only the saved requests (no labels, no keys) from the archived qwen/deepseek audits.
    """
    wanted = {r["id"]: r for r in rows}
    report = {}
    for rater in ("qwen", "deepseek"):
        audit = cases_dir / "rater_results" / "ai_proxy_20261119" / "audit" / rater
        if not audit.exists():
            report[rater] = {"available": False}
            continue
        seen, mismatched, batches = {}, [], 0
        for path in sorted(audit.glob("batch_*.json")):
            request = json.loads(path.read_text(encoding="utf-8"))["request"]
            batches += 1
            for row in json.loads(request["messages"][-1]["content"]):
                seen[row["id"]] = row
                if wanted.get(row["id"]) != row:
                    mismatched.append(row["id"])
        report[rater] = {
            "available": True, "batches": batches, "ids": len(seen),
            "same_id_set": set(seen) == set(wanted),
            "fact_mismatches": sorted(mismatched),
            "same_system_prompt": json.loads(
                (audit / "batch_000.json").read_text(encoding="utf-8"))["request"]["messages"][0]
            == {"role": "system", "content": SYSTEM},
        }
    return report


# ── Ollama transport ─────────────────────────────────────────────────────────
def http_json(host: str, path: str, payload=None, timeout=1800):
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(host + path, data=data,
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def model_details(host: str, model: str) -> dict:
    tags = http_json(host, "/api/tags", timeout=60)
    for entry in tags.get("models", []):
        if entry.get("name") == model or entry.get("model") == model:
            return {k: entry.get(k) for k in ("name", "model", "digest", "size",
                                              "modified_at", "details")}
    raise SystemExit(f"model {model} is not installed (ollama pull {model}); installed: "
                     + ", ".join(sorted(e.get("name", "?") for e in tags.get("models", []))))


def make_payload(model: str, batch) -> dict:
    return {"model": model, "stream": False, "think": False, "format": "json",
            "keep_alive": "30m", "options": dict(OPTIONS),
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": json.dumps(batch, ensure_ascii=False)}]}


def strip_thinking(content: str):
    """Remove leading reasoning blocks for parsing only; the raw text stays in the audit."""
    cleaned = THINK_RE.sub("", content, count=1)
    return cleaned, len(content) - len(cleaned)


def extract_json(text: str):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        if start < 0:
            raise
        depth = 0
        for index in range(start, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    return json.loads(text[start:index + 1])
        raise


def normalize_labels(parsed, ids):
    labels = parsed["labels"] if isinstance(parsed, dict) and "labels" in parsed else parsed
    if isinstance(labels, dict):
        labels = [{"id": key, **value} for key, value in labels.items()]
    if labels and isinstance(labels[0], list):
        if not all(len(x) == 4 for x in labels):
            raise ValueError("compact array rows must have exactly 4 values")
        labels = [dict(zip(("id", "label", "realism", "memo"), x)) for x in labels]
    base.validate_labels(labels, ids)
    return labels


def label_batch(host: str, payload: dict, ids, tries: int = 2):
    """One request per attempt; the payload is never modified between attempts."""
    last = None
    for attempt in range(1, tries + 1):
        started = time.perf_counter()
        response = http_json(host, "/api/chat", payload)
        elapsed = time.perf_counter() - started
        content = response["message"]["content"]
        stripped, removed = strip_thinking(content)
        if response.get("done_reason") == "length":
            print(f"  warning: output hit num_predict={OPTIONS['num_predict']}; a truncated JSON "
                  f"cannot be repaired without changing the condition", flush=True)
        try:
            labels = normalize_labels(extract_json(stripped), ids)
            return labels, response, elapsed, {"thinking_chars_removed": removed, "attempt": attempt,
                                               "done_reason": response.get("done_reason")}
        except Exception as exc:                      # format/label failure, not a network one
            last = {"content": content, "error": repr(exc), "attempt": attempt,
                    "response": response, "elapsed_seconds": elapsed}
            print(f"  attempt {attempt} rejected: {exc}", flush=True)
    raise BatchRejected(last)


class BatchRejected(RuntimeError):
    def __init__(self, record):
        super().__init__(record["error"])
        self.record = record


# ── run ──────────────────────────────────────────────────────────────────────
def write_json(path: Path, obj):
    base.write_json(path, obj)


def run_model(model: str, key: str, host: str, cases_dir: Path, out_dir: Path,
              batch_size: int, tries: int, no_resume: bool):
    dataset_id, rows, hashes = load_cases(cases_dir)
    rows = ordered_rows(rows)
    audit_dir = out_dir / "audit" / key
    audit_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "audit" / "failures").mkdir(parents=True, exist_ok=True)

    started_at = datetime.now(timezone.utc).isoformat()
    plan = {"model": model, "key": key, "dataset_id": dataset_id,
            "order_key": ORDER_KEY, "batch_size": batch_size, "options": OPTIONS,
            "system_prompt_sha256": hashlib.sha256(SYSTEM.encode()).hexdigest(),
            "inputs_sha256": hashes, "started_at": started_at}
    details = {}
    try:
        details = model_details(host, model)
        plan["model_details"] = details
        plan["ollama_version"] = http_json(host, "/api/version", timeout=30).get("version")
    except (urllib.error.URLError, SystemExit) as exc:
        raise SystemExit(f"Ollama/model check failed ({exc}). Is `ollama serve` running "
                         f"and is `ollama pull {model}` done?")
    write_json(audit_dir / "run_plan.json", plan)

    labels, wall, tokens = {}, 0.0, {"prompt": 0, "eval": 0}
    batches = list(range(0, len(rows), batch_size))
    first_batch_seconds = None
    for start in batches:
        batch = rows[start:start + batch_size]
        ids = [r["id"] for r in batch]
        path = audit_dir / f"batch_{start:03d}.json"
        payload = make_payload(model, batch)

        if path.exists():
            if no_resume:
                raise SystemExit(f"{path} exists; --no-resume given")
            record = json.loads(path.read_text(encoding="utf-8"))
            if record["request"] != payload:
                raise SystemExit(f"{path} was produced with a different request "
                                 f"(model/options/batch changed). Use another --out-dir.")
            if record["inputs_sha256"] != hashes:
                raise SystemExit(f"{path} refers to different case inputs.")
            content = record["response"]["message"]["content"]
            stripped, _ = strip_thinking(content)
            result = normalize_labels(extract_json(stripped), ids)
            elapsed = record.get("elapsed_seconds", 0.0)
        else:
            try:
                result, response, elapsed, meta = label_batch(host, payload, ids, tries=tries)
            except BatchRejected as exc:
                failure = audit_dir.parent / "failures" / f"{key}_{start:03d}.json"
                write_json(failure, {"request": payload, "rejected": exc.record,
                                     "inputs_sha256": hashes, "kept_at": datetime.now(timezone.utc).isoformat()})
                raise SystemExit(f"batch {start} rejected twice by {model}; raw responses kept in "
                                 f"{failure}. Nothing was relabelled and no prompt was changed.")
            record = {"request": payload, "response": response, "inputs_sha256": hashes,
                      "elapsed_seconds": elapsed, "parsing": meta,
                      "completed_at": datetime.now(timezone.utc).isoformat()}
            write_json(path, record)
            if first_batch_seconds is None and len(batches) > 1:
                first_batch_seconds = elapsed
                remaining = len(batches) - 1
                print(f"  first batch {elapsed:.0f}s -> projected remaining "
                      f"{remaining * elapsed / 60:.0f} min for {remaining} batches", flush=True)

        for item in result:
            labels[item["id"]] = {k: item[k] for k in ("label", "memo", "realism")}
            labels[item["id"]].update(seconds=None, first_seconds=None, changes=0,
                                      model_batch=f"audit/{key}/{path.name}")
        wall += elapsed
        response = record["response"]
        tokens["prompt"] += response.get("prompt_eval_count", 0) or 0
        tokens["eval"] += response.get("eval_count", 0) or 0
        export = base.make_export("supp", model, labels, dataset_id, hashes, {
            "interface": "Ollama localhost /api/chat (think=false, format=json)",
            "batch_size": batch_size, "complete": len(labels) == len(rows),
            "blinded_case_inputs_only": True, "supplementary_arm": True,
            "conditions": {"system_prompt": "run_ai_blind_raters.SYSTEM (unchanged)",
                           "options": OPTIONS, "order_key": ORDER_KEY,
                           "differs_from_archived_runs": "option seed and shared row order"},
            "model_details": details, "wall_seconds_so_far": round(wall, 1),
            "tokens_so_far": tokens,
        })
        export["rater"]["id"] = "AI_SUPP_" + key.upper()
        write_json(out_dir / f"rater_{key}.json", export)
        print(f"{key} ({model}): {len(labels)}/{len(rows)} labels, {wall / 60:.1f} min, "
              f"{tokens['eval']} output tokens", flush=True)

    http_json(host, "/api/chat", {"model": model, "messages": [], "keep_alive": 0,
                                  "stream": False}, timeout=120)
    write_json(audit_dir / "run_log.json", {
        "model": model, "key": key, "started_at": started_at,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "labels": len(labels), "complete": len(labels) == len(rows),
        "wall_seconds": round(wall, 1), "tokens": tokens,
        "seconds_per_batch": round(wall / len(batches), 1),
    })
    print(f"{key}: done, {len(labels)}/{len(rows)}", flush=True)


def print_plan(cases_dir: Path, models, out_dir: Path, batch_size: int):
    dataset_id, rows, hashes = load_cases(cases_dir)
    check = verify_against_audit(cases_dir, rows)
    plan = {"cases_dir": str(cases_dir), "dataset_id": dataset_id, "rows": len(rows),
            "batches_per_model": (len(rows) + batch_size - 1) // batch_size,
            "order_key": ORDER_KEY, "options": OPTIONS, "models": list(models),
            "out_dir": str(out_dir), "inputs_sha256": hashes,
            "system_prompt_sha256": hashlib.sha256(SYSTEM.encode()).hexdigest(),
            "archive_cross_check": check}
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    ok = all(v.get("same_id_set") and not v.get("fact_mismatches") for v in check.values()
             if v.get("available"))
    if not ok:
        raise SystemExit("the rebuilt inputs do not match the archived runs; do not run models")
    print("\narchive cross-check: rebuilt rows equal the archived request rows for every batch.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases-dir", type=Path, default=REVIEW / "cases")
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--models", nargs="+", default=list(DECLARED[:3]))
    ap.add_argument("--key", default=None, help="audit/export key (default: derived from the tag)")
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    ap.add_argument("--tries", type=int, default=2, help="identical requests per batch")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="no network, print the plan")
    ap.add_argument("--preflight", action="store_true", help="network: version, model, size, digest")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cases_dir = args.cases_dir.resolve()
    out_dir = (args.out_dir or cases_dir / "rater_results" / "v9_1_supp_models").resolve()

    if len(args.models) > 1 and args.key:
        raise SystemExit("--key only applies to a single --models entry")
    if args.dry_run:
        print_plan(cases_dir, args.models, out_dir, args.batch_size)
        return
    if args.preflight:
        print(json.dumps({"ollama_version": http_json(args.host, "/api/version", timeout=30),
                          "host": args.host,
                          "models": {m: model_details(args.host, m) for m in args.models}},
                         ensure_ascii=False, indent=2))
        return

    _, rows, _  = load_cases(cases_dir)
    for model in args.models:
        key = args.key or re.sub(r"[^0-9a-zA-Z]+", "_", model).strip("_")
        print(f"=== {model} (key {key}) ===", flush=True)
        run_model(model, key, args.host, cases_dir, out_dir, args.batch_size,
                  args.tries, args.no_resume)
    print("all requested models finished; now run analyze_supp_models.py", flush=True)


if __name__ == "__main__":
    main()
