# Seed-replication sets (`cases_supp/`)

Generated, never hand-edited. One directory per seed:

```
paper/eval/review/cases_supp/seed_20261217/
```

Created by `python -X utf8 paper/eval/review/supp/gen_supp_seed_cases.py --seed 20261217`
(see `V9_1_SUPPLEMENTARY_PREREGISTRATION.md` §2.2).

What goes into git and what does not:

| Files | In git? | Why |
|---|---|---|
| `review_claims_blind.csv`, `review_apps_blind.csv`, `review_claims_complex_blind.csv`, `review_blind.html` | yes | the blind inputs; they contain no label and no key |
| `MANIFEST.json` | yes | seed, generator hashes, dataset id, and the SHA-256 of every withheld answer file |
| `.gitignore` | yes | keeps the answer files out of the directory's commits |
| `cases_*.json`, `blind_key*.json`, `review_claims.csv`, `review_apps.csv`, `rater_results/` | **no**, until the analysis is locked | they decode the labels. Publish them after `seed_analysis.json` and the exports are committed, so the published answer file cannot be altered between the run and the write-up. |

The frozen V9 set in `paper/eval/review/cases/` is **read only**. Do not generate into it.
