"""Score the seed-replication set: deterministic arms, plus any model exports produced on it.

The point of this script is the part of the V9.1 supplementary work that needs no API arm: with a
new seed, R0/R1/R2 and the locally run models can be scored without any saved gpt-5.5 decision.
Nothing here calls a model, and it never reads the frozen case files for scoring: the seed set
carries its own labels and its own blind keys in its own directory.

Cross-seed comparison is aggregate only. Case IDs repeat between sets (CL-S-001 in both), but they
are different cases, so they are never paired across sets.

Usage
  python -X utf8 paper/eval/review/supp/evaluate_supp_seed.py --seed-dir paper/eval/review/cases_supp/seed_20261217
  python -X utf8 paper/eval/review/supp/evaluate_supp_seed.py --seed-dir ... --out results/v9_1_supp_seed
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW))
sys.path.insert(0, str(HERE))

import evaluate_v9 as ev                          # noqa: E402
import recompute_agent_vs_rules as archive        # noqa: E402
from analyze_supp_models import cohen_kappa, holm, load_export   # noqa: E402

R2 = "R2 R1 + family lexicon"


def load_seed(seed_dir: Path):
    def read(name):
        path = seed_dir / name
        if not path.exists():
            raise SystemExit(f"{path} is missing; run gen_supp_seed_cases.py first")
        return json.loads(path.read_text(encoding="utf-8"))

    cases = read("cases_claims.json") + read("cases_apps.json") + read("cases_claims_complex.json")
    keys = {**read("blind_key.json"), **read("blind_key_complex.json")}
    ids = {c["case_id"] for c in cases}
    if len(ids) != len(cases):
        raise SystemExit("duplicate case_id in the seed set")
    if set(keys.values()) != ids:
        raise SystemExit("the blind keys do not map one-to-one onto the seed cases")
    return cases, keys


def arms_for(cases) -> dict:
    return {
        "R0 legacy rules": {c["case_id"]: archive.rule_prediction(c, archive.DB) for c in cases},
        "R1 structured rules": {c["case_id"]: ev.expanded_prediction(c, archive.DB, False) for c in cases},
        R2: {c["case_id"]: ev.expanded_prediction(c, archive.DB, True) for c in cases},
    }


def build(seed_dir: Path, models_dir: Path) -> dict:
    cases, keys = load_seed(seed_dir)
    primary = [c for c in cases if c["anomaly"] != "A3"]
    preds = arms_for(cases)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "seed_dir": str(seed_dir), "n_cases": len(cases), "n_primary": len(primary),
        "label_counts": dict(Counter(archive.gt(c) for c in cases)),
        "primary_label_counts": dict(Counter(archive.gt(c) for c in primary)),
        "excluded_incomplete": [],
    }
    for path in sorted(models_dir.glob("rater_*.json")) if models_dir.exists() else []:
        payload = load_export(path, keys)
        name = path.stem.replace("rater_", "")
        if not payload["complete"]:
            report["excluded_incomplete"].append({"arm": name, "path": str(path),
                                                  "missing": payload["missing"],
                                                  "n_labels": payload["n_labels"]})
            continue
        preds[name] = payload["predictions"]
        report.setdefault("model_conditions", {})[name] = {
            "model_tag": payload["model"], "dataset_id": payload["dataset_id"],
            "conditions": payload["provenance"].get("conditions")}
    report["models"] = [name for name in preds if name not in ("R0 legacy rules", "R1 structured rules", R2)]

    report["metrics_primary"] = {arm: ev.metrics(primary, pred) for arm, pred in preds.items()}
    report["metrics_all"] = {arm: ev.metrics(cases, pred) for arm, pred in preds.items()}
    report["paired_vs_R2"] = {arm: ev.paired(primary, pred, preds[R2])
                              for arm, pred in preds.items() if arm != R2}
    report["paired_vs_R1"] = {arm: ev.paired(primary, pred, preds["R1 structured rules"])
                              for arm, pred in preds.items() if arm != "R1 structured rules"}
    contrasts = [{"arm": name, "left_only": report["paired_vs_R2"][name]["left_only"],
                  "right_only": report["paired_vs_R2"][name]["right_only"],
                  "p": report["paired_vs_R2"][name]["exact_mcnemar_p"]} for name in report["models"]]
    for row, value in zip(contrasts, holm([c["p"] for c in contrasts]) if contrasts else []):
        row["p_holm"] = value
    report["confirmatory_vs_R2"] = {"family_size": len(contrasts), "contrasts": contrasts}

    report["strata"] = {
        "basic_claims": [c for c in cases if c["type"] == "claim" and c.get("group") != "complex"
                         and c["anomaly"] != "A3"],
        "complex_claims": [c for c in cases if c["group"] == "complex"],
        "applications": [c for c in cases if c["type"] == "application"],
        "primary_only": primary,
    }
    report["metrics_by_stratum"] = {
        name: {arm: ev.metrics(sub, pred) for arm, pred in preds.items()}
        for name, sub in report["strata"].items() if sub
    }

    # cross-seed stability: same arms, frozen set vs seed set (aggregate only, no pairing)
    frozen_primary = [c for c in archive.CASES_ALL if c["anomaly"] != "A3"]
    frozen_preds = arms_for(archive.CASES_ALL)
    report["cross_seed_stability"] = {
        arm: {"frozen_accuracy": ev.metrics(frozen_primary, frozen_preds[arm])["accuracy"],
              "seed_accuracy": report["metrics_primary"][arm]["accuracy"],
              "frozen_recall": ev.metrics(frozen_primary, frozen_preds[arm])["recall"],
              "seed_recall": report["metrics_primary"][arm]["recall"],
              "frozen_specificity": ev.metrics(frozen_primary, frozen_preds[arm])["specificity"],
              "seed_specificity": report["metrics_primary"][arm]["specificity"]}
        for arm in ("R0 legacy rules", "R1 structured rules", R2)
    }
    if report["models"]:
        gpt_ds, gpt = ev.match_saved_export(archive.PRIMARY_EXPORT, archive.load("blind_key.json")
                                            | archive.load("blind_key_complex.json"))
        frozen_ids = [c["case_id"] for c in frozen_primary]
        report["cross_seed_stability"]["gpt-5.5 (frozen only)"] = {
            "frozen_accuracy": ev.metrics(frozen_primary, gpt)["accuracy"],
            "seed_accuracy": None,
            "note": "the archived API arm did not run on the seed set; no API budget exists"}
    return report


def to_markdown(report: dict) -> str:
    lines = [
        "# V9.1 seed replication — analysis",
        "",
        f"Generated {report['generated_at']} by `paper/eval/review/supp/evaluate_supp_seed.py`.",
        f"Set `{report['seed_dir']}`: {report['n_cases']} cases, {report['n_primary']} in the "
        f"A3-excluded primary scope. Labels {report['label_counts']}.",
        "",
        "Same generators and label rules as V9, new seed: this is a resampling replication, not "
        "independent templates. Constructed labels, not expert adjudication.",
        "",
        "## Primary scope",
        "",
        "| Arm | Correct | Accuracy | Recall | Specificity | Missed | Unnecessary |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, m in report["metrics_primary"].items():
        rec = "n/a" if m["recall"] is None else f"{m['recall'] * 100:.1f}%"
        spe = "n/a" if m["specificity"] is None else f"{m['specificity'] * 100:.1f}%"
        lines.append(f"| {arm} | {m['correct']}/{m['n']} | {m['accuracy'] * 100:.1f}% | {rec} | "
                     f"{spe} | {m['fn']} | {m['fp']} |")
    lines += ["", "## Model vs R2 (exact McNemar, Holm)", "",
              "| Arm | Model only correct | R2 only correct | p | p (Holm) |", "|---|---:|---:|---:|---:|"]
    for row in report["confirmatory_vs_R2"]["contrasts"]:
        lines.append(f"| {row['arm']} | {row['left_only']} | {row['right_only']} | "
                     f"{row['p']:.3g} | {row['p_holm']:.3g} |")
    if not report["confirmatory_vs_R2"]["contrasts"]:
        lines.append("| (no model export in this set) | | | | |")
    lines += ["", "## Cross-seed stability (aggregate only; case IDs are not paired across sets)", "",
              "| Arm | Frozen accuracy | Seed accuracy | Frozen recall | Seed recall | Frozen specificity | Seed specificity |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, row in report["cross_seed_stability"].items():
        def pct(value):
            return "—" if value is None else f"{value * 100:.1f}%"
        lines.append(f"| {arm} | {pct(row['frozen_accuracy'])} | {pct(row['seed_accuracy'])} | "
                     f"{pct(row['frozen_recall'])} | {pct(row['seed_recall'])} | "
                     f"{pct(row['frozen_specificity'])} | {pct(row['seed_specificity'])} |")
    lines += ["", "## Accuracy by stratum", "",
              "| Stratum | n | " + " | ".join(report["metrics_by_stratum"]["primary_only"].keys()) + " |",
              "|---|---:|" + "---:|" * len(report["metrics_by_stratum"]["primary_only"])]
    for name, by_arm in report["metrics_by_stratum"].items():
        n = next(iter(by_arm.values()))["n"]
        lines.append(f"| {name} | {n} | " +
                     " | ".join(f"{m['accuracy'] * 100:.1f}%" for m in by_arm.values()) + " |")
    if report["excluded_incomplete"]:
        lines += ["", "## Incomplete model exports (excluded)", ""]
        for row in report["excluded_incomplete"]:
            lines.append(f"- `{row['arm']}` — {row['n_labels']} labels, {row['missing']} missing ({row['path']})")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed-dir", type=Path,
                    default=REVIEW / "cases_supp" / "seed_20261217")
    ap.add_argument("--models-dir", type=Path, default=None,
                    help="default: <seed-dir>/rater_results/v9_1_supp_models")
    ap.add_argument("--out", type=Path, default=REVIEW / "results" / "v9_1_supp_seed")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    seed_dir = args.seed_dir.resolve()
    models_dir = (args.models_dir or seed_dir / "rater_results" / "v9_1_supp_models").resolve()
    report = build(seed_dir, models_dir)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "seed_analysis.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    text = to_markdown(report)
    (args.out / "seed_analysis.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
