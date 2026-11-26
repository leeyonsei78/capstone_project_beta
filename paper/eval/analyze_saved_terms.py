"""Read-only paired accuracy analysis of legacy term outputs; never calls a model."""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

REVIEW = Path(__file__).parent / "review"
sys.path.insert(0, str(REVIEW))
import score_terms as ST  # noqa: E402


def build():
    cases = {c["case_id"]: c for c in json.loads(ST.CASES.read_text(encoding="utf-8"))}
    lines = ["# Legacy terms results: paired reanalysis (2026-11-17)", "",
             "Read-only reanalysis of saved v1 outputs; no model calls. V1 used the ambiguous reduced-payment (50%) "
             "prompt. Do not pool with the corrected local v2 experiment.", "",
             "Accuracy counts abstentions and unparsed outputs as wrong. T2 minus T1 is paired by case and repetition, "
             "then bootstrapped over all 60 scenarios (2,000 draws, seed 20261117); all profiles and repetitions remain "
             "in the same cluster. These are descriptive post-hoc analyses of synthetic cases.", "",
             "| Model | Paired outputs | T2 - T1 accuracy (pp) | 95% paired scenario CI (pp) |",
             "|---|---|---|---|"]
    for model in ("gpt-4o", "gpt-4o-mini", "qwen14b-16k"):
        runs = ST.load(model, cases)
        first = {(r["case_id"], r["rep"]): r for r in runs["T1"]}
        second = {(r["case_id"], r["rep"]): r for r in runs["T2"]}
        if first.keys() != second.keys():
            raise ValueError(f"Unmatched conditions for {model}")
        grouped = defaultdict(list)
        for key, row in first.items():
            other = second[key]
            grouped[row["scenario"]].append(int(other["decision"] == other["expected"]) -
                                             int(row["decision"] == row["expected"]))
        if len(grouped) != 60 or len({len(v) for v in grouped.values()}) != 1:
            raise ValueError(f"Expected 60 equally weighted scenario clusters for {model}")
        means = [sum(v) / len(v) for v in grouped.values()]
        rng = random.Random(20261117)
        boot = sorted(sum(rng.choice(means) for _ in means) / len(means) for _ in range(2000))
        lines.append(f"| {model} | {len(first)} | {100 * sum(means) / len(means):.2f} | "
                     f"[{100 * boot[50]:.2f}, {100 * boot[1949]:.2f}] |")
    lines += ["", "## Known limits", "",
              "- T1/T2 vary in both presentation and potentially relevant content. The differences above are not an "
              "isolated causal effect of formatting.",
              "- The original prompt calls reduced payment 50%, but seven cases have an expected 25% payout and are "
              "scored in the same class. Original outputs are retained as exploratory evidence.",
              "- The adaptation bootstrap was corrected separately in terms_report_ci_corrected_20261117.md; "
              "point estimates and accuracy are unchanged.",
              "- GPT-4o and Qwen have one repetition, GPT-4o-mini three; scenario uncertainty does not establish "
              "run-to-run stability.",
              "- No expert labels have been imported for the separate advisor experiment.", "",
              "The revised local v2 run is governed by paper/design/local_terms_v2_protocol.md."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    report = build()
    path = REVIEW / "results" / "legacy_terms_paired_reanalysis_20261117.md"
    path.write_text(report, encoding="utf-8")
    print(path)
