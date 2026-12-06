# Agent vs rule-based baseline — paired analysis on the same cases

Generated 2026-12-06. No new model calls: cases are regenerated from seed 20261115 (reproduces gpt-5.5 227/314 = 72.3%), rule decisions are recomputed from `rules_baseline.py` detectors, agent decisions are the committed blind labels.


## A. All 314 cases (rules executed uniformly: R1–R4 on claims incl. complex, tier-1 on applications) (n=314)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 314 | 64.3% | 59.5% | 70.2% | 70 | 42 |
| gpt-5.5 (blind) | 314 | 72.3% | 90.2% | 50.4% | 17 | 70 |
| Qwen-14B | 314 | 53.8% | 42.8% | 67.4% | 99 | 46 |
| DeepSeek-R1 | 314 | 55.7% | 74.0% | 33.3% | 45 | 94 |

## B. The 240 cases of the published rule baseline (basic claims 150 + applications 90) (n=240)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 240 | 70.8% | 71.0% | 70.6% | 38 | 32 |
| gpt-5.5 (blind) | 240 | 71.2% | 87.0% | 52.3% | 17 | 52 |
| Qwen-14B | 240 | 54.6% | 43.5% | 67.9% | 74 | 35 |
| DeepSeek-R1 | 240 | 55.0% | 66.4% | 41.3% | 44 | 64 |

## B1. Basic claims (small + large) (n=150)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 150 | 84.7% | 73.9% | 100.0% | 23 | 0 |
| gpt-5.5 (blind) | 150 | 74.0% | 92.0% | 48.4% | 7 | 32 |
| Qwen-14B | 150 | 52.0% | 37.5% | 72.6% | 55 | 17 |
| DeepSeek-R1 | 150 | 52.7% | 65.9% | 33.9% | 30 | 41 |

## B2. Applications (n=90)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 90 | 47.8% | 65.1% | 31.9% | 15 | 32 |
| gpt-5.5 (blind) | 90 | 66.7% | 76.7% | 57.4% | 10 | 20 |
| Qwen-14B | 90 | 58.9% | 55.8% | 61.7% | 19 | 18 |
| DeepSeek-R1 | 90 | 58.9% | 67.4% | 51.1% | 14 | 23 |

## B3. Complex claims (rules executed, tooth-blind) (n=74)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 74 | 43.2% | 23.8% | 68.8% | 32 | 10 |
| gpt-5.5 (blind) | 74 | 75.7% | 100.0% | 43.8% | 0 | 18 |
| Qwen-14B | 74 | 51.4% | 40.5% | 65.6% | 25 | 11 |
| DeepSeek-R1 | 74 | 58.1% | 97.6% | 6.2% | 1 | 30 |

## C. All 314 cases excluding the 20 amount-excess (A3) cases — the paper's 294-case denominator (n=294)

| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |
|---|---:|---:|---:|---:|---:|---:|
| Rule baseline (R1–R4 / tier-1) | 294 | 61.9% | 54.2% | 70.2% | 70 | 42 |
| gpt-5.5 (blind) | 294 | 72.4% | 92.8% | 50.4% | 11 | 70 |
| Qwen-14B | 294 | 54.4% | 42.5% | 67.4% | 88 | 46 |
| DeepSeek-R1 | 294 | 53.7% | 72.5% | 33.3% | 42 | 94 |

## Recall by anomaly type: rule vs gpt-5.5 (basic claims 150 + applications 90)

| type | n | rule recall | gpt-5.5 recall |
|---|---:|---:|---:|
| A1 (recall) | 20 | 100.0% | 100.0% |
| A2 (recall) | 23 | 0.0% | 95.7% |
| A3 (recall) | 20 | 100.0% | 70.0% |
| A4 (recall) | 6 | 100.0% | 100.0% |
| A5 (recall) | 19 | 100.0% | 100.0% |
| U1 (recall) | 11 | 54.5% | 100.0% |
| U2 (recall) | 15 | 66.7% | 66.7% |
| U3 (recall) | 6 | 100.0% | 100.0% |
| U4 (recall) | 11 | 54.5% | 54.5% |
| clean (false-alarm rate) | 109 | 29.4% | 47.7% |

## Complex claims (n=74): design strata vs gpt-5.5

`rule_detectable` is a design classification stored on each complex case (none / tooth_rule / text_only), not an executed detector; the four executed detectors are tooth-blind and are reported in the last column.

| design stratum | n | gpt-5.5 recall | rule (R1–R4, tooth-blind) flags |
|---|---:|---:|---:|
| X1 (tooth_rule) | 10 | 100.0% | 100.0% |
| X2a (tooth_rule) | 10 | 100.0% | 0.0% |
| X2b (tooth_rule) | 10 | 100.0% | 0.0% |
| X3 (text_only) | 12 | 100.0% | 0.0% |
| none (none) | 32 | 56.2% | 31.2% |

## Paired test: rule vs gpt-5.5 (McNemar, all 314 cases)

- rule correct & agent wrong: 49
- agent correct & rule wrong: 74
- discordant pairs: 123; exact binomial two-sided p = 0.03005

## Cost model: L = w x leak + over-investigation (314 cases)

Assumption, not a result: one over-investigation costs 1; one leak costs w, the insurer's ratio of wrongful-payment loss to review cost.

| w | rule | gpt-5.5 | lower-cost arm |
|---:|---:|---:|---|
| 1 | 112 | 87 | gpt-5.5 |
| 2 | 182 | 104 | gpt-5.5 |
| 4 | 322 | 138 | gpt-5.5 |
| 10 | 742 | 240 | gpt-5.5 |
| 50 | 3542 | 920 | gpt-5.5 |
