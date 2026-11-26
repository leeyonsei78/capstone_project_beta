# Legacy terms results: paired reanalysis (2026-11-17)

Read-only reanalysis of saved v1 outputs; no model calls. V1 used the ambiguous reduced-payment (50%) prompt. Do not pool with the corrected local v2 experiment.

Accuracy counts abstentions and unparsed outputs as wrong. T2 minus T1 is paired by case and repetition, then bootstrapped over all 60 scenarios (2,000 draws, seed 20261117); all profiles and repetitions remain in the same cluster. These are descriptive post-hoc analyses of synthetic cases.

| Model | Paired outputs | T2 - T1 accuracy (pp) | 95% paired scenario CI (pp) |
|---|---|---|---|
| gpt-4o | 180 | -18.89 | [-27.78, -10.56] |
| gpt-4o-mini | 540 | -32.59 | [-45.37, -18.52] |
| qwen14b-16k | 180 | -14.44 | [-22.22, -6.11] |

## Known limits

- T1/T2 vary in both presentation and potentially relevant content. The differences above are not an isolated causal effect of formatting.
- The original prompt calls reduced payment 50%, but seven cases have an expected 25% payout and are scored in the same class. Original outputs are retained as exploratory evidence.
- The adaptation bootstrap was corrected separately in terms_report_ci_corrected_20261117.md; point estimates and accuracy are unchanged.
- GPT-4o and Qwen have one repetition, GPT-4o-mini three; scenario uncertainty does not establish run-to-run stability.
- No expert labels have been imported for the separate advisor experiment.

The revised local v2 run is governed by paper/design/local_terms_v2_protocol.md.
