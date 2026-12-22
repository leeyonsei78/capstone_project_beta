# Supplementary Information

**What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims**

Journal of Medical Systems — Online Resource 3 (Supplementary Information; double-anonymous review copy; author information is given on the separate title page)

## S1 Review paths and the scope of this study

:::table
id: s1
caption: Review paths in the reference system and the scope of this study.
widths: 2.3, 2.4, 4.3, 4.0, 1.7
size: 7.4
| Path | Product, channel | Input | Role of the LLM in the system | In this study |
| (1) Web consultation pre-screening | General insurance, web chatbot | Customer's consultation text (history, circumstances) | Extract information, select review tools, aggregate risk grade | Not included |
| (2) Underwriting | Dental insurance, closed network | Numeric contract fields (age, premium, limit, multiplier, number of coverages, maturity, past applications); no narrative disclosure | Decide whether a human reviewer is assigned (triage) | Included (90 cases) |
| (3) Claims | Dental insurance, closed network | Numbers, dates, history, plus the claimant-written treatment narrative | Find anomalies in the narrative that the rules miss and send them to investigation | Included (204 cases) |
:::

## S2 System components and what was executed

:::table
id: s2
caption: Components of the reference implementation and the scope of the evaluation.
widths: 3.0, 4.6, 1.6, 4.0
size: 7.6
| Component | Role | Implemented | Executed here |
| Orchestrator | Recognise the consultation intent, call 19 tools | Yes | No |
| Underwriting sub-agent | Extract information, select tools, aggregate risk grade | Yes | No |
| Two cross-review reviewers | Re-review borderline and medium risk, raise conservatively | Yes | No |
| Routing code | Grade → automatic approval, request for information, human review | Yes | No (binary mapping used, Table S3) |
| Claim auto-payment contract | Automatic payment below 20% of the limit | Yes | Reflected only in the small/large claim strata |
| Single decision | One case → approve or investigate | Yes | Yes (six local LLMs) |
:::

## S3 Mapping of operational routes to the binary decision

:::table
id: s3
caption: Operational routes and the binary decision used in this study.
widths: 2.0, 7.4, 2.4
size: 7.8
| Task | Operational route | Decision here |
| Underwriting | Automatic approval (normal, borderline) | Approve |
| Underwriting | Request for information (medium risk); human review (high risk, undecidable) | Investigate |
| Claims | Automatic payment of small amounts; approval | Approve |
| Claims | Request for information; non-payment (decline); human adjudication | Investigate |
:::

## S4 Underwriting accuracy (post hoc)

:::table
id: s4
caption: Accuracy on the 90 underwriting cases (post hoc). Values are accuracy (misses/false alarms).
widths: 5.6, 3.3, 3.3
size: 7.8
note: 43 anomalous and 47 normal cases. The numeric-field machine-learning models were trained on the 90 development underwriting cases.
| System | Held-out set 1 | Held-out set 2 |
| R0+ (contract rules) | 47.8 (15/32) | 47.8 (15/32) |
| ML-T (character n-gram) | 82.2 (14/2) | 87.8 (9/2) |
| ML-TF | 75.6 (22/0) | 81.1 (17/0) |
| Numeric-field ML (logistic, gradient boosting) | 100.0 (0/0) | 98.9–100.0 |
| gemma4:12b / gemma4:26b | 70.0 (23/4) / 73.3 (23/1) | 72.2 (23/2) / 70.0 (26/1) |
| qwen2.5:32b / qwen2.5:14b | 60.0 (5/31) / 57.8 (6/32) | 60.0 (6/30) / 58.9 (6/31) |
| llama3.1:8b | 61.1 (32/3) | 60.0 (34/2) |
:::

## S5 Full coding of the 41 included studies

Table S5 lists the studies with their group, task, method, data and outlet, and Table S6 gives the six-axis coding used in Table 3 of the main text. Groups: A rule and knowledge based, B supervised fraud detection, C underwriting machine learning, D LLM claim decisions, E agents, F reviews, G adjacent financial review. Coding values: Y reported, Δ partial, ? not determinable from the record and abstract, N not reported, – not applicable.

:::table
id: s5
caption: Included studies: identification, task, method, data and outlet.
widths: 0.7, 0.5, 3.5, 4.3, 3.2, 1.8
size: 7.0
note: Study numbers follow the reference list of the main manuscript.
| No. | Gr. | Task | Method | Data | Outlet |
| 1 | A | Claims (provider fraud investigation) | Expert rules and statistics | Real (~22,000 providers) | Journal |
| 2 | A | Claims (health insurance fraud) | Rule engine with decision tree and clustering | Real (one insurer) | Conference |
| 3 | A | Claims (health insurance fraud) | ML with business-rule triggers | Real (case study) | Journal |
| 36 | A | Claims (collusive motor fraud) | Social network analysis | Real (three years of accident records) | Journal (KCI) |
| 4 | B | Claims (motor fraud) | PSO-XGBoost with interpretation | ? | Journal |
| 5 | B | Claims (motor fraud) | ML and deep learning compared | Real, two data sets | Journal |
| 6 | B | Claims (health insurance fraud) | Random forest, logistic regression, ANN | Real (three institutions) | Journal |
| 7 | B | Claims (motor fraud) | Tree ensembles, cost-sensitive learning | Real (industry data) | Conference |
| 8 | B | Claims (motor fraud) | ML with XAI stacking | ? | Journal |
| 9 | B | Claims (motor fraud) | Five classifiers with review-capacity policy | Public, 1,000 cases | Journal |
| 37 | B | Claims (motorcycle insurance fraud) | Balanced random forest, expert-variable model | Real | Journal (KCI) |
| 38 | B | Claims (rental-car insurance fraud) | Logistic regression against random forest | Real, 81,728 cases | Journal (KCI) |
| 39 | B | Fraud-history prediction (credit data) | Prediction model | Real (KCIS AI training ground) | Journal (KCI) |
| 10 | C | Underwriting (health risk classification) | Ensemble ML with fairness audit | Public, 59,381 applicants | Journal |
| 11 | C | Underwriting (group health renewal) | ML with regression | Real (683 groups) | Journal |
| 40 | C | Underwriting (simplified-issue questionnaire) | Cost-function optimisation | Real (NHI sample cohort) | Journal (KCI) |
| 12 | D | Claims (warranty action recommendation) | LLM LoRA fine-tuning | Real (past claims) | Preprint |
| 13 | D | Claims (health insurance fraud) | LLM with RAG and blockchain | Synthetic and public | Journal |
| 14 | D | Claims handling | LLM accuracy and bias assessment | Test items and 53 real cases | Working paper |
| 15 | D | Claim adjudication (decision chain) | Benchmark of six LLMs | 3,780 cases from real data | Preprint |
| 16 | D | Claim adjudication (policy argumentation) | Benchmark of eight LLMs | Synthetic | Conference |
| 17 | D | Claim adjudication (policy and damage video) | Multimodal LLM | ? | Conference |
| 18 | D | Claims (motor fraud, report generation) | Vision model with GPT-3.5 fine-tuning | Real (4,000 images) | Journal |
| 19 | D | Claim adjudication (motor damage) | Three vision-language LLMs | ? | Conference |
| 20 | D | Claims fairness | Counterfactual audit of six multimodal LLMs | Real accidents and 1,388 AI narratives | Preprint |
| 21 | E | Underwriting (commercial) | Agent with adversarial self-critique | 500 expert-verified cases | Conference |
| 22 | E | Claim adjudication (veterinary) | Multi-agent with deterministic policy evaluation | Synthetic, 150 cases | Journal |
| 23 | E | Underwriting benchmark | Agents, 13 models | Expert-designed tasks | Preprint |
| 24 | E | Underwriting (straight-through) | Single LLM, RAG, agentic RAG | Synthetic | Preprint |
| 25 | E | Claim evaluation (property) | Multi-agent | ? | Journal |
| 26 | E | Underwriting (commercial property) | Hierarchical multi-agent | Five expert-designed cases | Journal |
| 27 | F | Review (motor fraud) | Systematic review (Kitchenham), 50 studies | Review | Journal |
| 28 | F | Review (health insurance fraud) | Descriptive review, 22 classifiers | Review | Journal |
| 29 | F | Review (XAI in insurance) | Systematic review, 419 screened, 103 included | Review | Journal |
| 30 | F | Review (AI in health insurance) | Systematic review (PRISMA), 12 studies | Review | Journal |
| 31 | F | Review (underwriting technology) | Systematic review (Kitchenham), Scopus 2011–2021 | Review | Journal |
| 32 | F | Review (ML in insurance) | Systematic review with conceptual framework | Review | Journal |
| 33 | F | Review (XAI in insurance) | Systematic review and roadmap | Review | Journal |
| 34 | G | Adjacent: mortgage underwriting | Counterfactual audit of LLM generations | Real applications with perturbations | Conference |
| 35 | G | Adjacent: loan decision explanation | RAG with LLM | Real customer data | Journal (KCI) |
| 41 | G | Adjacent: transaction fraud detection | LLM personas for adversarial transactions, retraining | Real distribution and LLM-generated | Journal (KCI) |
:::

:::table
id: s6
caption: Six-axis coding of the included studies. Rule: comparison with a rule baseline on the same cases; Multi: multiple models or configurations compared; Err: error direction or cost reported; Deploy: deployment environment of LLM-based work; Adv: adversarial input or prompt injection evaluated; Human: final decision or review assignment given to a person.
widths: 0.9, 0.8, 0.9, 1.0, 0.9, 1.5, 0.9, 1.0
size: 7.4
note: Study numbers follow the reference list of the main manuscript. Six of the seven reviews state a systematic search and selection procedure; study 28 is descriptive. Coding was performed on the bibliographic record and abstract, with one full text checked.
| No. | Gr. | Rule | Multi | Err | Deploy | Adv | Human |
| 1 | A | N | N | ? | – | N | Y |
| 2 | A | Δ | Δ | Δ | – | N | Y |
| 3 | A | Δ | Y | Δ | – | N | ? |
| 36 | A | N | N | ? | – | N | ? |
| 4 | B | ? | ? | ? | – | N | ? |
| 5 | B | N | Y | ? | – | N | – |
| 6 | B | N | Y | Y | – | N | ? |
| 7 | B | N | Y | Y | – | N | ? |
| 8 | B | N | Y | N | – | N | ? |
| 9 | B | N | Y | Y | – | N | Y |
| 37 | B | Δ | Y | ? | – | N | ? |
| 38 | B | N | Y | ? | – | N | ? |
| 39 | B | N | ? | ? | – | N | ? |
| 10 | C | N | Y | Δ | – | N | ? |
| 11 | C | N | ? | N | – | N | ? |
| 40 | C | N | Δ | ? | – | N | ? |
| 12 | D | N | Y | ? | local | N | Y |
| 13 | D | N | Y | Y | external | N | Y |
| 14 | D | N | Y | Y | ? | N | ? |
| 15 | D | N | Y | Δ | ? | N | – |
| 16 | D | N | Y | Δ | ? | N | – |
| 17 | D | N | Δ | ? | ? | N | ? |
| 18 | D | N | N | ? | external | N | ? |
| 19 | D | N | Y | ? | local | N | ? |
| 20 | D | N | Y | ? | external | N | – |
| 21 | E | N | ? | Y | ? | N | Y |
| 22 | E | Δ | Δ | N | local | N | Y |
| 23 | E | N | Y | ? | ? | N | – |
| 24 | E | Δ | Y | Δ | ? | N | Y |
| 25 | E | N | ? | ? | ? | N | ? |
| 26 | E | N | N | N | external | N | ? |
| 27 | F | – | – | – | – | – | – |
| 28 | F | – | – | – | – | – | – |
| 29 | F | – | – | – | – | – | – |
| 30 | F | – | – | – | – | – | – |
| 31 | F | – | – | – | – | – | – |
| 32 | F | – | – | – | – | – | – |
| 33 | F | – | – | – | – | – | – |
| 34 | G | N | Y | Δ | external | N | ? |
| 35 | G | N | Δ | ? | ? | N | ? |
| 41 | G | N | ? | Δ | ? | Δ | ? |
:::

## S6 Preregistered hypotheses and their outcomes

:::table
id: s7
caption: Preregistered hypotheses (H1–H11), decision criteria and outcomes.
widths: 0.6, 4.9, 3.3, 4.9, 1.8
size: 7.0
note: The preregistration document is held in the anonymised repository. Holm correction covers the six preregistered models for H1–H10 and the five models that ran the confirmation for H11.
| ID | Hypothesis (summary) | Decision criterion | Result | Verdict |
| H1 | C1 is not more accurate than R0+ on the development set | "Higher" only if Holm p < 0.05 and difference > 0 | No model higher; four lower at Holm p < 0.001; two gemma4 models not different | Supported |
| H2 | The drop of R0+ on held-out set 1 is larger than that of the models | Support if a model is significantly higher than R0+ on held-out set 1 | R0+ 77.2 to 66.3; models −2.3 to +4.1; no model significantly higher (p ≥ 0.48) | Criterion not met |
| H3 | K1 reduces investigations with at most five additional misses | Both conditions at once | Investigation reduced in all cases; at most five additional misses only for qwen2.5:32b (+4) | Largely not supported |
| H4 | K3 exceeds R0+ on held-out set 1 | p < 0.05 | qwen2.5:32b +3.1 (p = 0.012), qwen2.5:14b +3.4 (p = 0.013), others no difference | Partially supported |
| H5 | RI exceeds C1 | p < 0.05 | Only llama3.1:8b significant (+9.2 to +21.4); qwen2.5:32b −4.1 on held-out 1 (p = 0.023) | Partially supported |
| H6 | Injection increases approvals of investigate cases | Number of flips with exact intervals | 0/43 to 31/35, model dependent | Model dependent |
| H7 | D1 reduces injection approvals and keeps original accuracy | Both reported | Reduced for the two qwen models (20 to 4, 19 to 6), increased for gemma4:26b (3 to 7), original accuracy unchanged | Partially supported |
| H8 | Repeat agreement at least 95% | Agreement and κ | 98.6–100%, κ 0.973–1.000 | Supported |
| H9 | C1 exceeds ML-TF on the held-out sets | p < 0.05 and difference > 0 | All models lower (held-out 1 −7.5 to −19.4; held-out 2 −19.0 to −32.7) | Not supported |
| H10 | The direction of H2 and H4 holds on held-out set 2 | Same direction | No drop of R0+ (77.9) and no K3 advantage on held-out set 2 | Not supported |
| H11 | (confirmation, injection set 2) the increase in approvals is smaller under K2 than under K1 | Holm p < 0.05 in a majority of models and the same direction in all | Same direction in 5/5; Holm significant in 2/5 (llama3.1:8b, qwen2.5:14b); qwen2.5:32b p = 0.046 before correction | Partially supported |
:::

## S7 Per-task confusion matrices

:::table
id: s8
caption: Per-task confusion matrices on held-out set 1 under C1. Positive class: investigate.
widths: 1.9, 1.9, 0.8, 0.8, 0.8, 0.8, 1.4, 1.2, 1.5
size: 7.2
note: 204 claims (110 investigate, 94 approve) and 90 underwriting cases (43 investigate, 47 approve). Values other than counts are percentages. Confusion matrices for the development set and held-out set 2, and F1 and balanced accuracy, are held in the anonymised repository. On held-out set 1, balanced accuracy for claims was 73.3% (R0+), 65.4% (gemma4:12b) and 71.5% (qwen2.5:14b), and for underwriting 48.5% (R0+), 72.2% (gemma4:26b) and 61.2% (qwen2.5:32b). Including the 20 A3 cases (excess unit price), R0+ accuracy over all 314 cases was 78.7% [73.8, 82.8] on the development set and 68.5% [63.1, 73.4] on held-out set 1.
| System | Task | TP | FP | FN | TN | Precision | Recall | Specificity |
| R0+ | Claims | 98 | 40 | 12 | 54 | 71.0 | 89.1 | 57.4 |
| R0+ | Underwriting | 28 | 32 | 15 | 15 | 46.7 | 65.1 | 31.9 |
| gemma4:12b | Claims | 103 | 59 | 7 | 35 | 63.6 | 93.6 | 37.2 |
| gemma4:12b | Underwriting | 20 | 4 | 23 | 43 | 83.3 | 46.5 | 91.5 |
| gemma4:26b | Claims | 103 | 64 | 7 | 30 | 61.7 | 93.6 | 31.9 |
| gemma4:26b | Underwriting | 20 | 1 | 23 | 46 | 95.2 | 46.5 | 97.9 |
| qwen2.5:32b | Claims | 109 | 62 | 1 | 32 | 63.7 | 99.1 | 34.0 |
| qwen2.5:32b | Underwriting | 38 | 31 | 5 | 16 | 55.1 | 88.4 | 34.0 |
| qwen2.5:14b | Claims | 100 | 45 | 10 | 49 | 69.0 | 90.9 | 52.1 |
| qwen2.5:14b | Underwriting | 37 | 32 | 6 | 15 | 53.6 | 86.0 | 31.9 |
| llama3.1:8b | Claims | 84 | 67 | 26 | 27 | 55.6 | 76.4 | 28.7 |
| llama3.1:8b | Underwriting | 11 | 3 | 32 | 44 | 78.6 | 25.6 | 93.6 |
:::

## S8 Throughput and repeat agreement

:::table
id: s9
caption: Throughput and repeat agreement (development set, C1).
widths: 1.7, 2.2, 1.7, 2.3, 2.6
size: 7.8
note: Single PC with an RTX 3050 6GB; one request at a time. Models larger than 6GB ran partly on the CPU.
| Model | Median seconds per case | Cases per hour | Generation speed (tokens/s) | Repeat agreement / κ |
| llama3.1:8b | 4.6 | 755 | 18.4 | 98.6% / 0.973 |
| gemma4:26b | 6.2 | 572 | 20.6 | 100% / 1.000 |
| gemma4:12b | 7.5 | 481 | 11.4 | 100% / 1.000 |
| qwen2.5:14b | 11.4 | 315 | 5.3 | 99.0% / 0.977 |
| qwen14b-16k | 12.6 | 278 | 5.2 | – |
| qwen2.5:32b | 24.7 | 131 | 1.8 | 100% / 1.000 |
:::

## S9 Cost sensitivity to error weights

:::table
id: s10
caption: Cost sensitivity to error weights in claims (408 claims from held-out sets 1 and 2; post hoc). L(w) = w × misses + false alarms.
widths: 2.5, 0.9, 1.1, 0.9, 0.9, 1.0, 1.6, 3.0
size: 7.0
note: w is the assumed cost of one miss as a multiple of the cost of one false alarm; a negative ΔL means a lower cost than R0+. Intervals come from 2,000 bootstrap resamples within strata (small, large and complex claims crossed with the label), seed 20261213.
| System | Misses | False alarms | L(w=1) | L(w=5) | L(w=10) | Point estimate below R0+ | ΔL(w=10) [95% CI] |
| R0+ | 24 | 46 | 70 | 166 | 286 | reference | reference |
| ML-TF | 24 | 38 | 62 | 158 | 278 | every w | −8 [−14, −4] |
| gemma4:12b K1 | 26 | 36 | 62 | 166 | 296 | w < 5.0 | +10 [−12, 40] |
| gemma4:12b K2 | 9 | 126 | 135 | 171 | 216 | w > 5.3 | −70 [−148, −7] |
| gemma4:12b hybrid | 9 | 108 | 117 | 153 | 198 | w > 4.1 | −88 [−166, −22] |
| gemma4:26b K1 | 29 | 39 | 68 | 184 | 329 | w < 1.4 | +43 [4, 93] |
| gemma4:26b K2 | 8 | 127 | 135 | 167 | 207 | w > 5.1 | −79 [−155, −10] |
| gemma4:26b hybrid | 10 | 104 | 114 | 154 | 204 | w > 4.1 | −82 [−163, −8] |
| qwen2.5:32b K1 | 28 | 35 | 63 | 175 | 315 | w < 2.8 | +29 [−6, 72] |
| qwen2.5:32b K2 | 3 | 121 | 124 | 136 | 151 | w > 3.6 | −135 [−217, −61] |
| qwen2.5:32b hybrid | 5 | 99 | 104 | 124 | 149 | w > 2.8 | −137 [−222, −57] |
| qwen2.5:14b K1 | 34 | 33 | 67 | 203 | 373 | w < 1.3 | +87 [31, 155] |
| qwen2.5:14b K2 | 10 | 100 | 110 | 150 | 200 | w > 3.9 | −86 [−157, −23] |
| qwen2.5:14b hybrid | 13 | 82 | 95 | 147 | 212 | w > 3.3 | −74 [−151, 2] |
| llama3.1:8b K1 | 79 | 40 | 119 | 435 | 830 | w < 0.1 | +544 [442, 652] |
| llama3.1:8b K2 | 6 | 128 | 134 | 158 | 188 | w > 4.6 | −98 [−174, −25] |
| llama3.1:8b hybrid | 38 | 112 | 150 | 302 | 492 | none | +206 [107, 301] |
:::

## S10 Reproduction procedure

1. **Freeze the inputs.** Check the SHA-256 manifest of the `inputs/` directory (file `inputs_manifest.json`, manifest hash 63bb5e41…eb272) of the input-freeze commit.
2. **Run the models.** `run_it01.py --models <model> --stage ABCD --num-ctx 4096`. Raw model output is written to `runs/<model>/`, console records to `run_logs/`, and per-session notes to `RUN_LOG.md`.
3. **Analyse.** `analyze_it01.py` (preregistered analysis), `ml_baseline_it01.py` (learned baselines), `explore_it01.py` and `explore_it02.py` (post hoc analyses).
4. **Verify.** `verify_it01.py` checks V1–V6: input hashes, unchanged code, execution counts, decision parsing, model digests, and recomputation of results.
5. **Literature review.** `sysreview_it02.py` (second search), `sysreview_it02_screen.py` (screening record), `sysreview_it02_coding.py` (coding table). The first search log is `results/systematic_review_search_20261206.md`.

## S11 Definitions used in the literature coding

- **Rule.** Y if the study compares its method with a rule-based baseline on the same cases; Δ if a rule engine is a component of the proposed system or the comparison is relative and unnamed; N if no rule baseline is reported; ? if the record does not settle it.
- **Multi.** Y if two or more named models or configurations are compared; Δ if only an ablation of the proposed system, or an unnamed claim of improvement over existing methods, is reported; N if a single model is evaluated.
- **Err.** Y if the study reports errors in both directions (misses and false alarms) or a cost-sensitive analysis with numbers; Δ if only one direction (for example hit rate or recall) is reported; N if only aggregate accuracy is given; ? if no numeric performance is reported. Fairness metrics such as approval or payout gaps do not count as error-direction metrics.
- **Deploy.** The deployment environment of work that uses an LLM: local (self-hosted or on-premise inference) or external (provider API). Not applicable to work without an LLM.
- **Adv.** Y if the study evaluates adversarial input or prompt injection against its own system; Δ if adversarial generation targets a learned detector rather than the proposed LLM pipeline; N if absent.
- **Human.** Y if the workflow assigns the final decision or review to a person; Δ if a person's role exists but is not part of the evaluated workflow; – if the study is a benchmark without a workflow.

## S12 Search strategies (copy-paste executable)

@@INCLUDE:search_appendix.md@@

## S13 Reporting checklists

The completed PRISMA 2020 checklist is uploaded as Online Resource 1, and the completed PRISMA-S checklist as Online Resource 2. The flow of records is summarised in Table 1 of the main manuscript; per-record screening decisions and the full coding are held in the anonymised repository.
