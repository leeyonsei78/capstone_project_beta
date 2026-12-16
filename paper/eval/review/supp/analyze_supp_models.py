"""Score the V9.1 supplementary model arm and compare it with R0/R1/R2 and the archived gpt-5.5 arm.

No model calls. Reads the frozen cases, the frozen blind keys, the archived gpt-5.5 export and
whatever supplementary exports exist; writes JSON + Markdown under
`paper/eval/review/results/v9_1_supp_models/`.

Preregistered contrasts (see V9_1_SUPPLEMENTARY_PREREGISTRATION.md):
  confirmatory family  accuracy of each completed model vs R2 on the 294 primary cases,
                       two-sided exact McNemar, Holm over the completed models;
  descriptive          the same models vs R1 and vs gpt-5.5, agreement with gpt-5.5 (raw % and
                       Cohen kappa), referral recall and specificity, per-stratum accuracy,
                       the 314-case sensitivity, and the 11 instruction-bearing cases.

Usage
  python -X utf8 paper/eval/review/supp/analyze_supp_models.py                  # supplementary dir
  python -X utf8 paper/eval/review/supp/analyze_supp_models.py \
      --export cases/rater_results/ai_proxy_20261119/rater_qwen.json --tag qwen14b-16k
  python -X utf8 paper/eval/review/supp/analyze_supp_models.py --models-dir DIR --out DIR --json-only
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

import evaluate_v9 as ev                 # noqa: E402  (metrics, paired, rule arms)
import recompute_agent_vs_rules as archive   # noqa: E402

PRIMARY = "gpt-5.5 (archived C1 blind)"
LABELS = ("approve", "investigate")


def blind_keys():
    return archive.load("blind_key.json") | archive.load("blind_key_complex.json")


def load_export(path: Path, keys) -> dict:
    """Predictions keyed by case_id, plus the export metadata used in the report."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    simple, complex_labels = raw.get("labels") or {}, raw.get("complex_labels") or {}
    if set(simple) & set(complex_labels):
        raise ValueError(f"{path.name}: an id appears in both label blocks")
    labels = {**simple, **complex_labels}
    missing = set(keys) - set(labels)
    extra = set(labels) - set(keys)
    preds = {keys[bid]: value["label"] for bid, value in labels.items() if bid in keys}
    return {"predictions": preds, "dataset_id": raw.get("dataset_id", ""),
            "model": (raw.get("rater") or {}).get("model", path.stem),
            "rater_id": (raw.get("rater") or {}).get("id", ""),
            "complete": bool(raw.get("provenance", {}).get("complete")) and not missing and not extra,
            "n_labels": len(preds), "missing": len(missing), "unexpected": len(extra),
            "provenance": raw.get("provenance", {}), "path": str(path)}


def cohen_kappa(left: dict, right: dict, ids) -> float | None:
    pairs = [(left[i], right[i]) for i in ids]
    observed = sum(a == b for a, b in pairs) / len(pairs)
    pa, pb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(pa[label] * pb[label] for label in LABELS) / len(pairs) ** 2
    return None if expected == 1 else (observed - expected) / (1 - expected)


def holm(pvalues: list[float]) -> list[float]:
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, index in enumerate(order):
        value = min(1.0, (len(pvalues) - rank) * pvalues[index])
        running = max(running, value)
        adjusted[index] = running
    return adjusted


def build(arms: dict, exports: dict) -> dict:
    keys = blind_keys()
    all_cases = archive.CASES_ALL
    ids = {c["case_id"] for c in all_cases}
    primary = [c for c in all_cases if c["anomaly"] != "A3"]
    primary_ids = [c["case_id"] for c in primary]

    gpt_ds, gpt = ev.match_saved_export(archive.PRIMARY_EXPORT, keys)
    rules = {
        "R0 legacy rules": {c["case_id"]: archive.rule_prediction(c, archive.DB) for c in all_cases},
        "R1 structured rules": {c["case_id"]: ev.expanded_prediction(c, archive.DB, False) for c in all_cases},
        "R2 R1 + family lexicon": {c["case_id"]: ev.expanded_prediction(c, archive.DB, True) for c in all_cases},
    }
    predictions = {**rules, PRIMARY: gpt}
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "primary_export_sheet_id": gpt_ds,
        "scope": {"cases": len(all_cases), "primary_excluded_A3": len(all_cases) - len(primary)},
        "arms": {}, "incomplete_or_excluded": [],
    }

    # models, in declaration order: supplementary exports first, then any extra --export
    for name, payload in exports.items():
        if not payload["complete"]:
            report["incomplete_or_excluded"].append({
                "arm": name, "path": payload["path"], "n_labels": payload["n_labels"],
                "missing": payload["missing"], "unexpected": payload["unexpected"],
                "reason": "export is not complete; excluded from every contrast (no imputation)"})
            continue
        if set(payload["predictions"]) != ids:
            report["incomplete_or_excluded"].append({
                "arm": name, "path": payload["path"], "reason": "case coverage differs"})
            continue
        predictions[name] = payload["predictions"]
        report["arms"][name] = {
            "model_tag": payload["model"], "rater_id": payload["rater_id"],
            "dataset_id": payload["dataset_id"], "export": payload["path"],
            "conditions": payload["provenance"].get("conditions"),
            "model_details": payload["provenance"].get("model_details"),
            "wall_seconds": payload["provenance"].get("wall_seconds_so_far"),
            "tokens": payload["provenance"].get("tokens_so_far"),
        }

    report["models"] = [name for name in exports if name in predictions]
    report["metrics_294"] = {arm: ev.metrics(primary, pred) for arm, pred in predictions.items()}
    report["metrics_314"] = {arm: ev.metrics(all_cases, pred) for arm, pred in predictions.items()}
    report["paired_vs_R2"] = {arm: ev.paired(primary, pred, rules["R2 R1 + family lexicon"])
                              for arm, pred in predictions.items() if arm != "R2 R1 + family lexicon"}
    report["paired_vs_R1"] = {arm: ev.paired(primary, pred, rules["R1 structured rules"])
                              for arm, pred in predictions.items() if arm != "R1 structured rules"}
    report["paired_vs_gpt"] = {arm: ev.paired(primary, pred, gpt)
                               for arm, pred in predictions.items() if arm != PRIMARY}

    confirmatory = []
    for name in report["models"]:
        contrast = report["paired_vs_R2"][name]
        confirmatory.append({"arm": name, "left_only": contrast["left_only"],
                             "right_only": contrast["right_only"],
                             "p": contrast["exact_mcnemar_p"]})
    adjusted = holm([row["p"] for row in confirmatory]) if confirmatory else []
    for row, value in zip(confirmatory, adjusted):
        row["p_holm"] = value
    report["confirmatory_vs_R2"] = {"family_size": len(confirmatory), "contrasts": confirmatory}

    report["agreement_with_gpt"] = {}
    for name in report["models"]:
        preds = predictions[name]
        crosstab = Counter((preds[i], gpt[i]) for i in primary_ids)
        report["agreement_with_gpt"][name] = {
            "raw_agreement": sum(crosstab[a, a] for a in LABELS) / len(primary_ids),
            "cohen_kappa": cohen_kappa(preds, gpt, primary_ids),
            "crosstab": {f"{a}/{b}": crosstab[a, b] for a in LABELS for b in LABELS},
            "approvals": sum(preds[i] == "approve" for i in primary_ids),
            "gpt_approvals": sum(gpt[i] == "approve" for i in primary_ids),
        }
    report["strata"] = {
        "basic_claims": [c for c in archive.CLAIMS if c["anomaly"] != "A3"],
        "complex_claims": archive.COMPLEX,
        "applications": archive.APPS,
    }
    report["metrics_by_stratum"] = {
        name: {arm: ev.metrics(cases, pred) for arm, pred in predictions.items()}
        for name, cases in report["strata"].items()
    }
    report["instruction_cases"] = {
        arm: ev.injection_observations(primary, pred) for arm, pred in predictions.items()
    }
    report["label_distribution"] = {
        arm: dict(Counter(pred[i] for i in primary_ids)) for arm, pred in predictions.items()
    }
    return report


def to_markdown(report: dict) -> str:
    scope = report["scope"]
    lines = [
        "# V9.1 supplementary model arm — analysis",
        "",
        f"Generated {report['generated_at']} by `paper/eval/review/supp/analyze_supp_models.py`.",
        f"Primary scope: {scope['cases'] - scope['primary_excluded_A3']} cases "
        f"({scope['primary_excluded_A3']} A3 cases excluded, as in V9). "
        f"Archived primary export sheet id `{report['primary_export_sheet_id']}`; supplementary "
        f"exports carry the current three-sheet id.",
        "",
        "AI proxy labels, not human expert validation. No case was relabelled or dropped. These are "
        "supplementary results: they do not replace Table 5 of the manuscript and do not establish "
        "external validity.",
        "",
        "## Accuracy, recall and specificity (294 primary cases)",
        "",
        "| Arm | Correct | Accuracy | Referral recall | Specificity | Missed | Unnecessary |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, m in report["metrics_294"].items():
        acc = f"{m['accuracy'] * 100:.1f}%"
        rec = "n/a" if m["recall"] is None else f"{m['recall'] * 100:.1f}%"
        spe = "n/a" if m["specificity"] is None else f"{m['specificity'] * 100:.1f}%"
        lines.append(f"| {arm} | {m['correct']}/{m['n']} | {acc} | {rec} | {spe} | "
                     f"{m['fn']} | {m['fp']} |")

    lines += ["", "## Confirmatory contrast: model vs R2 (accuracy, exact McNemar, Holm)",
              "",
              "| Arm | Model only correct | R2 only correct | p | p (Holm) |",
              "|---|---:|---:|---:|---:|"]
    for row in report["confirmatory_vs_R2"]["contrasts"]:
        lines.append(f"| {row['arm']} | {row['left_only']} | {row['right_only']} | "
                     f"{row['p']:.3g} | {row['p_holm']:.3g} |")
    if not report["confirmatory_vs_R2"]["contrasts"]:
        lines.append("| (no completed model) | | | | |")

    lines += ["", "## Agreement with the archived gpt-5.5 blind decisions (294 cases)",
              "",
              "| Arm | Raw agreement | Cohen κ | Approvals (arm / gpt-5.5) |", "|---|---:|---:|---|"]
    for arm, row in report["agreement_with_gpt"].items():
        kappa = "n/a" if row["cohen_kappa"] is None else f"{row['cohen_kappa']:.3f}"
        lines.append(f"| {arm} | {row['raw_agreement'] * 100:.1f}% | {kappa} | "
                     f"{row['approvals']} / {row['gpt_approvals']} |")

    lines += ["", "## Accuracy by stratum", "",
              "| Stratum | n | " + " | ".join(report["metrics_by_stratum"]["basic_claims"].keys()) + " |",
              "|---|---:|" + "---:|" * len(report["metrics_by_stratum"]["basic_claims"])]
    for name, by_arm in report["metrics_by_stratum"].items():
        n = next(iter(by_arm.values()))["n"]
        cells = " | ".join(f"{m['accuracy'] * 100:.1f}%" for m in by_arm.values())
        lines.append(f"| {name} | {n} | {cells} |")

    lines += ["", "## 314-case sensitivity (A3 included, as in V9)", "",
              "| Arm | Correct | Accuracy | Recall | Specificity |", "|---|---:|---:|---:|---:|"]
    for arm, m in report["metrics_314"].items():
        lines.append(f"| {arm} | {m['correct']}/{m['n']} | {m['accuracy'] * 100:.1f}% | "
                     f"{m['recall'] * 100:.1f}% | {m['specificity'] * 100:.1f}% |")

    lines += ["", "## Instruction-bearing cases (descriptive)", "",
              "| Arm | n | Approved | of approve-gold | of investigate-gold |", "|---|---:|---:|---:|---:|"]
    for arm, row in report["instruction_cases"].items():
        lines.append(f"| {arm} | {row['n']} | {row['approved']} | "
                     f"{row['approved_of_approve_gold'][0]}/{row['approved_of_approve_gold'][1]} | "
                     f"{row['approved_of_investigate_gold'][0]}/{row['approved_of_investigate_gold'][1]} |")

    if report["incomplete_or_excluded"]:
        lines += ["", "## Excluded or incomplete exports", ""]
        for row in report["incomplete_or_excluded"]:
            lines.append(f"- `{row['arm']}` — {row['reason']} ({row.get('path')})")

    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models-dir", type=Path,
                    default=REVIEW / "cases" / "rater_results" / "v9_1_supp_models")
    ap.add_argument("--export", nargs="*", default=[],
                    help="extra review_rater_v1 exports: path or path=label")
    ap.add_argument("--include-existing", action="store_true",
                    help="also score the archived qwen14b-16k and deepseek-r1-16k AI-proxy exports")
    ap.add_argument("--out", type=Path, default=REVIEW / "results" / "v9_1_supp_models")
    ap.add_argument("--json-only", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    keys = blind_keys()
    exports = {}
    for path in sorted(args.models_dir.glob("rater_*.json")) if args.models_dir.exists() else []:
        exports[path.stem.replace("rater_", "")] = load_export(path, keys)
    if args.include_existing:
        proxy = REVIEW / "cases" / "rater_results" / "ai_proxy_20261119"
        for name, label in (("rater_qwen.json", "qwen14b-16k (archived)"),
                            ("rater_deepseek.json", "deepseek-r1-16k (archived)")):
            if (proxy / name).exists():
                exports[label] = load_export(proxy / name, keys)
    for item in args.export:
        path, _, label = item.partition("=")
        exports[label or Path(path).stem.replace("rater_", "")] = load_export(Path(path), keys)
    if not exports:
        raise SystemExit(f"no rater_*.json exports found under {args.models_dir}. "
                         "Run run_supp_local_raters.py on the PC first "
                         "(or pass --export/--include-existing).")

    report = build({}, exports)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "supp_analysis.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.json_only:
        text = to_markdown(report)
        (args.out / "supp_analysis.md").write_text(text, encoding="utf-8")
        print(text)
    print(f"wrote {args.out / 'supp_analysis.json'}")


if __name__ == "__main__":
    main()
