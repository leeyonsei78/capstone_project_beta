"""Recompute the primary A3-excluded rule-vs-rater analysis.

This script uses the frozen cases, blind keys, and saved rater outputs.
No model/API call is made.
"""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path

from rules_baseline import detectors

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"
RESULTS = HERE / "results"
RATERS = CASES / "rater_results" / "api_rerun_gpt55_20261127"
PRIMARY_EXPORT = RATERS / "rater_gpt55.json"
REPOSITORY_ROOT = HERE.parents[2]
SOURCE_ROOT = Path(
    os.environ.get(
        "CAPSTONE_REFERENCE_ROOT",
        os.environ.get("CAPSTONE_ROOT", REPOSITORY_ROOT),
    )
)


def load(name):
    return json.loads((CASES / name).read_text(encoding="utf-8"))


def gt(case):
    return case.get("expert_label") or case["label"]


def rule_prediction(case, db):
    if case["type"] == "claim":
        # The R1-R4 detector arm deliberately does not read claim prose.
        return "investigate" if detectors(case, db) else "approve"
    applicant = case["applicant"]
    count = applicant["coverage_count"]
    if not 18 <= applicant["age"] <= 75 or count >= 7:
        return "investigate"
    return "approve" if count == 2 else "investigate"


def load_rater(filename):
    # Accept the old local aliases, but read the archived files in Git.
    archived_name = {
        "rater_gpt5.5-blind.json": PRIMARY_EXPORT.name,
        "rater_qwen-blind.json": "rater_qwen.json",
        "rater_deepseek-blind.json": "rater_deepseek.json",
    }.get(filename, filename)
    raw = load_from(RATERS / archived_name)
    merged = {**(raw.get("labels") or {}), **(raw.get("complex_labels") or {})}
    keys = {**load("blind_key.json"), **load("blind_key_complex.json")}
    return {keys[bid]: value["label"] for bid, value in merged.items() if bid in keys}


def load_from(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_treatment_db_portable():
    """Read the frozen treatment limits without requiring blockchain-dental in the work copy."""
    relative_path = Path("blockchain-dental/scripts/hospital-provider/mock-provider.js")
    candidates = [REPOSITORY_ROOT / relative_path, SOURCE_ROOT / relative_path]
    provider = next((path for path in candidates if path.exists()), None)
    if provider is None:
        raise SystemExit(
            "mock-provider.js not found; set CAPSTONE_ROOT to the source repository root"
        )
    text = provider.read_text(encoding="utf-8")
    db = {
        code: {"name": name, "max_usd": int(max_usd)}
        for code, name, max_usd in re.findall(
            r'(D\d{4}):\s*\{\s*name:\s*"([^"]+)",\s*maxUsd:\s*(\d+)', text
        )
    }
    if len(db) < 20:
        raise SystemExit(f"could not parse treatment limits from {provider}")
    return db


def metric(cases, predictions):
    cases = [c for c in cases if c.get("anomaly") != "A3"]
    anomalous = [c for c in cases if gt(c) == "investigate"]
    clean = [c for c in cases if gt(c) == "approve"]
    correct = sum(predictions[c["case_id"]] == gt(c) for c in cases)
    return {
        "n": len(cases),
        "correct": correct,
        "accuracy": round(100 * correct / len(cases), 1),
        "recall": round(100 * sum(predictions[c["case_id"]] == "investigate" for c in anomalous) / len(anomalous), 1),
        "specificity": round(100 * sum(predictions[c["case_id"]] == "approve" for c in clean) / len(clean), 1),
        "leak": sum(predictions[c["case_id"]] == "approve" for c in anomalous),
        "over_investigate": sum(predictions[c["case_id"]] == "investigate" for c in clean),
    }


def exact_mcnemar(a, b):
    discordant_a_correct = sum(
        a[c["case_id"]] == gt(c) and b[c["case_id"]] != gt(c)
        for c in CASES_ALL
        if c.get("anomaly") != "A3"
    )
    discordant_b_correct = sum(
        a[c["case_id"]] != gt(c) and b[c["case_id"]] == gt(c)
        for c in CASES_ALL
        if c.get("anomaly") != "A3"
    )
    n = discordant_a_correct + discordant_b_correct
    p = 2 * sum(math.comb(n, i) for i in range(min(discordant_a_correct, discordant_b_correct) + 1)) / (2 ** n)
    return discordant_a_correct, discordant_b_correct, p


CLAIMS = load("cases_claims.json")
APPS = load("cases_apps.json")
COMPLEX = load("cases_claims_complex.json")
CASES_ALL = CLAIMS + APPS + COMPLEX
DB = {key: value["max_usd"] for key, value in load_treatment_db_portable().items()}


def main():
    rules = {c["case_id"]: rule_prediction(c, DB) for c in CASES_ALL}
    gpt55 = load_rater("rater_gpt5.5-blind.json")
    qwen = load_rater("rater_qwen-blind.json")
    deepseek = load_rater("rater_deepseek-blind.json")
    models = {"rules": rules, "gpt-5.5": gpt55, "Qwen-14B": qwen, "DeepSeek-R1": deepseek}

    lines = [
        "# Agent versus rules: primary A3-excluded analysis",
        "",
        "- frozen cases: 314",
        "- primary scope: 294 (A3 amount-adequacy cases excluded)",
        "- model calls: none; saved outputs only",
        "",
        "| decision maker | accuracy | recall | specificity | leak | over-investigate |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, predictions in models.items():
        m = metric(CASES_ALL, predictions)
        lines.append(
            f"| {name} | {m['accuracy']}% ({m['correct']}/{m['n']}) | {m['recall']}% | "
            f"{m['specificity']}% | {m['leak']} | {m['over_investigate']} |"
        )

    b, c, p = exact_mcnemar(rules, gpt55)
    lines += [
        "",
        "## Paired McNemar test",
        "",
        f"- rules correct / gpt-5.5 wrong: {b}",
        f"- rules wrong / gpt-5.5 correct: {c}",
        f"- exact two-sided p: {p:.6f}",
        "",
        "## Interpretation",
        "",
        "The primary comparison is rule baseline versus the saved blind gpt-5.5 decision layer. "
        "It is not an end-to-end evaluation of the orchestrator, underwriting sub-agent, or cross-review loop.",
    ]
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "agent_vs_rules_a3_excluded_20261206.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
