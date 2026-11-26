# Clause-conditioned review report (synthetic, 60 scenarios x 3 profiles)

T0 = facts only, T1 = facts + a clean synthetic clause excerpt, T2 = facts + a verbatim excerpt from the real 약관/상품요약서 (terms_verbatim.py). CI over scenarios. See the metric definitions in score_terms.py. Profiles come from public product summaries and are simplified (terms_profiles.py).

| model | cond | n | accuracy | on-disagree | adaptation | overpay | underpay | abstain | A / B / C |
|---|---|---|---|---|---|---|---|---|---|
| gpt-4o | T0 | 180 | 37% [29,46] | 38% [30,46] | 0% [0,0] | 44% | 13% | 4% | 33% / 47% / 32% |
| gpt-4o | T1 | 180 | 88% [83,94] | 84% [78,92] | 67% [46,87] | 5% | 6% | 0% | 100% / 85% / 80% |
| gpt-4o | T2 | 180 | 69% [62,77] | 69% [61,78] | 31% [10,50] | 21% | 8% | 0% | 68% / 68% / 72% |
| gpt-4o-mini | T0 | 540 | 33% [26,39] | 33% [25,39] | 5% [0,10] | 27% | 30% | 10% | 43% / 28% / 27% |
| gpt-4o-mini | T1 | 540 | 67% [59,75] | 66% [58,74] | 26% [8,44] | 0% | 32% | 0% | 77% / 47% / 78% |
| gpt-4o-mini | T2 | 540 | 35% [26,43] | 40% [32,47] | 3% [0,9] | 42% | 24% | 0% | 48% / 22% / 34% |
| qwen14b-16k | T0 | 180 | 7% [3,12] | 8% [3,15] | 0% [0,0] | 3% | 4% | 87% | 0% / 8% / 12% |
| qwen14b-16k | T1 | 180 | 48% [39,56] | 52% [43,62] | 17% [0,33] | 26% | 26% | 0% | 53% / 48% / 42% |
| qwen14b-16k | T2 | 180 | 33% [26,41] | 38% [32,44] | 0% [0,0] | 47% | 20% | 0% | 55% / 22% / 23% |