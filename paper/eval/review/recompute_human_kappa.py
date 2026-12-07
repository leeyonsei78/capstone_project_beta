"""Recompute the reported human-rater agreement for the V8 audit.

Run from the repository root:

    python paper/eval/review/recompute_human_kappa.py

The published binary comparison collapses ``supplement`` and ``reject`` into
``investigate``.  The existing importer reports three-way agreement, so this
small standalone script makes the binary Cohen's kappa calculation explicit.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_RATER_DIR = HERE / "cases" / "rater_results" / "human_raters_20261127"


def load_labels(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {case_id: value["label"] for case_id, value in data["labels"].items()}


def binary(label: str) -> str:
    return "approve" if label == "approve" else "investigate"


def cohen_kappa(a: dict[str, str], b: dict[str, str]) -> tuple[float, float, int]:
    common = sorted(set(a) & set(b))
    if not common:
        raise ValueError("raters have no common cases")
    categories = sorted(set(a[c] for c in common) | set(b[c] for c in common))
    n = len(common)
    observed = sum(a[c] == b[c] for c in common) / n
    expected = sum(
        sum(a[c] == category for c in common) / n
        * sum(b[c] == category for c in common) / n
        for category in categories
    )
    if expected == 1:
        return (1.0 if observed == 1 else float("nan"), observed, n)
    return (observed - expected) / (1 - expected), observed, n


def fleiss_kappa(items: list[Counter[str]], categories: list[str]) -> float:
    if not items:
        raise ValueError("no items")
    n = sum(items[0].values())
    if n < 2:
        raise ValueError("at least two raters are required")
    total = len(items)
    proportions = {
        category: sum(item[category] for item in items) / (total * n)
        for category in categories
    }
    agreement = [
        (sum(item[category] ** 2 for category in categories) - n)
        / (n * (n - 1))
        for item in items
    ]
    p_bar = sum(agreement) / total
    p_e = sum(value * value for value in proportions.values())
    return (p_bar - p_e) / (1 - p_e)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rater-dir", type=Path, default=DEFAULT_RATER_DIR)
    args = parser.parse_args()

    paths = {
        "R02": args.rater_dir / "rater_R02.json",
        "R03": args.rater_dir / "rater_R03.json",
        "LINA": args.rater_dir / "rater_LINA.json",
    }
    raters = {rater: load_labels(path) for rater, path in paths.items()}

    print("Available raters:", ", ".join(raters))
    r01 = args.rater_dir / "rater_R01.json"
    print("R01:", "available" if r01.exists() else "not found")

    for left, right in (("R02", "R03"), ("R02", "LINA"), ("R03", "LINA")):
        raw_kappa, raw_agreement, n = cohen_kappa(
            raters[left], raters[right]
        )
        binary_kappa, binary_agreement, _ = cohen_kappa(
            {case: binary(label) for case, label in raters[left].items()},
            {case: binary(label) for case, label in raters[right].items()},
        )
        print(
            f"{left}-{right}: "
            f"3-way kappa={raw_kappa:.6f}, "
            f"binary kappa={binary_kappa:.6f}, "
            f"binary agreement={binary_agreement:.3f}, n={n}"
        )

    common = sorted(set.intersection(*(set(labels) for labels in raters.values())))
    three_way_items = [
        Counter(raters[rater][case] for rater in raters) for case in common
    ]
    binary_items = [
        Counter(binary(raters[rater][case]) for rater in raters) for case in common
    ]
    three_way = fleiss_kappa(
        three_way_items, ["approve", "supplement", "reject"]
    )
    binary_agreement = fleiss_kappa(
        binary_items, ["approve", "investigate"]
    )
    print(f"Fleiss 3-way kappa={three_way:.6f}, n={len(common)}")
    print(f"Fleiss binary kappa={binary_agreement:.6f}, n={len(common)}")


if __name__ == "__main__":
    main()
