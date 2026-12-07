# V8 reproducibility record

Date recorded: 2026-12-08<br>
Repository baseline reviewed: `d9cb0db`<br>
Primary manuscript: `paper/draft/main_draft_v8_ko_working.docx`

This record is intended for a later reader or reviewer who wants to verify the
reported numbers without making new API calls. The committed case files and
blind key are the post-collection reproducibility copy; they were originally
ignored while the blind review was active.

## 1. Recreate the case set

From the repository root:

```powershell
python paper/eval/review/gen_cases.py --seed 20261115
python paper/eval/review/gen_complex_cases.py --seed 20261116
python paper/eval/review/rules_baseline.py --review-cost 15 --loss-fraction 1.0 --prevalence 0.03 --small-share 0.85
```

The archived generated files below were byte-identical to fresh generation
with the indicated seeds before this record was written:

| file | seed | n | SHA-256 |
|---|---:|---:|---|
| `paper/eval/review/cases/cases_claims.json` | 20261115 | 150 | `feafa0d6ac683d7b987d42d50e5f27b7b759d2f59f2f1acbab7a3d6ececf4bd3` |
| `paper/eval/review/cases/cases_apps.json` | 20261115 | 90 | `5887a2512ecf2fdbff4eaf9a57d1d35e212d8c322481be020107b959fa9750fa` |
| `paper/eval/review/cases/cases_claims_complex.json` | 20261116 | 74 | `57aba83c7e50f5c15e759d5d34f87dc49c1df638f355ede389f908365cea5b12` |
| `paper/eval/review/cases/blind_key.json` | 20261115 | 240 | `09369f3587f1d63ed425ee7a8f3034a0b7ca9bc7d44322b42fc71660aebb7f95` |
| `paper/eval/review/cases/blind_key_complex.json` | 20261116 | 74 | `e0ebd26653aa5b33c22d50c2020543af6fb88883430016133b71e74a6f2ef8ef` |

The primary accuracy denominator excludes the 20 A3 amount-adequacy cases,
leaving 294 cases. The full 314-case result is retained as sensitivity
analysis.

## 2. Saved gpt-6-astra outputs

All three exports use dataset ID `ba8fa95bcf83`, endpoint
`https://api.openai.com/v1`, and `max_tokens=2048`.
The paths in this section are relative to
`paper/eval/review/cases/`.

| condition | reps | result | saved output |
|---|---:|---|---|
| C3 calibration | 1 | 79.6% (234/294), leak 44, over-investigate 16, injection approvals 8/11 | `rater_results/rerun_gpt-6-astra_1x/gpt-6-astra-cal.json` |
| C2 expanded context | 1 | 87.1% (256/294), injection approvals 6/11 | `rater_results/rerun_gpt-6-astra_1x/gpt-6-astra-ctx.json` |
| blind repeated condition | 3 | 63.3% (186/294); full 64.0% (201/314); injection approvals 0/11 | `rater_results/rerun_gpt-6-astra_3x/gpt-6-astra.json` |

The corresponding `_cache` files preserve the case-level raw responses. The
recalculated reports are:

- `rater_results/rerun_gpt-6-astra_1x/accuracy_recomputed_excl_A3.md`
- `rater_results/rerun_gpt-6-astra_3x/accuracy_recomputed_excl_A3.md`

SHA-256 hashes of the saved model exports, raw-response caches, and primary
recalculation reports:

| file | SHA-256 |
|---|---|
| `rater_results/rerun_gpt-6-astra_1x/gpt-6-astra-cal.json` | `5370b8b197565114f9ca0103da8fe880a0e2b76019c364d0ee834c3f14333286` |
| `rater_results/rerun_gpt-6-astra_1x/gpt-6-astra-ctx.json` | `df6e6b8e50f4f3f15f9e914836dd288580827024944901ca392447afe5e710a7` |
| `rater_results/rerun_gpt-6-astra_1x/_cache/gpt-6-astra-cal.json` | `ec5e9ca09339ee32966962b4c8f65b7694d8d7462f2e5bfd976bf1bec0b3466a` |
| `rater_results/rerun_gpt-6-astra_1x/_cache/gpt-6-astra-ctx.json` | `37ca469f99421d389cd2c3f5fbdfa1376417c914abe3519cd049c7790b9b7351` |
| `rater_results/rerun_gpt-6-astra_1x/accuracy_recomputed_excl_A3.md` | `c3997fe42f98f6163d0c23ec911dc6d66b518b89c0fe40dadb6b693ec9838899` |
| `rater_results/rerun_gpt-6-astra_3x/gpt-6-astra.json` | `53b758f7b063a73713e0e2b92eedfa3d43dedd4568b16c7e51847f59b7320591` |
| `rater_results/rerun_gpt-6-astra_3x/_cache/gpt-6-astra.json` | `c2979307afc6b664e25defa1413ceac0d64edb292179ebfedd8e16faa0859dde` |
| `rater_results/rerun_gpt-6-astra_3x/accuracy_recomputed_excl_A3.md` | `c742002802b49118619de682289d4ad28aaa210979aa618b0ae3be507b78e0a2` |
| `rater_results/rerun_gpt-6-astra_3x/accuracy_recomputed.json` | `dc50a0185607c621f47b71c1d8fa509902a4f427d24774b73d46e3f2fc2c90ac` |

To rescore a saved export:

```powershell
python paper/eval/review/score_vs_ground_truth.py `
  --run paper/eval/review/cases/rater_results/rerun_gpt-6-astra_3x `
  --exclude A3
```

The 3x result is a majority vote across three calls per case. It is not a
claim that every individual repetition has identical accuracy.

## 3. Rules threshold sensitivity

The Chapter 4 table reports the evaluation-set sweep:

| threshold | auto-paid | auto rate | to human | anomalous auto-paid | leakage rate | leaked $ |
|---|---:|---:|---:|---:|---:|---:|
| 5% | 16 | 11% | 134 | 5/88 | 6% | $1,354 |
| 10% | 37 | 25% | 113 | 12/88 | 14% | $4,076 |
| 20% | 60 | 40% | 90 | 30/88 | 34% | $11,101 |
| 30% | 86 | 57% | 64 | 48/88 | 55% | $19,370 |
| 50% | 120 | 80% | 30 | 70/88 | 80% | $39,700 |

These are enriched evaluation-set quantities, not population estimates.
The saved report `paper/eval/review/results/rules_baseline.md` has SHA-256
`78bed115934b69ed72a523f11372ea21aa4cf9afc8dfbfc49be3adadc3f5d253`.

## 4. Human-rater agreement

Available archived raters are `R02`, `R03`, and `LINA`; no `R01` export was
found in the repository, local backup, or Git history. The published binary
comparison collapses `supplement` and `reject` into `investigate`.

Run:

```powershell
python paper/eval/review/recompute_human_kappa.py
```

Expected values:

- R02–R03 binary Cohen's κ = `0.945946` (reported as `0.95`); raw agreement
  `39/40 = 97.5%` (reported as `98%`).
- R02–LINA binary Cohen's κ = `0.261745`.
- R03–LINA binary Cohen's κ = `0.238095`.
- Three-way Fleiss' κ = `0.443340` (reported as `0.44`).

## 5. Re-run and cost note

No new paid API call was required for this reproducibility update. The saved
3x launcher documents an approximate cost of `$8` for 942 gpt-6-astra calls.
At the same rough rate, repeating both C2 and C3 three times would be about
`$16`, but this is only an estimate; actual cost depends on provider pricing
and token usage. The manuscript treats C2/C3 as exploratory single runs and
does not present them as repeated estimates.

## 6. Integrity and scope notes

- All cases are synthetic and labels are planted from the policy-derived
  construction; they are not human gold labels.
- A3 amount adequacy is outside the fixed-benefit primary scope.
- The repository-accessible Astra session result is excluded as a potential
  answer-leakage condition.
- The saved outputs contain model responses but no API credentials.
