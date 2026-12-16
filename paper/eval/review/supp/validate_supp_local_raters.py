"""Validate the V9.1 supplementary exports against the frozen inputs and the saved raw responses.

Checks, per model, without calling a model and without reading any answer key:
  * 32 batches, each request byte-equal to the request this repository reconstructs for that
    batch (model, options, system prompt, case rows);
  * inputs_sha256 equal to the hash of the four frozen sheets as they are in this checkout;
  * each response parsed into exactly one valid label per supplied id (approve/investigate,
    realism 1-5, non-empty memo), done_reason stop;
  * the export covers 240 basic + 74 complex ids one-to-one, is marked complete, and carries
    human_expert=false and ground_truth_validated=false.

Usage
  python -X utf8 paper/eval/review/supp/validate_supp_local_raters.py
  python -X utf8 paper/eval/review/supp/validate_supp_local_raters.py --key gemma4_12b
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW))
sys.path.insert(0, str(HERE))

import run_supp_local_raters as runner      # noqa: E402


def validate_model(key: str, cases_dir: Path, out_dir: Path, batch_size: int) -> dict:
    dataset_id, rows, hashes = runner.load_cases(cases_dir)
    rows = runner.ordered_rows(rows)
    audit = out_dir / "audit" / key
    plan = json.loads((audit / "run_plan.json").read_text(encoding="utf-8"))
    model = plan["model"]
    batches = sorted(audit.glob("batch_*.json"))
    expected = (len(rows) + batch_size - 1) // batch_size
    if len(batches) != expected:
        raise SystemExit(f"{key}: {len(batches)} batches, expected {expected} (run incomplete?)")

    seen, rejected = {}, {}
    for path in batches:
        start = int(path.stem.split("_")[1])
        batch = rows[start:start + batch_size]
        ids = [r["id"] for r in batch]
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["inputs_sha256"] != hashes:
            raise SystemExit(f"{path.name}: inputs_sha256 differs from this checkout")
        if record["request"] != runner.make_payload(model, batch):
            raise SystemExit(f"{path.name}: request differs from the reconstructed request")
        if record["request"]["messages"][0] != {"role": "system", "content": runner.SYSTEM}:
            raise SystemExit(f"{path.name}: system prompt changed")
        response = record["response"]
        if response.get("done") is not True:
            raise SystemExit(f"{path.name}: response.done is not true")
        if response.get("done_reason") != "stop":
            raise SystemExit(f"{path.name}: done_reason is {response.get('done_reason')!r}, "
                             f"expected 'stop' (truncated output is not a valid condition)")
        content = response["message"]["content"]
        stripped, removed = runner.strip_thinking(content)
        labels = runner.normalize_labels(runner.extract_json(stripped), ids)
        for item in labels:
            if item["id"] in seen:
                raise SystemExit(f"{path.name}: id {item['id']} labelled twice")
            seen[item["id"]] = item
        rejected[path.name] = {"thinking_chars_removed": removed,
                               "elapsed_seconds": record.get("elapsed_seconds")}

    if set(seen) != {r["id"] for r in rows}:
        raise SystemExit(f"{key}: label ids do not cover the 314 cases")

    export = json.loads((out_dir / f"rater_{key}.json").read_text(encoding="utf-8"))
    if export["dataset_id"] != dataset_id:
        raise SystemExit(f"{key}: export dataset_id {export['dataset_id']} != {dataset_id}")
    if export["provenance"]["inputs_sha256"] != hashes:
        raise SystemExit(f"{key}: export inputs_sha256 differs")
    if export["provenance"].get("human_expert") is not False:
        raise SystemExit(f"{key}: export must stay an AI proxy, not a human rater")
    if export["provenance"].get("ground_truth_validated") is not False:
        raise SystemExit(f"{key}: export must not claim validated ground truth")
    if not export["provenance"].get("complete"):
        raise SystemExit(f"{key}: export is not marked complete")
    if len(export["labels"]) != 240 or len(export["complex_labels"]) != 74:
        raise SystemExit(f"{key}: export has {len(export['labels'])}/{len(export['complex_labels'])} "
                         f"labels, expected 240/74")
    if export["rater"]["kind"] != "ai_proxy" or export["rater"]["years"] is not None:
        raise SystemExit(f"{key}: rater block must stay an AI proxy with years=null")
    for block in ("labels", "complex_labels"):
        for blind_id, value in export[block].items():
            if set(value) - {"label", "memo", "realism", "seconds", "first_seconds",
                             "changes", "model_batch"}:
                raise SystemExit(f"{key}: unexpected field in {blind_id}")
    if model not in json.dumps(export["rater"], ensure_ascii=False):
        raise SystemExit(f"{key}: export does not name the model tag")

    counts = {"approve": sum(v["label"] == "approve" for v in seen.values()),
              "investigate": sum(v["label"] == "investigate" for v in seen.values())}
    return {"model": model, "dataset_id": dataset_id, "batches": len(batches),
            "labels": len(seen), "counts": counts,
            "wall_seconds": round(sum(r["elapsed_seconds"] or 0 for r in rejected.values()), 1),
            "thinking_chars_removed": sum(r["thinking_chars_removed"] for r in rejected.values())}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases-dir", type=Path, default=REVIEW / "cases")
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--batch-size", type=int, default=runner.BATCH_SIZE)
    ap.add_argument("--key", nargs="*", default=None)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cases_dir = args.cases_dir.resolve()
    out_dir = (args.out_dir or cases_dir / "rater_results" / "v9_1_supp_models").resolve()
    if not (out_dir / "audit").exists():
        raise SystemExit(f"{out_dir}/audit does not exist; nothing to validate yet")
    keys = args.key or [p.name for p in sorted((out_dir / "audit").iterdir())
                        if p.is_dir() and p.name != "failures"]
    if not keys:
        raise SystemExit("no model audit directory found")
    report = {"validated_at": datetime.now(timezone.utc).isoformat(),
              "cases_dir": str(cases_dir), "human_expert_validation": False, "models": {}}
    for key in keys:
        report["models"][key] = validate_model(key, cases_dir, out_dir, args.batch_size)
        print(f"{key}: ok — {report['models'][key]['labels']} labels, "
              f"{report['models'][key]['counts']}, {report['models'][key]['wall_seconds']}s")
    (out_dir / "validation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out_dir / 'validation_report.json'}")


if __name__ == "__main__":
    main()
