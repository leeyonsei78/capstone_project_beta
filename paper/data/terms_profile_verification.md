# Profile A/B verification against 약관 원문 (full terms, not just 상품요약서) — 2026-11-15

Checked `paper/eval/review/terms_profiles.py` PROFILES["A"] and ["B"] against the actual 약관 (full
terms) text extracted in `paper/data/terms_txt/2026-11-15/` (Profile C was already verified in an
earlier session per CLAUDE.md). Citations are `file:line` into those extracted `.txt` files.

## Profile B (Lina Non-life type) — CONFIRMED, no change needed

Source used: `손해보험/라이나손해보험/상품요약서_(무)든든한 치아안심보험2607_260803.txt` (상품요약서,
no 약관 PDF was obtainable for this insurer — see `terms_clause_matrix.md`). Every parameter in the
code matches this document directly, with the count-cap mechanism stated explicitly (earlier notes
assumed this needed the full 약관 to confirm; the 요약서 text actually states it outright):

| Parameter | Code (`PROFILES["B"]`) | Document |
|---|---|---|
| Waiting, crown | 90 days | "계약일부터 그 날을 포함하여 90일이 지난날의 다음날" (line 50) |
| Waiting, implant/bridge | 180 days | "임플란트...고정성가공의치(브릿지) 치료의 경우, 계약일부터 그날을 포함하여 180일이 지난날" (line 46) |
| Reduction, crown | 270d window, 50% | "계약일부터 그 날을 포함하여 270일간 질병으로 인한 보험사고가 발생하면 50% 감액 지급" (line 67-70) |
| Reduction, implant/bridge | 730d window, 50%, same for both | "가입 2년 미만에 질병으로 인한 보험사고가 발생하면 50% 감액 지급합니다" (line 59-64) — no separate bridge clause, both covered by the same sentence |
| Cap, implant & bridge | 3/yr until day 730, then unlimited | "임플란트...고정성가공의치(브릿지): 영구치발거 1개당 (계약일부터 2년미만 연간 3개한도, 2년이후 개수제한 없음), 보험가입금액의 100%" (lines 254-259, product `든든한 치아안심보험2607`) — implant and bridge share the identical line, both paying 100% |

No discrepancy found. The `terms_clause_matrix.md` note "after 2 yrs: see 약관" (implying this was
unconfirmed) can be updated — this product's 요약서 states the unlimited-after-2-years rule directly.

## Profile A (Samsung Fire / DB / KB / Hanwha family) — crown & implant confirmed; **bridge does NOT match 3 of its 4 cited insurers**

Sources: full 약관 text for `삼성화재/덴탈파트너_2601.11`, `DB손해보험/참좋은치아사랑보험2607`,
`KB손해보험/KB_The건강한치아보험_2607`, `한화손해보험/하얀미소플러스치아보험II_2604`.

**Crown** (all four): 90-day waiting, 365-day (1yr) reduction window at 50%→100%, confirmed in DB
(lines 2022, 2170-2191, "연간 3개한도" — a 3/yr cap the code does not model, see note below) — matches
`PROFILES["A"]`.

**Implant**: 90-day waiting (disease), 730-day (2yr) reduction at 50%→100%, no count cap, confirmed in
all four:
- DB: lines 1973-1977, 1998-1999 ("영구치보철치료비" rider, "한도없음")
- KB: lines 3160, 3969 ("한도없음")
- Samsung Fire 덴탈파트너: lines 3693-3694, 3712 (50% / 100% / 100%[accident])
- Hanwha 하얀미소플러스치아보험Ⅱ: lines 3617-3644 ("한도없음", 0%/50%/100% by elapsed days)

Matches `PROFILES["A"]` (`reduction["implant"]=(730,.5)`, no cap).

**Bridge — code treats it identically to implant (`reduction["bridge"]=(730,.5)`, no cap, reaches
100% / "지급" after 2 years or on accident). Three of the four cited insurers do NOT do this**:

| Insurer | Bridge reduction (disease <2yr / ≥2yr) | Bridge on accident | Citation |
|---|---|---|---|
| Samsung Fire (덴탈파트너) | 25% / 50% | **50%** (never 100%) | lines 3685-3717 |
| DB손해보험 | 25% / 50% | — (not separately shown, same column structure as Samsung Fire) | lines 1969-2007 |
| KB손해보험 | 25% / 50% | — | lines 298-307, 3143 |
| Hanwha (하얀미소플러스치아보험Ⅱ) | 50% / **100%** (same schedule as implant) | 100% (exempt like implant) | lines 3617-3663 |

Only Hanwha's bridge clause actually matches the code. Samsung Fire, DB, and KB structurally cap
bridge payout at 50% of the rider's 보험가입금액, with a 25% sub-tier in the first two years — not a
temporary "reduction" off a 100% ceiling like implant, but a permanently lower ceiling for bridges in
that rider. Samsung Fire's table additionally shows bridge paying only 50% even when the cause is
accident (implant/denture are accident-exempt and reach 100%), which `decide()` does not model for
any coverage (the code's accident exemption is uniform across crown/implant/bridge).

**Effect on the generated cases**: in `cases/cases_terms.json`, 13 of the 24 bridge-coverage scenarios
(≈22% of all 60 Profile-A scenarios) have `expected_ratio=1.0`
("지급", full payment) specifically because of this bridge/implant equivalence — i.e. for a Samsung
Fire, DB, or KB bridge claim, the real answer in most of those 13 cases would be "감액지급" (50%), not
"지급". (TS-003, 004, 007, 008, 013, 024, 025, 029, 031, 033, 035, 045, 058 — profile A.) This does
not affect Profile B or C (their bridge rules were not changed to match implant in this way).

**Not yet in the generated cases but also wrong under the real terms**: `PROFILES["A"].cap` has no
"crown" key, i.e. the rule engine never caps crown count — confirmed (`decide()` only checks `cap_for`
`if prosthetic`). The real terms (DB: "연간 3개한도" at line 2170-2191, and the product name itself,
"...(크라운 연간3개한)(갱신형)...") do cap crown at 3/year. This happens to be harmless for the current
dataset because `gen_terms_cases.py` only ever sets `count_this_year > 0` for implant/bridge (line 54,
inside `if cov in TP.PROSTHETIC`) — crown always has `count_this_year=0`, so no generated scenario
would trigger the missing cap. Still a real simplification worth noting in the paper's limitations.

## Resolution (2026-11-15): fixed, option 2

Fixed the rule engine rather than just documenting the gap, since the clause now encodes a genuine
real-world nuance (bridge payout is structurally capped below implant's at 3 of the 4 cited insurers)
that makes the T0→T1 "did the model actually read the clause" comparison more meaningful, not less —
a model that pattern-matches "prosthetic = 50%→100%" from general insurance knowledge will now get
bridge-under-ceiling cases wrong in T0 and has to pick up the ceiling specifically from the T1 clause
text to get them right.

- `terms_profiles.py`: added a `ceiling` field to `Profile` (coverage → max ratio ever payable, default
  1.0); Profile A now has `reduction["bridge"]=(730,.25)` and `ceiling={"bridge":.5}` (Samsung
  Fire/DB/KB majority — 25% <2yr, 50% ≥2yr, 50% even on accident, never 100%). `decide()` clamps the
  computed ratio to the ceiling (reason code stays "reduced"). `DECISION_OF_RATIO` gained a `0.25 →
  "감액지급"` entry (the model is only ever asked for the 지급/감액지급/부지급/근거부족 category, never
  the exact percentage, so 25% and 50% are indistinguishable at the label level — see
  `run_terms.py`'s `SYSTEM` prompt). `render_clause()` now describes bridge separately from implant
  for any profile with `ceiling["bridge"] < 1.0`.
- **Found and fixed a second, related bug while adding this**: `gen_terms_cases.py`'s
  `profiles_disagree` flag was computed by comparing raw ratios across profiles, not decision labels.
  With the new 0.25 ratio this would have flagged scenarios as "disagreeing" when every profile's
  *label* (지급/감액지급/부지급) was actually identical — not a real test of clause-reading, and
  exactly backward from what the 60%-disagree / 40%-agree dataset construction is for. Caught by
  `test_shape_and_pairing` failing after the ceiling change; fixed to compare
  `TP.DECISION_OF_RATIO[ratio]` (the label) instead of the ratio itself.
- `test_terms.py`: added `test_profile_A_bridge_ceiling` (waiting still applies first; 25% in-window;
  50% ceiling after the window; 50% ceiling on accident too; implant unaffected) and
  `test_bridge_ceiling_in_clause`. All 14 tests pass.
- `cases/cases_terms.json` regenerated (same seed 20261117, 60 scenarios × 3 profiles = 180 cases).
  New distribution: 부지급 82 / 감액지급 56 / 지급 42; by profile A: 14/29/17, B: 26/13/21, C: 42/14/4.
- Old results (gpt-4o, gpt-4o-mini, the partial qwen run on the old case set) archived to
  `paper/eval/review/results/_archive_v1_bridge-not-capped/` rather than deleted, since they are a
  real artifact of a real (now-fixed) ground-truth bug — worth keeping in case the paper wants to
  mention this as a methodology note (LLM-adjacent ground-truth construction needs the same kind of
  verification/testing as the LLM outputs it measures).
- Re-running gpt-4o (1 rep), gpt-4o-mini (3 reps), and qwen14b-16k (1 rep, local Ollama) on the new
  case set now (2026-11-15 evening).

## Added while re-running: condition T2 (verbatim excerpts) — a striking finding

While waiting for the re-run, implemented the T2 condition the design doc flagged as the natural next
step (`paper/design/review_experiment_design.md` 5.9): instead of T1's clean synthetic clause
(`terms_profiles.render_clause`), T2 gives the model a verbatim excerpt copied from the actual source
약관/상품요약서 (`terms_verbatim.py`), reflowed into natural reading order from the 2-column PDF
extraction but with every number and phrase quoted unedited. Same facts, same information content as
T1, different *presentation*.

Report with all three models (gpt-4o 1 rep, gpt-4o-mini 3 reps, qwen14b-16k = Qwen2.5-14B Q4 via local
Ollama, 1 rep; 2026-11-16):

| model | cond | n | accuracy | adaptation | overpay | underpay |
|---|---|---|---|---|---|---|
| gpt-4o | T0 | 180 | 37% | 0% | 44% | 13% |
| gpt-4o | T1 | 180 | **88%** | 67% | 5% | 6% |
| gpt-4o | T2 | 180 | **69%** | 31% | 21% | 8% |
| gpt-4o-mini | T0 | 540 | 33% | 5% | 27% | 30% |
| gpt-4o-mini | T1 | 540 | **67%** | 26% | 0% | 32% |
| gpt-4o-mini | T2 | 540 | **35%** | 3% | 42% | 24% |
| qwen14b-16k | T0 | 180 | 7% | 0% | 3% | 4% (87% abstain) |
| qwen14b-16k | T1 | 180 | **48%** | 17% | 26% | 26% |
| qwen14b-16k | T2 | 180 | **33%** | 0% | 47% | 20% |

All three models drop (qwen: 48%→33%, −15pp; adaptation 17%→0%; overpay 26%→47%). Note qwen's T0 is
mostly abstention (87%), so its T0 accuracy is not comparable to the GPT models'; its T2 (33%) is well above
its T0 only because it stops abstaining. Qwen is a single rep with wide CIs (T1 [39,56], T2 [26,41]).
The first two models drop sharply from T1 to T2 despite identical facts and identical underlying information:
gpt-4o loses 19 points (88%→69%), and gpt-4o-mini loses 32 points (67%→35%) — landing back at its T0
(no-clause) baseline of 33%, i.e. **gpt-4o-mini gets essentially zero benefit from being shown the real
clause text**, while the same facts paired with a clean paraphrase of the same clause lift it 34 points.
Overpay (paying more than the terms allow) rises sharply under T2 for both models, consistent with a
model picking up a salient "100%" figure from a real table without correctly tracking which row/column
condition it is attached to.

This is a stronger, more general contribution than the T0→T1 result alone: it is not "LLMs benefit from
seeing the clause" (expected) but "how much an LLM benefits from seeing the clause depends heavily on
the clause's surface form, and smaller models are far more sensitive to this than larger ones." Also
worth noting against the design doc's pre-registered H11 ("the small-vs-large gap is smaller than in
T0"): the gap WIDENS from T0 (37-33=4pp) to T1 (88-67=21pp) — the opposite of H11 — before widening
further at T2 (69-35=34pp). Report this as a result against the hypothesis, not a confirmation of it.

Also added as part of this: `gen_terms_cases.py`'s disagreement flag was fixed in the same session to
compare decision *labels* rather than raw ratios (see above) — a second bug the ceiling fix surfaced,
caught by the existing test suite rather than found by inspection.
