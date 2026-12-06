# Agent versus rules: primary A3-excluded analysis

- frozen cases: 314
- primary scope: 294 (A3 amount-adequacy cases excluded)
- model calls: none; saved outputs only

| decision maker | accuracy | recall | specificity | leak | over-investigate |
|---|---:|---:|---:|---:|---:|
| rules | 61.9% (182/294) | 54.2% | 70.2% | 70 | 42 |
| gpt-5.5 | 72.4% (213/294) | 92.8% | 50.4% | 11 | 70 |
| Qwen-14B | 54.4% (160/294) | 42.5% | 67.4% | 88 | 46 |
| DeepSeek-R1 | 53.7% (158/294) | 72.5% | 33.3% | 42 | 94 |

## Paired McNemar test

- rules correct / gpt-5.5 wrong: 43
- rules wrong / gpt-5.5 correct: 74
- exact two-sided p: 0.005319

## Interpretation

The primary comparison is rule baseline versus the saved blind gpt-5.5 decision layer. It is not an end-to-end evaluation of the orchestrator, underwriting sub-agent, or cross-review loop.
