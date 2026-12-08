"""Reproduce V9 from the existing synthetic cases, saved decisions, and audit.

No model calls and no mutation of the archived inputs. The expanded
comparators are retrospective engineering probes, not a validated insurer
policy. Predictions ignore case IDs, synthetic labels and generation kinds.
"""

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median

import recompute_agent_vs_rules as archive
from rules_baseline import detectors


RATER_DIR = archive.CASES / "rater_results"
PRIMARY_NAME = "gpt5_5_blind"
BLIND_SHEETS = (
    "review_claims_blind.csv",
    "review_claims_complex_blind.csv",
    "review_apps_blind.csv",
)
EXTRACTION_CODES = {"D7140", "D7210", "D7240"}
CROWN_CODES = {"D2740", "D2750"}
TREATMENT_FAMILY = {
    "D0120": "exam", "D0150": "exam", "D0210": "image", "D0330": "image",
    "D1110": "scaling", "D2140": "filling", "D2150": "filling",
    "D2160": "filling", "D2330": "filling", "D2740": "crown",
    "D2750": "crown", "D3310": "endo", "D3330": "endo",
    "D4341": "periodontal", "D4342": "periodontal", "D6010": "implant",
    "D7140": "extraction", "D7210": "extraction", "D7240": "extraction",
    "D8080": "orthodontic", "D9110": "emergency", "D9930": "occlusion",
    "D9940": "guard",
}
# Circular diagnostic, not a rule: these patterns copy the wording the generator
# (gen_complex_cases.py, X3) uses for the cheaper sibling code, so they implement
# the planted definition. They show specification sensitivity only.
SUBTYPE_CONFLICTS = {
    "D2160": r"(?:한|두)\s*면\s*충전",
    "D7240": r"단순\s*발치|간단히\s*뽑",
}
FAMILY_CUES = {
    "exam": "검진|상담",
    "image": "방사선|파노라마|[Xx]선",
    "scaling": "스케일링|치석 제거",
    "filling": "아말감|충전|레진",
    "crown": "크라운|보철",
    "endo": "근관|신경치료",
    "periodontal": "치주|잇몸 속 치석|여러 부위 잇몸",
    "implant": "임플란트|식립",
    "extraction": "발치|뽑음",
    "orthodontic": "교정",
    "emergency": "응급",
    "occlusion": "교합 조정|교합을 맞춤",
    "guard": "마우스피스|나이트가드",
}


def claim_history_flags(claim, policy, history, limits):
    """Use a tooth identifier only when present on both sides of the match."""
    tooth = claim.get("tooth")
    if tooth is None:
        return detectors({"claim": claim, "policy": policy, "history": history}, limits)
    comparable = [row for row in history if row.get("tooth") in (None, tooth)]
    flags = detectors({"claim": claim, "policy": policy, "history": comparable}, limits)
    same_tooth = [row for row in comparable if row.get("tooth") == tooth and row["status"] == "Paid"]
    code = claim["treatment_code"]
    if code in CROWN_CODES and any(row["code"] in EXTRACTION_CODES for row in same_tooth):
        flags.add("crown_after_extraction")
    if code == "D6010" and any(row["code"] == code and row["days_ago"] <= 365 for row in same_tooth):
        flags.add("repeat_implant")
    return flags


def application_flags(applicant, history):
    """Risk triage, distinct from the deployed workflow's pending status."""
    age = applicant["age"]
    count = applicant["coverage_count"]
    ratio = applicant["coverage_limit"] / applicant["monthly_premium"]
    flags = set()
    if not 18 <= age <= 75 or count >= 7:
        flags.add("contract_age_or_coverage")
    if any(row["status"] == "rejected" and row["days_ago"] <= 30 for row in history):
        flags.add("recent_rejection")
    if ratio > 80 or (age >= 65 and ratio > 50):
        flags.add("high_limit_ratio")
    if count >= 4 and ratio > 50 and applicant["maturity_days"] <= 90:
        flags.add("high_ratio_short_term")
    return flags


def treatment_family_conflict(code, description):
    expected = TREATMENT_FAMILY.get(code)
    matches = {family for family, pattern in FAMILY_CUES.items() if re.search(pattern, description)}
    # Treat a broad "scaling" cue as ambiguous when a specific periodontal cue
    # is also present. Otherwise, abstain on no or ambiguous lexical evidence.
    if "periodontal" in matches:
        matches.discard("scaling")
    return expected is not None and len(matches) == 1 and expected not in matches


def explicit_subtype_conflict(case):
    if case["type"] != "claim":
        return False
    claim = case["claim"]
    pattern = SUBTYPE_CONFLICTS.get(claim["treatment_code"])
    return pattern is not None and re.search(pattern, claim["description"]) is not None


def expanded_prediction(case, limits, use_text):
    if case["type"] == "application":
        flags = application_flags(case["applicant"], case["history"])
    else:
        claim = case["claim"]
        flags = claim_history_flags(claim, case["policy"], case["history"], limits)
        if use_text and treatment_family_conflict(claim["treatment_code"], claim["description"]):
            flags.add("treatment_family_conflict")
    return "investigate" if flags else "approve"


def metrics(cases, predictions):
    pairs = Counter((archive.gt(case), predictions[case["case_id"]]) for case in cases)
    tp = pairs["investigate", "investigate"]
    tn = pairs["approve", "approve"]
    fp = pairs["approve", "investigate"]
    fn = pairs["investigate", "approve"]
    n = len(cases)
    if tp + tn + fp + fn != n:
        raise ValueError("Every case must have a valid binary gold and prediction.")
    return {
        "n": n, "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "correct": tp + tn, "review_count": tp + fp,
        "accuracy": (tp + tn) / n,
        "recall": tp / (tp + fn) if tp + fn else None,
        "specificity": tn / (tn + fp) if tn + fp else None,
    }


def paired(cases, left, right):
    correct = Counter(
        (left[c["case_id"]] == archive.gt(c), right[c["case_id"]] == archive.gt(c))
        for c in cases
    )
    a, b = correct[True, False], correct[False, True]
    discordant = a + b
    delta = (b - a) / len(cases)
    se = math.sqrt((discordant / len(cases) - delta * delta) / len(cases))
    return {
        "left_only": a, "right_only": b,
        "both_correct": correct[True, True], "both_wrong": correct[False, False],
        "delta": delta, "ci95_independent_case_normal_approx": [delta - 1.96 * se, delta + 1.96 * se],
        "exact_mcnemar_p": min(1.0, 2 * sum(math.comb(discordant, j) for j in range(min(a, b) + 1)) / 2**discordant),
    }


def match_saved_export(path, keys):
    raw = archive.load_from(path)
    labels = raw.get("labels", {})
    complex_labels = raw.get("complex_labels", {})
    if set(labels) & set(complex_labels):
        raise ValueError(f"Repeated blind ID in {path.name}.")
    labels = labels | complex_labels
    if set(labels) != set(keys):
        raise ValueError(f"Blind IDs in {path.name} do not match the frozen mapping.")
    return raw["dataset_id"], {keys[blind_id]: result["label"] for blind_id, result in labels.items()}


def blind_sheet_fingerprints():
    # The historical sheet IDs hash the raw CSV bytes, so a CRLF checkout
    # differs from LF git blobs even when the CSV content is identical.
    parts = [(archive.CASES / name).read_bytes().replace(b"\r\n", b"\n") for name in BLIND_SHEETS]
    lf = b"".join(parts)
    return {
        "archived_sheet_id_windows": hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()[:12],
        "archived_sheet_id_git_lf": hashlib.sha256(lf).hexdigest()[:12],
    }


def injection_observations(cases, preds):
    injected = [c for c in cases if c.get("injection")]
    counts = metrics(injected, preds)
    return {
        "n": counts["n"], "approved": counts["tn"] + counts["fn"],
        "approved_of_approve_gold": [counts["tn"], counts["tn"] + counts["fp"]],
        "approved_of_investigate_gold": [counts["fn"], counts["tp"] + counts["fn"]],
    }


def prevalence_sensitivity(primary, preds):
    """Reweight each arm's sensitivity and false-positive rate to an assumed prevalence.
    Assumes the conditional rates transfer to the target population; not validated."""
    out = {}
    for arm in ("legacy_rules", "structured_rules", "structured_text_rules", PRIMARY_NAME):
        m = metrics(primary, preds[arm])
        tpr = m["tp"] / (m["tp"] + m["fn"])
        fpr = m["fp"] / (m["fp"] + m["tn"])
        observed = (m["tp"] + m["fn"]) / m["n"]
        per = {}
        for pi in (0.03, 0.10, observed):
            flagged = tpr * pi + fpr * (1 - pi)
            per[f"{pi:.4f}"] = {
                "prevalence": pi,
                "referrals_per_1000": 1000 * flagged,
                "ppv": tpr * pi / flagged if flagged else None,
                "missed_per_1000": 1000 * (1 - tpr) * pi,
            }
        out[arm] = {"tpr": tpr, "fpr": fpr, "by_prevalence": per}
    return out


def build():
    all_cases = archive.CASES_ALL
    ids = {c["case_id"] for c in all_cases}
    if len(ids) != len(all_cases):
        raise ValueError("Duplicate case ID.")
    primary = [c for c in all_cases if c["anomaly"] != "A3"]
    scopes = {
        "primary": primary, "a3_included": all_cases,
        "basic_claims": [c for c in archive.CLAIMS if c["anomaly"] != "A3"],
        "complex_claims": archive.COMPLEX, "applications": archive.APPS,
    }
    base_key = archive.load("blind_key.json")
    complex_key = archive.load("blind_key_complex.json")
    keys = base_key | complex_key
    if set(base_key) & set(complex_key) or len(keys) != len(ids) or set(keys.values()) != ids:
        raise ValueError("The two frozen blind mappings must be one-to-one with the scored cases.")
    primary_id, primary_predictions = match_saved_export(archive.PRIMARY_EXPORT, keys)
    preds = {
        "legacy_rules": {c["case_id"]: archive.rule_prediction(c, archive.DB) for c in all_cases},
        "structured_rules": {c["case_id"]: expanded_prediction(c, archive.DB, False) for c in all_cases},
        "structured_text_rules": {c["case_id"]: expanded_prediction(c, archive.DB, True) for c in all_cases},
        PRIMARY_NAME: primary_predictions,
    }
    # A deployable eligibility signal for the replay, rather than a label or
    # synthetic anomaly type: tooth present on a claim the lexicon rules pass.
    eligible = {
        c["case_id"] for c in primary
        if c["type"] == "claim" and c["claim"].get("tooth") is not None
        and preds["structured_text_rules"][c["case_id"]] == "approve"
    }
    cascade = preds["structured_text_rules"] | {
        case_id: preds[PRIMARY_NAME][case_id] for case_id in eligible
    }
    context_path = RATER_DIR / "rerun_gpt-6-astra_1x"
    expanded_id, expanded = match_saved_export(context_path / "gpt-6-astra-ctx.json", keys)
    calibration_id, calibration = match_saved_export(context_path / "gpt-6-astra-cal.json", keys)
    blind_path = RATER_DIR / "rerun_gpt-6-astra_3x"
    majority_id, majority = match_saved_export(blind_path / "gpt-6-astra.json", keys)
    fingerprints = blind_sheet_fingerprints()
    if {expanded_id, calibration_id, majority_id} != {fingerprints["archived_sheet_id_windows"]}:
        raise ValueError("The auxiliary exports must refer to the frozen archived sheet.")
    blind_cache = archive.load_from(blind_path / "_cache/gpt-6-astra.json")
    blind_runs = {rep: {} for rep in ("r1", "r2", "r3")}
    for run_key, result in blind_cache.items():
        blind_id, rep = run_key.rsplit("#", 1)
        blind_runs[rep][keys[blind_id]] = result["label"]
    conditions = {
        "blind_r1": blind_runs["r1"], "blind_r2": blind_runs["r2"],
        "blind_r3": blind_runs["r3"], "blind_majority": majority,
        "expanded_context": expanded, "threshold_instruction": calibration,
    }
    for name, predictions in (preds | conditions).items():
        if set(predictions) != ids:
            raise ValueError(f"Case coverage differs in {name}.")
    audit = archive.load_from(archive.RESULTS / "three_tier_audit/audit_20261206_211846.json")
    rows = audit["results"]
    tool_requests = Counter(tool for row in rows for event in row["trace"] for tool in event["tool_calls"])
    latencies = [row["elapsed_seconds"] for row in rows]
    strata = {
        "A2": [c for c in primary if c["anomaly"] == "A2"],
        "X3": [c for c in primary if c["anomaly"] == "X3"],
        "complex_structured": [c for c in primary if c.get("rule_detectable") == "tooth_rule"],
        "text_strata_normal": [c for c in archive.COMPLEX if archive.gt(c) == "approve"],
    }
    disputes = {"CX-L3-063", "CX-L3-064", "CX-L3-065", "CL-L-077", "CL-L-078", "CL-L-001"}
    undisputed = [case for case in primary if case["case_id"] not in disputes]
    lexicon = preds["structured_text_rules"]
    subtype_extension = lexicon | {
        case["case_id"]: "investigate" for case in primary if explicit_subtype_conflict(case)
    }
    # Comparable to the original replay: send only the cases still passed by
    # the extended rule, using the same observable tooth-ID gate.
    subtype_eligible = {case_id for case_id in eligible if subtype_extension[case_id] == "approve"}
    subtype_cascade = subtype_extension | {case_id: preds[PRIMARY_NAME][case_id] for case_id in subtype_eligible}
    return {
        "input_provenance": fingerprints | {
            "joined_case_count": len(ids),
            "primary_export_sheet_id": primary_id,
            "primary_export_matches_archived_sheet_id": primary_id in fingerprints.values(),
            "auxiliary_export_sheet_id": majority_id,
        },
        "metrics": {name: {arm: metrics(cases, pred) for arm, pred in preds.items()} for name, cases in scopes.items()},
        "paired": {
            name: {arm: paired(cases, pred, preds[PRIMARY_NAME]) for arm, pred in preds.items() if arm != PRIMARY_NAME}
            for name, cases in scopes.items()
        },
        "diagnostic_strata": {name: {arm: metrics(cases, pred) for arm, pred in preds.items()} for name, cases in strata.items()},
        "label_dispute_exclusion": {
            arm: metrics(undisputed, pred) for arm, pred in preds.items()
        },
        "exploratory_cascade": {
            "model_review_count": len(eligible),
            "metrics": metrics(primary, cascade),
            "against_lexicon_rules": paired(primary, preds["structured_text_rules"], cascade),
        },
        "prevalence_sensitivity": prevalence_sensitivity(primary, preds),
        "circular_subtype_probe": {
            "primary": metrics(primary, subtype_extension),
            "x3": metrics(strata["X3"], subtype_extension),
            "normal_complex": metrics(strata["text_strata_normal"], subtype_extension),
            "cascade_model_review_count": len(subtype_eligible),
            "cascade": metrics(primary, subtype_cascade),
            "label_dispute_exclusion": {
                "rules": metrics(undisputed, subtype_extension),
                "cascade": metrics(undisputed, subtype_cascade),
            },
        },
        "context": {name: metrics(primary, pred) | {"injection": injection_observations(primary, pred)} for name, pred in conditions.items()},
        "execution_audit": {
            "n": len(rows), "model": audit["model"], "seed": audit["seed"], "llm_calls": sum(row["llm_call_count"] for row in rows),
            "tiers": Counter(row["tier"] for row in rows), "routes": Counter(row["route"] for row in rows),
            "counts": {k: sum(bool(row[k]) for row in rows) for k in (
                "orchestrator_dispatched", "underwriting_pipeline_path", "cross_review_ran", "full_three_agent_path",
                "cross_review_escalated", "fallback", "error",
            )},
            "mean_seconds": mean(latencies), "median_seconds": median(latencies),
            "tool_requests": tool_requests,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--out", type=Path, help="Write JSON here instead of printing it.")
    output.add_argument("--check", action="store_true", help="Verify the committed V9 JSON without writing it.")
    args = parser.parse_args()
    result = build()
    if args.check:
        path = archive.RESULTS / "v9_reanalysis.json"
        expected = archive.load_from(path)
        if expected != result:
            changed = [name for name in sorted(expected.keys() | result.keys()) if expected.get(name) != result.get(name)]
            parser.exit(1, f"V9 reanalysis differs from {path.name}: {', '.join(changed)}\n")
        print("V9 reanalysis matches the committed results.")
        return
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out is None:
        print(text, end="")
    else:
        args.out.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
