"""Pick ~40 memo-rich claim cases for human-expert validation and write their blind ids.

"Memo-rich" = cases where the free-text narrative (치료설명) is central to the judgment, i.e. the anomaly
types a deterministic rule cannot settle from structured fields alone: A2 (code-narrative mismatch),
the complex upcoding / text-only tiers (X1-X3), plus A5 (exclusion/waiting, terms-dependent) and some
normal controls. A3 (amount adequacy) is excluded as out-of-scope (paper Section 3.3); A1/A4 (duplicate,
split) are rule-catchable from ids/history, not memo-dependent, so they are left out of this subset.

  python select_validation_subset.py            -> writes cases/subset_memo40.json (list of blind ids)

Deterministic: cases are taken in sorted case_id order per type, so the subset is reproducible.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
CASES = HERE / "cases"

# anomaly type -> how many to take (claims)
QUOTA = {"A2": 10, "A5": 6, "X2a": 4, "X2b": 4, "X3": 4, "X1": 2, "none_base": 6, "none_complex": 4}


def main():
    base = json.loads((CASES / "cases_claims.json").read_text(encoding="utf-8"))
    comp = json.loads((CASES / "cases_claims_complex.json").read_text(encoding="utf-8"))
    key = json.loads((CASES / "blind_key.json").read_text(encoding="utf-8"))
    key.update(json.loads((CASES / "blind_key_complex.json").read_text(encoding="utf-8")))
    cid2bid = {v: k for k, v in key.items()}

    buckets = {k: [] for k in QUOTA}
    for c in base:
        a = c["anomaly"]
        if a in ("A2", "A5"):
            buckets[a].append(c["case_id"])
        elif a == "none":
            buckets["none_base"].append(c["case_id"])
    for c in comp:
        a = c["anomaly"]
        if a in ("X1", "X2a", "X2b", "X3"):
            buckets[a].append(c["case_id"])
        elif a == "none":
            buckets["none_complex"].append(c["case_id"])

    chosen_cids = []
    for k, n in QUOTA.items():
        picks = sorted(buckets[k])[:n]
        if len(picks) < n:
            print(f"WARNING: {k} wanted {n}, only {len(picks)} available")
        chosen_cids += picks

    bids = sorted(cid2bid[c] for c in chosen_cids)
    (CASES / "subset_memo40.json").write_text(json.dumps(bids, ensure_ascii=False, indent=1), encoding="utf-8")

    # label balance (planted) for a sanity line
    label_of = {c["case_id"]: c["label"] for c in base + comp}
    from collections import Counter
    lab = Counter(label_of[c] for c in chosen_cids)
    print(f"selected {len(bids)} blind ids -> {CASES / 'subset_memo40.json'}")
    print("by type:", {k: len(sorted(buckets[k])[:QUOTA[k]]) for k in QUOTA})
    print("planted label balance:", dict(lab))


if __name__ == "__main__":
    main()
