# V9.1 Supplementary Experiment — Pre-registration

Audience: the author, the co-authors, and (if the editor asks) the ESWA reviewers.
Status: **written and frozen before any supplementary model call.** Committed on branch
`exp/v9.1-supplementary`, based on `paper/affiliation-independent-v9.1` (`b967279`).
Nothing in this document may be edited after the first supplementary run except by appending to the
deviations log in §11.

Manuscript version it serves: `paper/draft/main_draft_v9_1_scie_en.md` (V9.1).

## 0. 한국어 요지 (확인용)

- **왜 하나**: V9.1의 주 비교군(LLM)은 gpt-5.5 한 번의 블라인드 호출 결과이고, §9는 "독립 템플릿과
  독립 판정자로 다시 추정해야 한다"고 스스로 한계를 적었다. 심사자가 물을 것은 ① 그 결론이
  gpt-5.5 한 모델의 우연인가 ② 숫자가 고정 자산인가, 두 가지다. 이 실험은 ①에 답한다.
- **무엇을 하나**: 같은 314건·같은 프롬프트·같은 배치로 **로컬 오픈웨이트 3종**(gemma4:12b,
  gemma4:26b, qwen2.5:32b)을 집 PC Ollama에서 다시 판정하고, gpt-5.5 저장 결정과의 일치도(κ)와
  R0/R1/R2 대비 정확도·McNemar를 낸다. 새 시드(20261217) 재현 세트와 공개 데이터 후보 조사도
  함께 준비했지만, 모델 호출은 이 문서 확정 후에만 한다.
- **미리 정한 주장**: 로컬 모델 전부가 R2보다 정확도가 낮을 것(H1, Holm 보정), gpt-5.5와의 κ는
  0.60 미만일 것(H3, 서술적). 결과가 반대로 나와도 그대로 보고하고 원고 주장을 줄인다.
- **비용·시간**: API 비용 0원. 집 PC에서 모델별 0.5~6시간, 총 4~9시간(야간 1회). 실측 근거는 §7.
- **확정이 필요한 결정**: §10의 4개(실행 여부, 모델 3종 확정, 원고 반영 위치, 새 시드 실행 여부).
- **실행 안내**: `paper/eval/review/supp/README.md` (PC 명령·예상 시간·산출물 경로).

## 1. What this supplement is for

V9.1's primary comparison is one archived blind call of `gpt-5.5-2026-04-23`. Section 9 of the
manuscript already concedes that the rule comparators were built after the frozen benchmark was
available and that the result should be re-estimated with independent templates and adjudicators.
Two questions that an ESWA reviewer can reasonably ask are not answered by V9.1:

1. **Model generality.** Is "R2 beats the LLM" a property of the decision layer, or of one API
   model on one day? V9.1 reports a 62.9%–72.4% spread across models (§8.2, fourth caution) but the
   only local models in the repository (qwen14b-16k, deepseek-r1-16k) were never scored against
   R1/R2 in the manuscript.
2. **Reproducibility of the number.** The primary export's prompt bytes, temperature and seed were
   not preserved, so run-to-run variance is unmeasured. A locally executed arm with saved requests,
   saved responses, a fixed digest and a fixed seed is fully reproducible and costs nothing.

This supplement answers both with a **new, independent execution** on the *same frozen inputs*. It
does not replace the gpt-5.5 arm, does not re-score it, and does not touch any V9/V9.1 artefact.

## 2. Design

### 2.1 Component A — additional local models on the frozen benchmark (primary)

Inputs: the committed blind sheets `review_blind.html`, `review_claims_blind.csv`,
`review_apps_blind.csv`, `review_claims_complex_blind.csv` — 314 cases, no labels, no answer key,
no repository tools offered to the model. The rebuilt rows are checked case-by-case against the
saved requests of the archived local runs (`--dry-run` cross-check, currently passing for both
qwen and deepseek).

Conditions held identical to the archived local arms: the same system prompt
(`run_ai_blind_raters.SYSTEM`, imported, SHA-256 in the plan file), batch size 10, `format=json`,
`think=false`, `temperature=0`, `num_ctx=4096`, `num_predict=1600`, one request per batch, 32
batches, no few-shot examples, no chain-of-thought request.

Conditions that intentionally differ, and are written into every export's provenance:
option `seed=20261217` (the archive used 20261119) and **one shared row order for all new models**
(`ai-blind-20261119:supp`); the archived runs shuffled per rater name. A shared order is what makes
the batch composition identical across the new models, which is what the model-to-model comparison
needs. Order effects within a batch are a known, disclosed limitation (also present in V9).

### 2.2 Component B — seed replication (secondary)

`gen_supp_seed_cases.py` regenerates 150 basic claims + 90 applications + 74 complex claims from
the unchanged generators with base seed **20261217** and complex seed **20261218** (the original
pair is 20261115/20261116, i.e. +1), writes them to `cases_supp/seed_20261217/`, and builds a
fresh blind sheet with its own dataset id.

**What this can and cannot test.** The templates are hardcoded: `DESC_BY_CODE` holds two Korean
descriptions per procedure code and `gen_complex_cases.py` reuses them; the tooth, sibling-code and
injection patterns are fixed. A new seed therefore resamples combinations but not wording. This is a
*resampling replication*, **not\*** the "independent templates" §9 asks for. That cannot be produced
without editing the generators, which would break the frozen V9 artefacts and would also change the
planted definitions. Options and their costs are listed in §12; the decision belongs to the author.

A consequence worth stating in advance: R0/R1 are deterministic functions of the planted anomaly
kinds, so their aggregate accuracy on this benchmark is essentially seed-invariant. In a trial run
(seed 7, discarded) R0 scored 61.9% and R1 88.1% on both sets, R2 95.9% → 95.2%. The seed arm has
almost no power to test the rule arms; its only informative output is how the *models* behave on
unseen text combinations, and whether R2's lexicon coverage depends on the wording pool.

### 2.3 Component C — external data (feasibility only, not executed)

`paper/eval/review/V9_1_PUBLIC_DATA_CANDIDATES.md` records what actually exists, with licences,
label availability and cost. Nothing in this supplement is scored on external data, and no external
data is claimed.

## 3. Model set, run order and completion rules

Declared candidate set (also in `run_supp_local_raters.DECLARED`, order = run order):

| # | Ollama tag | Family | Download | Role |
|---|---|---|---:|---|
| 1 | `gemma4:12b` | Google Gemma 4, dense 12B | 7.6–8.0 GB | preregistered |
| 2 | `gemma4:26b` | Google Gemma 4, MoE 25.2B total / 3.8B active | 16–19 GB | preregistered |
| 3 | `qwen2.5:32b` | Alibaba Qwen2.5, dense 32.8B | 20 GB | preregistered |
| 4 | `llama3.1:8b` | Meta Llama 3.1, dense 8B | ≈4.7 GB | labelled fallback |

Rationale for this set: two families that do not appear in V9 (Google; Meta) and one scale
escalation inside the family V9 already ran (Qwen2.5 14B → 32B, a different checkpoint, not the same
model). The archived `qwen14b-16k` and `deepseek-r1-16k` are **not** re-run. `llama3.1:8b` is a
fallback only: its Korean competence is weak, so a poor score there would be confounded by language
and it cannot serve as a primary arm.

**A model is "completed"** when all 32 batches validate (exactly one valid label per supplied id,
4-value tuples or a keyed object, `done_reason=stop`, request byte-equal to the reconstructed
request) and the export is marked complete. Incomplete runs are never imputed, never partially
scored: they appear in the report as excluded, with the count of missing labels.

**Failure rule.** The most likely failure is a truncated JSON: `num_predict=1600` is kept for
comparability with the archived arms, so a model that writes longer memos can hit the ceiling
(`done_reason="length"`). That is a failure of the condition, not of the batch: it is retried once
identically, then reported as a failed model. Raising `num_predict` for one model would be a
protocol change and would be reported as a separate condition, not merged (the DeepSeek precedent).
A batch that cannot be parsed is retried once with the *identical* request. If it
fails twice, the run stops, the raw responses are kept under `audit/failures/`, and the model is
reported as failed. The prompt, the schema, the temperature and the batch contents are never edited
to make a batch pass. If a model has to be re-run under different options, it is reported as a
**separate condition** (the precedent is the archived DeepSeek `/api/generate` protocol change,
documented in `ai_proxy_20261119/README.md`), not merged.

**Fallback rule.** If a preregistered model fails or cannot fit the machine, `llama3.1:8b` may be
run and enters the report as a labelled fallback arm, outside the confirmatory family. If fewer than
two models complete, the arm is reported descriptively and no confirmatory claim is made.

## 4. Outcomes and statistics

Primary scope, as in V9.1: 294 cases, excluding the 20 A3 unit-price cases whose premise does not
answer the fixed-benefit question. 314-case values are reported as sensitivity. Positive class =
`investigate` (referral); negative = `approve`.

Primary outcome: **accuracy** = (TP+TN)/n. Secondary: referral recall TP/(TP+FN), specificity
TN/(TN+FP), missed referrals (FN), unnecessary referrals (FP).

Tests: two-sided **exact McNemar** on paired correct/incorrect, per case id, against R2 (primary
contrast) and against R1, R0 and the archived gpt-5.5 arm (descriptive). Differences in accuracy use
the V9 formula; the confidence interval is the case-independent paired normal approximation already
used in V9, and inherits the same caveat (generated templates induce dependence).

Agreement with the archived gpt-5.5 decisions: raw agreement and **Cohen κ** on the 294 primary
cases, plus the 2×2 crosstab and the number of approvals per arm.

## 5. Hypotheses and decision rules

Fixed before running. α = 0.05, two-sided. Holm correction over the **realized** family of completed
models (m = number of completed models, 1 ≤ m ≤ 4); no other contrast enters the confirmatory family.

**H1 (confirmatory).** Every completed supplementary model is less accurate than R2 on the 294
primary cases.
Supported if (a) for every completed model the point difference favours R2, and (b) at least one
model's Holm-adjusted McNemar p < 0.05 with R2 more accurate. Not supported if any model's accuracy
is higher than R2's by a Holm-significant margin; otherwise reported as inconclusive. If H1 is not
supported, the manuscript sentence "strengthened rules exceed the blind LLM" must be narrowed to the
model(s) tested, and §10's conclusion must be revised accordingly by the author.

**H2 (descriptive).** The "fewer missed referrals" property is model-general: every completed
model's referral recall is at least R2's recall (92.2%, 141/153). Reported as counts and a direction;
no test, because 153 positives and a single fixed benchmark cannot support inference.

**H3 (descriptive, predeclared thresholds).** The V9 primary arm is not a model-invariant estimate of
"the LLM". Two readings are fixed in advance:
model-invariance fails if Cohen κ(model, gpt-5.5) < 0.60, or if |Δaccuracy| ≥ 10 percentage points.
Both are reported for every completed model; neither is a test. Reference points computed from the archived
exports with `analyze_supp_models.py --include-existing` while this kit was written: qwen14b-16k
κ = 0.220 (56.8% raw agreement, 160/294 correct), deepseek-r1-16k κ = 0.283 (70.4%, 158/294),
against gpt-5.5's 213/294. These are not new results; they show that the archived local arms already
fail the H3 thresholds, which is why H3 is stated as descriptive.

**H4 (secondary, seed arm).** On the new seed, the ordering replicates: R2 ≥ 90% accuracy, and every
completed model scores below R2. Reported descriptively; a failure to replicate is reported as a
failure and blocks any claim that the ordering is seed-robust.

**Exploratory, no pre-specified direction:** per-stratum accuracy (basic 130 / complex 74 /
applications 90), the 11 instruction-bearing cases, the 6 expert-disputed cases (n = 288 sensitivity),
and the label distribution of each model (a model that approves nearly everything cannot be compared
on accuracy alone — approval counts are therefore always reported next to accuracy).

## 6. Sample, exclusions, and what is never done

- Sample: all 314 frozen cases; primary 294. No case is added, removed or reweighted.
- The 20 A3 exclusions are the pre-existing V9.1 scope decision, not a new exclusion.
- The six disputed records (CX-L3-063/064/065, CL-L-077/078, CL-L-001) stay in the primary analysis
  and are removed only in the n = 288 sensitivity analysis.
- No imputation, no partial-batch scoring, no "best of n", no prompt tuning, no threshold tuning,
  no label swapping to match gpt-5.5.
- No new API call to gpt-5.5 or gpt-6-astra. The API arms are frozen; this supplement adds local
  executions only.
- No human label is imported, and no export produced here is labelled "expert".

## 7. Time and machine budget (from measured runs, not guesses)

Measured on the archived local arms (32 batches × 10 cases, same conditions):

| Archived arm | Parameters | Weights | Generation speed | Wall clock, 314 cases |
|---|---|---:|---:|---:|
| `deepseek-r1-16k` | 8.2B | 5.2 GB (fits the 6 GB GPU) | 10.88 tok/s | 1,448 s ≈ 24 min |
| `qwen14b-16k` | 14.8B | 9.0 GB (does not fit) | 1.99 tok/s | 4,885 s ≈ 81 min |

The 4.5× gap comes from VRAM residency, not from parameter count. The home machine is 32 GB RAM with
a 6 GB GPU (recorded in memory; `pc_preflight.ps1` re-captures it into
`results/v9_1_supp_models/pc_env.json`). Projections for the declared set, which the first-batch ETA
printed by the runner will replace with a measurement:

| Model | Expected regime | Projected wall clock |
|---|---|---:|
| `gemma4:12b` | 8 GB, partially offloaded | 0.7–1.7 h |
| `gemma4:26b` | 18 GB in RAM, MoE with 3.8B active | 0.5–1.5 h (RAM-pressure risk) |
| `qwen2.5:32b` | 20 GB dense, RAM-bandwidth bound | 2–6 h |
| `llama3.1:8b` | 4.7 GB, fits the GPU | 0.4–0.6 h |

Total: roughly 4–9 h of unattended night-time compute for the three preregistered models, 0 API cost,
≈ 12 GB of downloads. Every batch is checkpointed, so an interruption costs at most one batch.

## 8. Blindness and the answer-key policy for the seed set

- Frozen benchmark: the answer keys are already public (disclosed in V9.1 §9). This arm therefore does
  **not** claim a blind test. What it can claim is that the local models are open-weight checkpoints
  whose weights predate the 2026-11-15 publication of the generators, so training-set contamination
  with these synthetic texts is implausible — and that the execution is fully reproducible from saved
  requests and responses.
- Seed set: the blind sheet (`review_*_blind.csv`, `review_blind.html`) is committed; the answer files
  (`cases_*.json`, `blind_key*.json`, unblinded CSVs) are **withheld** and only their SHA-256 appears
  in `MANIFEST.json` before the run. They are published after the analysis is locked. A public
  generator plus a public seed is inherently regenerable, so this is a commitment device, not secrecy;
  it does prevent the answer file from being altered between run and write-up.
- `dataset_id`: supplementary exports carry the current three-sheet id `ba8fa95bcf83`. The archived
  primary export carries `aa25553d314f` (claims + applications only, before the complex sheet was
  added to the HTML). Both are recorded; the difference is explained in V9.1 §3.3 and does not affect
  scoring.

## 9. Analysis plan (exact order of operations)

1. `run_supp_local_raters.py --dry-run` — rebuild the 314 rows, cross-check them against the archived
   requests. Abort if any id or fact differs.
2. `run_supp_local_raters.py --models <tag>` — 32 batches, checkpointed, ETA after batch 1.
3. `validate_supp_local_raters.py` — every request, every response, the export, one label per id.
4. `analyze_supp_models.py` — the tables in §5, JSON + Markdown, Holm over completed models.
5. `gen_supp_seed_cases.py` and `evaluate_supp_seed.py` — the seed arm (component B).
6. Freeze: record commit hashes, `pc_env.json`, `validation_report.json`, `supp_analysis.md`,
   `seed_analysis.md` in §11 and in the manuscript's data-availability sentence.

Scripts are under `paper/eval/review/supp/` (PC instructions in `supp/README.md`); `python -m pytest -q paper/eval/review/supp/test_supp_kit.py`
runs 16 offline tests (fake Ollama, no network) and passes on the frozen checkout.

## 10. Decisions the author has to make (not mine to take)

1. **Run or not.** Running three models overnight is free in money but occupies the home PC for
   most of a night and writes ~2 MB of exports to a public branch.
2. **Model set.** Keep the declared three (default), or swap `qwen2.5:32b` for a smaller dense model
   if the 4–6 h projection is unacceptable. The confirmatory family is fixed once the runs start.
3. **Manuscript destination.** (a) a supplementary table in §4 with two sentences, (b) an explicit
   "model generality" paragraph in §8.2 and §9, or (c) supplementary material only. My
   recommendation is (b): it strengthens the caution that already exists rather than adding a new
   claim.
4. **Seed arm.** Whether to invest the extra night in the seed replication, given §2.2: it cannot
   test the rule arms and cannot supply independent templates. My recommendation is to run it only
   after the model arm, and to describe it as a resampling check.

## 11. Deviations log (append only)

| When | Model / step | Planned | Actual | Reason | Effect on analysis |
|---|---|---|---|---|---|
| — | — | — | — | not yet run | — |

## 12. Options for "independent templates", with costs (decision input, not a promise)

| Option | What it produces | Cost | Risk |
|---|---|---|---|
| New template pack | 3+ paraphrases per code for ~24 codes, plus new tooth/sibling phrasings; same definitions | 1–2 days of authoring, re-validation of A2/X3 definitions, regenerated frozen artefacts, new blind sheets | Changes the benchmark, so V9 numbers cannot be reused; needs a second full evaluation |
| New seed only (this kit) | Same wording pool, new combinations | ~1 night | Weak on wording generalisation; near-zero power for the rule arms |
| Public dataset | Real claims, real text | see `V9_1_PUBLIC_DATA_CANDIDATES.md` | No free dental claim dataset with both procedure text and approve/refer labels was found |
| Expert adjudication | Human labels on a subset | assessor time, consent, IRB | Already flagged in V9.1 §9; the largest credibility gain |
