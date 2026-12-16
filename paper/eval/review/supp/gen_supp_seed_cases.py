"""Generate an independent-SEED replication set with the unchanged V9.1 generators.

What this does and does not give you
------------------------------------
The case *templates* are hardcoded in `gen_cases.py` (`DESC_BY_CODE`: two Korean descriptions per
procedure code; `gen_complex_cases.py` reuses `G.describe` and its own tooth/sibling patterns).
A new seed therefore resamples which template, tooth, amount, limit and history each case gets,
but the wording pool, the planted definitions and the label rules stay exactly the same. That is a
resampling replication, **not** the "independent templates" that Section 9 of the manuscript calls
for. Nothing here can produce new wording without editing the generators, which would break the
frozen V9 artefacts; see V9_1_SUPPLEMENTARY_PREREGISTRATION.md §2.2 for the options.

Safety
------
`gen_cases.py` writes to `paper/eval/review/cases/` unconditionally. Running it in place would
overwrite the frozen blind sheets, keys and case files that V9 depends on. This wrapper redirects
both generators' module-level `OUT` to a new directory and refuses to run if the target resolves to
the frozen cases directory. The frozen artefacts are read-only here.

Usage
  python -X utf8 paper/eval/review/supp/gen_supp_seed_cases.py --dry-run
  python -X utf8 paper/eval/review/supp/gen_supp_seed_cases.py --seed 20261217
  python paper/eval/review/supp/gen_supp_seed_cases.py --seed 7 --out /tmp/try_seed7   # test runs
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW))

import gen_cases as G            # noqa: E402
import gen_complex_cases as GC   # noqa: E402
import make_review_html as H     # noqa: E402

FROZEN = (REVIEW / "cases").resolve()
DEFAULT_SEED = 20261217
ANSWER_FILES = ("cases_claims.json", "cases_apps.json", "cases_claims_complex.json",
                "review_claims.csv", "review_apps.csv", "blind_key.json", "blind_key_complex.json")
PUBLIC_FILES = ("review_claims_blind.csv", "review_apps_blind.csv",
                "review_claims_complex_blind.csv", "review_blind.html", "MANIFEST.json",
                ".gitignore")

GITIGNORE = """# Seed-replication set: the blind sheets are inputs and are committed; the answer files are
# withheld from the repository until the analysis is locked (see
# V9_1_SUPPLEMENTARY_PREREGISTRATION.md §5). MANIFEST.json carries their SHA-256 so the
# commitment is checkable before they are published.
cases_*.json
review_claims.csv
review_apps.csv
blind_key*.json
rater_results/
"""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_target(target: Path):
    resolved = target.resolve()
    if resolved == FROZEN or FROZEN in resolved.parents:
        raise SystemExit(f"{target} is inside the frozen cases directory; refusing to write there")
    if resolved.exists() and any(resolved.iterdir()):
        raise SystemExit(f"{target} already exists and is not empty; choose another --out")


def generate(seed: int, target: Path) -> dict:
    claims, apps = G.generate(seed)
    # gen_complex_cases keeps its own module-level OUT, so both globals must be redirected.
    G.OUT = target
    GC.OUT = target
    G.write(claims, apps, seed)
    complex_cases = GC.generate(seed + 1)     # original pair is 20261115 / 20261116
    GC.write(complex_cases, seed + 1)
    html, dataset_id = H.build(cases_dir=target)
    (target / "review_blind.html").write_text(html, encoding="utf-8")
    (target / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
    manifest = {
        "set": "v9.1 seed replication",
        "seed_base_generator": seed,
        "seed_complex_generator": seed + 1,
        "generators_sha256": {name: sha256(REVIEW / name) for name in
                              ("gen_cases.py", "gen_complex_cases.py", "make_review_html.py")},
        "counts": {"basic_claims": len(claims), "applications": len(apps),
                   "complex_claims": len(complex_cases),
                   "total": len(claims) + len(apps) + len(complex_cases)},
        "dataset_id": dataset_id,
        "public_files_sha256": {name: sha256(target / name) for name in PUBLIC_FILES
                                if (target / name).exists()},
        "withheld_answer_files_sha256": {name: sha256(target / name) for name in ANSWER_FILES},
        "note": ("Labels are produced by the frozen generators, not by experts. The audit trail "
                 "should cite this MANIFEST and the seed; the answer files stay out of the "
                 "repository until the analysis is locked."),
    }
    (target / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    target = (args.out or REVIEW / "cases_supp" / f"seed_{args.seed}").resolve()

    if args.dry_run:
        print(json.dumps({
            "target": str(target), "seed": args.seed, "complex_seed": args.seed + 1,
            "frozen_dir": str(FROZEN), "writes_frozen": False,
            "generators_sha256": {name: sha256(REVIEW / name) for name in
                                  ("gen_cases.py", "gen_complex_cases.py")},
            "planned_counts": {"basic_claims": 150, "applications": 90, "complex_claims": 74},
            "withheld_answer_files": list(ANSWER_FILES),
            "template_note": "DESC_BY_CODE in gen_cases.py is fixed: new seed, same wording pool",
        }, ensure_ascii=False, indent=2))
        return

    check_target(target)
    target.mkdir(parents=True, exist_ok=True)
    manifest = generate(args.seed, target)
    print(json.dumps({k: manifest[k] for k in ("seed_base_generator", "seed_complex_generator",
                                               "counts", "dataset_id")},
                     ensure_ascii=False, indent=2))
    print("\nwithheld answer files (SHA-256 to record in the preregistration):")
    for name, digest in manifest["withheld_answer_files_sha256"].items():
        print(f"  {digest}  {name}")
    print(f"\nwrote blind sheets + MANIFEST to {target}")


if __name__ == "__main__":
    main()
