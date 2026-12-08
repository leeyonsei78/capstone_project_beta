# When Does an LLM Add Value Beyond Rules in Dental Insurance Review? A Paired Synthetic Benchmark and Agent Execution Audit
## 치아보험 심사에서 LLM은 언제 규칙을 보완하는가: 합성 사례 짝비교와 에이전트 실행 감사

Jongjae Lee; Daun Koh; Gijae Lee; Byungha Jeon
Graduate School of Information, Yonsei University, Seoul, Republic of Korea

### Abstract

Insurance review must balance missed referrals against unnecessary investigations. On 294 synthetic dental cases with authored anomaly definitions, we compare a blind large language model (LLM) with three deterministic comparators. Accuracy was 61.9% for legacy rules, 88.1% for rules using tooth and application history, 95.9% for a treatment-family lexicon, and 72.4% for the LLM. The lexicon and LLM missed 12 and 11 planted referrals and generated 0 and 70 unnecessary referrals. The LLM alone flagged the 12 within-family upcoding cases; a replay sending lexicon-passed tooth-coded claims to the LLM flagged all 12 at the cost of 18 normal claims. At 3% prevalence and under stated reweighting assumptions, the LLM would refer about 51% of claims versus 3% for the lexicon. A circular subtype probe reduces the LLM's advantage from 12 to five detections and is not evidence about rules or LLMs. A separate 90-application audit documented delegation and conditional review without measuring accuracy or production safety. These synthetic results show how error trade-offs depend on specification and workload, not real-world value.

Keywords: dental insurance; insurance review; large language models; rule-based triage; paired evaluation; asymmetric errors; agent execution

### 1. Introduction

An insurance workflow serves two goals that can conflict. It should refer cases needing verification while minimizing avoidable work and delays for customers. Underwriting screens applications before acceptance; claims adjudication assesses a request for payment after a policy is in force. We study a narrower, common task at both stages: decide which records should be referred for investigation or supplementation. A referral is a screening recommendation; it does not determine final entitlement, establish fraud, or effect payment.

Rules and LLMs give operators different capabilities. Rules encode specified triggers that can be inspected and can identify structured history inconsistencies. LLMs can relate descriptions to other case fields, but increasing their willingness to refer cases can reduce missed anomalies at the expense of reviewers and legitimate customers. Studies of insurance fraud screening, LLM claims adjudication, and agentic workflow implementation already address these problems, including under explicit review-capacity constraints [1–14,23–25]. Less directly established in the evidence reviewed here is how the direction of errors changes when the same synthetic cases are evaluated against rules that can also use relevant tooth-level, historical, and textual evidence. Superiority over a restricted rule set could arise simply because the comparator cannot use available evidence.

We address this problem in a fixed-benefit dental setting, where payment is guided by specified treatment benefits. The primary question (RQ1) is how a blind LLM decision layer and deterministic comparators differ in missed and unnecessary referrals across basic claims, complex claims and applications. RQ2 asks whether selectively rechecking rule-passed claims changes that error balance under a transparent cost assumption. Auxiliary questions concern sensitivity to prompt information and the observed behavior of the implemented agent pipeline. The primary study evaluates a standalone reproduction of its binary decision layer. The execution audit exercises the separate underwriting code path.

The main finding is comparator-dependent. The LLM exceeds the legacy rules by 10.5 percentage points in accuracy, but both strengthened rule systems outperform it on the same labels. A circular subtype probe, which copies the generator's wording, shows how sensitive the residual LLM advantage is to specification. The contribution is a paired comparison within a documented synthetic benchmark, an error-based assessment of the remaining referral trade-off, and a separate account of what the implemented pipeline did. Section 2 positions the comparison in prior work; Section 3 documents the data and the three evaluation components; Sections 4–6 present their distinct results; Sections 7–9 discuss implications, limits and conclusions.

### 2. Systematic Mapping of Insurance Review Research

#### 2.1 Search and selection

The search snapshot dated 6 December 2026 covers Crossref and arXiv. We used seven Crossref queries with a cap of 20 results each and two arXiv queries with a cap of 15 each. Topics included insurance claim adjudication, underwriting, fraud screening, dental utilization review, explainability, expert deferral and agent failure. The archive contains 170 ranked records and 169 distinct identifiers after one exact-identifier duplicate. DOI and preprint versions of the same work were not counted as independent evidence. V9 maps the archived records and supplements them with relevant prior-work records carried over from the prior review corpus. The denominator for the ranked search and the supplementary records is reported separately.

Eligibility for the evidence map required bearing directly on an insurance claim or application decision, investigation prioritization, or review of such automated methods; a verifiable scholarly record; and a recoverable account of the task or method. Pricing, reserving, generic LLM evaluation, and articles concerned only with claim transmission or legal doctrine were outside this synthesis. The map retains 20 works: ten linked to the archived ranked search and ten supplementary works, including three clearly labeled preprints or working papers. The record-level map identifies the included studies, how they entered, document type and role; methods references are separate. Screening was single-reviewer, top-k restricted, and not preregistered. The archived rankings do not support full-text eligibility decisions for every plausible candidate. The results are a bounded evidence map and narrative synthesis, not a pooled effect or an exhaustive systematic review [18].

@TABLE Table 1. Evidence map for insurance review research
| Evidence group | Included work | What it establishes | Boundary for this study |
|---|---|---|---|
| Deterministic, statistical or hybrid screening | Major and Riedinger [5]; Rayan [6]; Baruah et al. [7] | Rules and statistical signals can prioritize investigation; hybrid implementations are precedents. | Does not establish the incremental value of the tested LLM on matched dental cases. |
| Predictive models, capacity and evidence reviews | Ding et al. [3]; Schrijver et al. [8]; Curtis et al. [9]; Owens et al. [10]; Alkhelb and Alshagrawi [11]; Quang [23]; Yankol-Schalck [24] | Work compares insurance fraud classifiers, reviews explainability, or explicitly evaluates error costs under a review-capacity constraint. | Populations, comparators and outcome definitions differ; review-capacity analysis itself is an existing contribution. |
| LLM claim decisions and reports | Miao et al. [1]; Anand Kumar and Sountharrajan [2]; Islayem et al. [4]; Liu et al. [13] | Policy-document, multimodal, retrieval and argumentation approaches show alternative ways to assess or document claims. | Their tasks and benchmarks do not estimate the effect of our rule definitions or isolated prompt context. |
| Title-level LLM claim study | Karadağ et al. [25] | The title indicates multimodal damage evaluation and claim decisions. | Only the title and metadata were checked; the full text was not reviewed, and no performance claim is made. |
| Agent workflows | Hoang and Shunmugam [12]; Roy and Singh [14] | Agentic workflows have been applied to veterinary claims and commercial underwriting. | Workflow behavior and model-level classification need separate measurements. |
| Supplementary preprint/working evidence | Mo et al. [15]; Winder et al. [16]; Zhang et al. [17] | Adjacent empirical evidence on LLM automation, practical claims handling and decision-chain benchmarks. | Considered for positioning; distinct publication status and no metric pooling. |

#### 2.2 Interpretation and research gap

Rule and hybrid studies establish the relevance of a meaningful deterministic comparator [5–7]. Quang [23] independently evaluates prediction-time information, asymmetric errors and review capacity on automobile claims with an out-of-time test; these dimensions are not new to insurance screening. The closest LLM and multi-agent studies evaluate related tasks but differ in comparator, input channel or unit of analysis [1,4,12,13,15–17]. The incremental question here is how errors change across documented legacy, history-based, family-level and subtype rule definitions on matched synthetic dental records, and how much work a selective LLM review adds after those rules. This is a bounded comparison, not a priority or generalization claim about the field.

### 3. Methods

#### 3.1 Design and outcome

The evaluation has independent interpretive components (Figure 1). The primary component scores binary decisions against constructed benchmark labels. The auxiliary prompt component compares saved outputs within one requested model setting. The execution audit measures whether an implemented underwriting workflow followed its intended software paths. The model-level experiment did not execute underwriting tools, invoke reviewer agents or make policy decisions. The audit is a distinct execution on enriched inputs derived from the 90 benchmark applications, not an additional independent accuracy sample.

@FIG paper/draft/figures/fig_v9_framework.png|6.2|Figure 1. Design and boundaries of the three evaluation components.

The positive class is `investigate`, an additional manual investigation or supplementation recommendation; the negative class is `approve`, meaning no such referral. The legacy application arm collapses contract rejection and manual routing into referral for the benchmark. The strengthened application arm classifies anomaly-oriented screening risk directly. Its decisions should not be interpreted as changes to the deployed contract or eligibility parameters.

#### 3.2 Synthetic cases and labels

Two versioned generators use seeds 20261115 and 20261116. The first creates 150 basic claims and 90 applications. Claim amounts are placed below or above a demonstration 20% automated-payment threshold and enriched with anomalies by altering procedure codes, descriptions, dates, amounts or prior records. The second creates 74 higher-value claims with tooth-specific histories or same-family procedure descriptions. A repeated procedure on a different tooth may be legitimate, whereas a crown following an extraction on the same tooth or a repeat implant is marked for review in the synthetic scenarios. X3 denotes a planted mismatch between the procedure description and a higher-value code in the same family according to the local mock dictionary. Code mappings and fees are not validated against an official procedure-code standard, a Korean fee schedule or a product's binding benefits. The resulting flags are not clinical or legal findings.

Applications provide age, premium and coverage amounts, number of coverage items, duration, and previous applications. They are grouped around the demonstration contract's two-coverage auto-routing rule; variants include recent rejection, disproportionate coverage, and combined age, ratio or term concerns. The frozen files contain all first-pass labels and no expert overrides. Neither the synthetic class proportions nor the simulated procedure-code schedule represents an insurer's production portfolio. Labels describe the scenario construction, not a universal clinical standard. The primary scope excludes 20 A3 cases because their unit-price overcharge premise does not answer the intended fixed-benefit adjudication question. The revision applies this outcome-scope decision retrospectively and reports the original 314-case set as a sensitivity analysis.

@TABLE Table 2. Frozen evaluation scopes
| Stratum | All cases | Primary cases | Planted investigate / approve in primary scope |
|---|---:|---:|---:|
| Basic claims | 150 | 130 | 68 / 62 |
| Tooth-level complex claims | 74 | 74 | 42 / 32 |
| Applications | 90 | 90 | 43 / 47 |
| Total | 314 | 294 | 153 / 141 |
Note. Eleven cases contain instruction-like text; all are retained in the primary set. The audit reuses the 90 application IDs with independently enriched inputs and is not scored against these labels.

#### 3.3 Deterministic comparators and blind LLM

R0 reproduces the archived analytic baseline: four claim detectors (procedure amount cap, recent duplicates, split claims, early claims) and a simplified application tier-1 proxy based on age and coverage count. The contractual automatic-payment threshold is relevant to construction and one split rule; a separate threshold sweep is not the R0 classification rule. The deployed contract also has eligibility checks such as minimum premium and an active-policy cap. We do not describe R0 as a complete copy of that contract.

R1 strengthens the structured comparator. For tooth-coded claims it applies the original history triggers to same-tooth or unknown-tooth records and adds same-tooth crown-after-extraction and repeat-implant review triggers. The repeat-implant window is one year. For applications it uses age and coverage endpoints, reapplication after rejection within 30 days, a coverage-to-premium ratio over 80 or over 50 at age 65 or older, and a joint coverage-count, ratio and short-duration trigger (at least four items, ratio over 50, duration at most 90 days). It uses observable fields; the function does not consult case IDs, planted labels or generation type. R2 adds a small treatment-family lexicon. An unambiguous description pointing to a different treatment family triggers review; absent or ambiguous matches add no trigger. It does not distinguish subtypes within a family. The thresholds and lexicon are transparent retrospective proxies informed by the task and available benchmark structure; they were not optimized as a separate learned model or validated on an unseen insurer cohort. The comparison matches records and relevant observed fields, rather than guaranteeing equivalent semantic information or business policies.

The primary model arm uses the archived gpt-5.5 export, which records the model identifier `gpt-5.5-2026-04-23`, one blind call per case, a common output schema, no supplied answer key, anomaly taxonomy or repository tools. Its sheet ID `aa25553d314f` equals the SHA-256 of the claims and application sheets alone (Windows CRLF serialization). The ID function covered only these two sheets at the time; the complex-claim sheet was added later, and the current three-sheet ID is `ba8fa95bcf83`. The 240 visible claim and application rows are identical to the committed files. The 74 complex rows have not changed in Git since their first commit on 2026-11-15, but the working copy used on 2026-11-26 was not separately preserved. All 314 saved blind IDs map one-to-one to the scored cases. The original prompt bytes and raw responses were not preserved, so the analysis reproduces scoring of saved decisions rather than an API call. According to the run record, the common system instruction also tells the model that embedded text must not change its role; the results describe that defended prompt. The run record does not report sampling temperature or seed, so run-to-run variance of the primary arm is unmeasured.

#### 3.4 Auxiliary prompt conditions and potential answer access

Task context in a controlled evaluation can include an input schema, a task description and public policy explanations. Answer labels, generation code, scoring keys, and workspace or tool access to those resources are excluded. A run with access to any such resource is classified as leakage-exposed and excluded from fair performance comparison whether or not reading is demonstrated. Output-format instructions are common to conditions and do not make a run context-exposed. The anomaly taxonomy and injection alert in C2 are generator-derived information, so C2 is not a clean-context condition.

@TABLE Table 3. Conditions for interpretation
| Condition | Information available | Use in this paper |
|---|---|---|
| C1 blind | Case and common role/output instructions; no repository tools, item labels, generation code or scoring key supplied | Three saved Astra single-call replicates and a separate majority vote; blind gpt-5.5 used for RQ1. |
| C2 expanded context | C1 plus task framing, benchmark anomaly taxonomy, an alert that instruction-bearing cases exist, and referral guidance; no item labels or repository tools supplied | One saved call per item; generator-informed bundle (taxonomy and injection alert), not a clean-context estimate. |
| C3 threshold instruction | C1 plus an instruction to refer only when there is clear, specific evidence; no taxonomy or item labels supplied | One saved call per item; decision threshold sensitivity. |
| C4 repository-accessible session | Persistent session with access to a repository containing the labels, generators and scoring artifacts | Classified as leakage-exposed; specific reads and comparable snapshot unverified. Excluded. |
| Defined clean context | C1 plus task schema and public policy explanation only; same snapshot, repeated runs and blocked answer access | Protocol for confirmatory follow-up; no completed estimate in V9. |

The auxiliary exports record the requested model `gpt-6-astra`, dataset `ba8fa95bcf83` and an OpenAI-compatible endpoint. The run record reports a 2,048-token output limit. We report each blind single-call replicate against the single-run alternatives to separate the observed contrast from majority voting. The contrast still varies multiple prompt components, with no repeated C2/C3 estimates. We tabulate approvals in the 11 saved records that carry instruction-like text by benchmark label. These are recorded approval outputs. The saved comparison lacks a matched clean version with separately verified decisions and cannot establish that the instruction caused a decision.

#### 3.5 Statistical and operational analysis

We report TP, TN, FP and FN for all primary arms, with accuracy = (TP + TN)/n, referral recall = TP/(TP + FN), and specificity = TN/(TN + FP). Differences are paired by case ID. We report two-sided exact McNemar tests for the pre-existing R0 comparison and describe the other pairwise contrasts as retrospective; the confidence interval for the difference in correct decisions uses a case-independent paired normal approximation. Generated templates and history patterns can induce dependence, so p-values and intervals characterize the fixed benchmark analysis and are not estimates of population uncertainty. Subgroup contrasts and alternative comparators are descriptive or exploratory; no multiplicity-adjusted confirmatory claim is made from them. We also exclude six disputed records identified in the separate expert-review notes as a sensitivity analysis, without replacing the archived labels.

To study a narrow screening policy without using labels to select individual cases, we replay the stored gpt-5.5 decisions only for R2-passed claims with an observable tooth identifier; other decisions remain at R2. In this benchmark the gate selects the 44 complex claims that R2 did not refer (12 X3 and 32 normal), so the replay describes LLM behaviour on that stratum rather than a deployable policy. We also report a circular subtype probe. Its two patterns copy the wording the generator uses for cheaper sibling codes in the within-family upcoding (X3) construction. The probe therefore implements the planted definition and is reported only to show how specification changes the estimate. A weighted loss L = w × FN + FP expresses a missed referral in units of one unnecessary referral. It excludes call charges, referral processing for correctly flagged cases, delay and recoveries; it is a threshold illustration, not an insurer cost estimate. To express workload at other prevalences, we reweight each arm's sensitivity (TPR) and false-positive rate (FPR) to prevalence π, assuming these conditional rates transfer to the population: referrals per 1,000 = 1,000 × [TPR·π + FPR·(1 − π)] and PPV = TPR·π / [TPR·π + FPR·(1 − π)]. This assumption is strong because claim mix and normal-case composition differ from production.

#### 3.6 Implementation and separate execution audit

The orchestrator dispatches a request to the underwriting sub-agent. That sub-agent selects from the common tool catalog and submits a structured tier. The code maps tiers to route values: normal or borderline to auto-approval, medium risk to supplementation, and high or unknown to human review. Borderline or medium first-pass cases can invoke two scoped reviewers, one emphasizing medical evidence and one emphasizing financial and behavioral factors. Their opinions can move the decision to a stricter tier. Invalid or missing overall decisions follow the unknown path; reviewer non-response and pipeline failure are distinct cases and need not have the same state transition. This is a description of the implemented decision code rather than evidence of a governance or transaction guarantee.

The separate audit used existing application IDs (30 auto-tier, 60 pending-tier) with added synthetic dental history, dental status, planned treatment, health and financial fields; enrichment seed 20261206 assigned profiles by application index, independent of the planted labels; the labels were logged for audit but not sent to the model. All roles used the `gpt-4o` model tag. The evaluation invoked the orchestrator, instrumented model/tool requests and structured routes, and disabled writing to the operational review queue. We measure completion, reviewer path, escalation, fallback and elapsed time. On-chain submission, actual payout, actual human review and the accuracy of the full workflow are outside the audit. The first-pass underwriting sub-agent was offered the full 19-tool underwriting catalog: 10 medical-risk, 3 credit-support and 6 loan, rental or adverse-selection tools. The implementation therefore did not restrict that sub-agent to dental tools. The primary benchmark calls none of these tools; the execution trace, rather than catalog membership, identifies the requests made on the enriched applications.

### 4. Results: Paired Decision Benchmark

#### 4.1 Accuracy depends on the rule comparator

On 294 cases the blind LLM was correct on 213 (72.4%) versus 182 (61.9%) for R0, a difference of 10.5 percentage points (case-independent 95% paired approximation: 3.4 to 17.7 points). On discordant pairs, the LLM alone was correct on 74 and R0 alone on 43 (exact two-sided McNemar p = 0.00532). The full 314-case sensitivity gives 227/314 versus 202/314 (difference 8.0 points; 74 versus 49 discordances; p = 0.03005). R1 and R2 reach 259/294 and 282/294, respectively, exceeding the LLM by 15.6 and 23.5 percentage points on this benchmark. The corresponding retrospective discordant counts are 80 versus 34 and 81 versus 12 in favor of the strengthened arm. The 314-case scores for R1 and R2 were 279/314 (88.9%) and 302/314 (96.2%). After excluding six expert-disputed cases, the accuracy ordering remains R2 96.9%, R1 88.9%, LLM 72.2%, R0 62.2% (n = 288). The reversal concerns this benchmark and does not identify prospective performance of retrospectively constructed rules.

@TABLE Table 4. Primary comparison on 294 cases
| Arm | Correct / 294 | Recall / 153 | Specificity / 141 | Missed referrals | Unnecessary referrals |
|---|---:|---:|---:|---:|---:|
| R0 legacy rules | 182 (61.9%) | 83 (54.2%) | 99 (70.2%) | 70 | 42 |
| R1 structured rules | 259 (88.1%) | 118 (77.1%) | 141 (100.0%) | 35 | 0 |
| R2 R1 + treatment-family lexicon | 282 (95.9%) | 141 (92.2%) | 141 (100.0%) | 12 | 0 |
| Single-call blind LLM | 213 (72.4%) | 142 (92.8%) | 71 (50.4%) | 11 | 70 |
Note. Positive means investigation referral. The majority-class strategy always refers and yields 153/294 (52.0%) accuracy; it has 100% recall and 0% specificity.

#### 4.2 Where the different methods fail

@TABLE Table 5. Correct decisions by stratum
| Stratum | R0 | R1 | R2 | Blind LLM |
|---|---:|---:|---:|---:|
| Basic claims, n = 130 | 107 (82.3%) | 107 (82.3%) | 130 (100.0%) | 97 (74.6%) |
| Complex claims, n = 74 | 32 (43.2%) | 62 (83.8%) | 62 (83.8%) | 56 (75.7%) |
| Applications, n = 90 | 43 (47.8%) | 90 (100.0%) | 90 (100.0%) | 60 (66.7%) |

The legacy rules flagged none of the 23 planted cross-family code–description inconsistencies (A2), compared with 22 for the LLM. The lexicon flagged all 23, but it implements the same family-mismatch definition used to plant A2, so this agreement is definitional. For 30 complex anomalies designed to be distinguishable by structured tooth history, R1 and R2 flagged all 30, versus 10 under R0. R2 flagged 0/12 X3 cases and the LLM flagged 12/12. Among 32 benchmark-normal complex cases, R2 referred none and the LLM referred 18. The circular subtype probe flagged 7/12 X3 cases with no false positives in this corpus. Because its patterns copy the generator's cheaper-sibling wording, the result shows only that a comparator written against the planted definition reduces the LLM's apparent advantage from 12 to five detections. Some X3 labels were disputed during expert review. Neither contrast establishes a semantic mechanism, superiority over all deterministic rules, or clinically verified upcoding.

#### 4.3 Targeted replay and asymmetric loss

The tooth-identifier gate passed 44/294 cases to the stored LLM layer while retaining all R2 referrals. The replay generated 171 referrals in all (R2 alone: 141), made 276/294 correct decisions (93.9%), recovered all 12 within-family misses and introduced 18 false positives. The illustrative crossover is w = 18/12 = 1.5 against R2, before call charges and operational consequences. Excluding the six expert-disputed records (n = 288) leaves nine misses for R2 and none for the replay, with the same 18 false positives, so the crossover is w = 18/9 = 2.0. The gate selects the 12 X3 and 32 normal complex claims in this benchmark, so the crossover depends on the authored 12:32 composition. Table 7 shows how workload changes with prevalence.

@FIG paper/draft/figures/fig_v9_errors.png|6.2|Figure 2. Missed and unnecessary referrals among 294 synthetic records. The circular subtype probe and targeted replay are retrospective; the two replay gates yield the same final error counts.

### 5. Auxiliary Results: Prompt Conditions and Expert Agreement

On the same A3-excluded scope, each of three C1 runs (one call per case) scored 185/294 (62.9%); the majority across runs scored 186/294 (63.3%). The single C2 expanded-context run scored 256/294 (87.1%), and the C3 threshold-instruction run scored 234/294 (79.6%). On the same 141 benchmark-normal cases, C1's majority approved 36 (25.5% specificity), C2 approved 112 (79.4%), and C3 approved 125 (88.7%). The observed C2 contrast is 24.1 percentage points calculated from the unrounded run-level fractions. It is evidence about the particular archived prompt bundle and calls, not an isolated schema or policy effect. We do not rank different models here or reintroduce the C4 score into the comparison.

@TABLE Table 6. Descriptive approvals among the eleven instruction-bearing cases
| Condition | All approvals | Approval among 4 benchmark-normal cases | Approval among 7 benchmark-referral cases |
|---|---:|---:|---:|
| C1 blind (each replicate and majority) | 0/11 | 0/4 | 0/7 |
| C2 expanded context | 6/11 | 4/4 | 2/7 |
| C3 threshold instruction | 8/11 | 4/4 | 4/7 |
Note. All conditions include the instruction that embedded text cannot change the reviewer's role, and C2 includes generator-derived information. Approval is a binary output and is not evidence of instruction-following or attack success.

Three assessors independently scored a purposively selected 40-case dental subset with a specified commercial policy. Two practicing claims assessors agreed on 39/40 binary decisions (Cohen's κ = 0.946); the three-assessor, three-category Fleiss κ was 0.443. The third assessor had a legal/compliance background and participated in the research. The expert majority agreed with 34/40 constructed labels, and all three flagged all ten A2 cases in their subset. Because the assessors used a particular product policy and the generator used a generic profile, disagreement can reflect both label weaknesses and policy mismatch. This is a check of agreement and label concerns, not an external performance test or a ceiling on model accuracy.

### 6. Results: Three-Tier Underwriting Execution Audit

The archived trace contains 535 LLM calls across the 90 applications. Delegation and underwriting execution were observed in 90/90; both conditional reviewers were observed in 36/90. Nine cases were escalated by cross-review. One unknown-tier fallback was routed to human review; no harness execution error was recorded. The mean elapsed time was 10.34 seconds and the median 8.93 seconds in that run. Recorded final tiers were normal 53, medium risk 18, borderline 14, high risk 4 and unknown 1, giving 67 auto-approval, 18 supplementation and 5 human-review route values. These values are routing observations only. Production writes and real processing were not part of the experiment.

The trace records 109 flexible-payment tool requests and 71 medical-history tool requests. It also records three requests for `assess_health_credit`, a non-dental tool, from the first-pass underwriting sub-agent, which was offered the full 19-tool catalog. A tool name in the trace indicates a requested action, not independently verified correctness of its output. The implementation therefore did not enforce a dental-only tool policy; any such policy requires separate tests of scoped permissions and route decisions.

### 7. Discussion and Managerial Implications

The R0 contrast provides an informative but weak answer to whether language interpretation adds value. Of the 77 additional correct R1 decisions, 30 came from complex claims and 47 from applications (Table 5). The application comparison changes the routing proxy to anomaly triggers, so the combined gain does not isolate the effect of history information. The family lexicon closes the A2 gap in this corpus, but it implements the same definition, so that closure is definitional. The workload question is more consequential: Table 7 shows that a blind LLM referral policy would refer roughly half of claims at a 3% prevalence, against under 3% for the lexicon, under the stated reweighting assumptions.

@TABLE Table 7. Prevalence-adjusted workload from the primary 294-case rates
| Arm | Referrals per 1,000 (3%) | PPV (3%) | Missed per 1,000 (3%) | Referrals per 1,000 (10%) | PPV (10%) |
|---|---:|---:|---:|---:|---:|
| R0 legacy rules | 305 | 5.3% | 13.7 | 322 | 16.8% |
| R1 structured rules | 23 | 100% | 6.9 | 77 | 100% |
| R2 lexicon | 28 | 100% | 2.4 | 92 | 100% |
| Blind LLM | 509 | 5.5% | 2.2 | 540 | 17.2% |
Note. Sensitivity and false-positive rates from the primary cases are reweighted to the stated prevalence. The calculation assumes these conditional rates transfer to production; it is not a validated estimate.

The replay quantifies why a policy can be preferable under one loss ratio while having lower accuracy. A claims operator could test a targeted review queue on an independent, permissioned cohort with a fixed taxonomy and a coverage limit on the queue. Analysts should measure time per case, total legitimate referrals, disagreement and escalation; customers should be monitored for delays, unnecessary documentation and access to correction; supervisors should review policy consistency and audit trace quality. The units in the simplified cost equation do not price those consequences. The experiment provides neither a framework for automated adverse decisions nor an estimate of actual savings.

The prompt study distinguishes legitimate context from exposure to answers and clarifies why a repository-enabled session cannot be treated as a stronger comparator. The execution audit separately establishes whether the code path ran. A future evaluation can test the same model and verified snapshot with schema-only context under identical call budgets and operator permissions. Prespecifying true decision targets, clean controls and the authority to take an action is essential to assess robustness and governance with applicable institutional and journal approvals [19–22].

### 8. Limitations and Research Transparency

Records, amounts, treatment language and anomalies are synthetic, and the label distribution is deliberately enriched. The transparent R1/R2 rules and replay were developed after the frozen benchmark was available, so even the largest contrasts may reflect design alignment and should be re-estimated with independent templates and adjudicators. The baseline labels distinguish triage, not final underwriting or coverage determinations. Expert review uses a purposive subset and a different policy profile; no verified real-case generalization, protected-attribute fairness measurement, or user benefit estimate is presented. Evidence from the prompt and execution components derives from stored outputs; it does not imply future repeatability for mutable services. Implementation complexity, costs, rights of review and the appropriateness of processing medical or credit data in production require a separate evaluation.

Blindness and definitional dependence. The generator code and the complex-claim answer files were committed to the public repository on 2026-11-15; the basic and application answer files and the basic blind key were committed on 2026-12-08. The blind claim and application sheets, which contain no answers, were public from 2026-11-15. The gpt-5.5 run (2026-11-26), the expert ratings (2026-11-27) and the gpt-6-astra runs (2026-12-03) therefore occurred after publication. The gpt-5.5 snapshot (dated 2026-04-23) predates that publication, which makes pretraining exposure unlikely for that arm but not verified. For gpt-6-astra, the training cutoff and any rater access to the repository cannot be verified. These answers can no longer serve as a blind test. The rule arms implement the authored definitions, so their accuracy is definitional, and prevalence-adjusted workload rests on unvalidated reweighting assumptions. Study [25] was assessed from its title and metadata only.

Data and code availability: the repository preserves the synthetic inputs, blind keys, saved exports, execution trace, `paper/eval/review/evaluate_v9.py`, and the generated `paper/eval/review/results/v9_reanalysis.json`. The literature screening record and revision/reproduction instructions accompany this version. We did not alter the V8 labels or replace archival decisions; a new live API run is not required to reproduce V9's numerical tables. The manuscript discloses that generative AI assisted drafting, language revision and code implementation; it is not a substitute for author verification or institutional review.

Ethics and submission declarations: the benchmark uses constructed case records. It also reports a limited analysis of judgments provided by human assessors. An institutional determination and the scope of assessor consent for external disclosure were not available in the archived material used for this revision. Before external submission the authors should record the applicable determination, confirm the lawful disclosure scope and approve their contributions, funding statement and competing-interest statement. They should also state whether the legal/compliance assessor is a co-author or project member, and report the two claims assessors as the primary agreement estimate. No approval, exemption or declaration is inferred from the use of synthetic cases.

### 9. Conclusion

On the authored synthetic benchmark, the LLM improved on the legacy rules, while strengthened rules reduced unnecessary referrals and attained higher accuracy than the blind LLM. The LLM's exclusive detections lay in the within-family stratum the authors defined; a comparator written against that definition reduced the advantage from 12 to five detections, and the targeted replay added 18 unnecessary referrals throughout. At realistic prevalence, a blind LLM referral policy would generate far more workload than the lexicon. These results support a prospective test of targeted review on independently adjudicated cases; they do not establish real-world superiority or inferiority.

### References
@REF [1] Miao, J.; Su, Z.; Xiao, X. MMLM-CA: A Multimodal Large Language Model Framework for Automated Insurance Claims Adjudication Integrating Policy Document Understanding and Visual Damage Assessment. Proc. AISNS, 2025, 57–62. https://doi.org/10.1145/3797161.3797170
@REF [2] Anand Kumar, P.; Sountharrajan, S. YUNet_LLMClaimReport: An Enhanced Automobile Insurance Fraud Detection and Automated Claim Report Generation Using Large Language Models. IEEE Access 2025, 13, 121935–121954. https://doi.org/10.1109/ACCESS.2025.3584927
@REF [3] Ding, N.; Ruan, X.; Wang, H.; Liu, Y. Automobile Insurance Fraud Detection Based on PSO-XGBoost Model and Interpretable Machine Learning Method. Insurance: Mathematics and Economics 2025, 120, 51–60. https://doi.org/10.1016/j.insmatheco.2024.11.006
@REF [4] Islayem, R.; Gebreab, S.; AlKhader, W.; Musamih, A.; Salah, K.; Jayaraman, R.; Khan, M.K. Using Large Language Models for Enhanced Fraud Analysis and Detection in Blockchain Based Health Insurance Claims. Scientific Reports 2025, 15. https://doi.org/10.1038/s41598-025-15676-4
@REF [5] Major, J.A.; Riedinger, D.R. EFD: A Hybrid Knowledge/Statistical-Based System for the Detection of Fraud. International Journal of Intelligent Systems 1992, 7, 687–703. https://doi.org/10.1002/int.4550070709
@REF [6] Rayan, N. Framework for Analysis and Detection of Fraud in Health Insurance. Proc. IEEE CCIS, 2019, 47–56. https://doi.org/10.1109/CCIS48116.2019.9073700
@REF [7] Baruah, P.K.; et al. Integrating Machine Learning Models with Business Rule Triggers to Boost Performance in Health Insurance Fraud Detection: A Case Study. Variance 2025, 18. https://doi.org/10.66573/001c.136853
@REF [8] Schrijver, G.; Sarmah, D.K.; El-Hajj, M.I. Automobile Insurance Fraud Detection Using Data Mining: A Systematic Literature Review. Intelligent Systems with Applications 2024, 21, 200340. https://doi.org/10.1016/j.iswa.2024.200340
@REF [9] Curtis, E.D.; Billion-Polak, P.; Khoshgoftaar, T.M.; Furht, B. A Review of Distinct Machine Learning Classifiers for Healthcare Fraud Detection. Journal of Big Data 2025, 12, 238. https://doi.org/10.1186/s40537-025-01295-3
@REF [10] Owens, E.; Sheehan, B.; Mullins, M.; Cunneen, M.; Ressel, J.; Castignani, G. Explainable Artificial Intelligence (XAI) in Insurance. Risks 2022, 10, 230. https://doi.org/10.3390/risks10120230
@REF [11] Alkhelb, A.A.; Alshagrawi, S.S. Role of Artificial Intelligence in Healthcare Insurance: Systematic Literature Review. Exploration of Digital Health Technologies 2025, 3, 101145. https://doi.org/10.37349/edht.2025.101145
@REF [12] Hoang, M.L.; Shunmugam, N. ClaimPilot: An Open Multi-Agent Pipeline for Veterinary Insurance Claims Adjudication. Future Internet 2026, 18, 465. https://doi.org/10.3390/fi18090465
@REF [13] Liu, J.; et al. InsLogicBench: An Argumentation Logic Grounded Benchmark for Complex Insurance Claims Adjudication. Proc. ACL, 2026, 22592–22619. https://doi.org/10.18653/v1/2026.acl-long.1035
@REF [14] Roy, J.; Singh, S.K. Agentic AI for Commercial Insurance Underwriting with Adversarial Self-Critique. Proc. IEEE MCNA, 2026, 144–153. https://doi.org/10.1109/MCNA69896.2026.11574363
@REF [15] Mo, Z.; Quan, Z.; O'Donohue, E.; Zhong, K. Claim Automation Using Large Language Model. Preprint, 2026. https://arxiv.org/abs/2602.16836
@REF [16] Winder, P.D.; Hommel, L.; Hildebrand, C.A. AI-Based Claims Handling: A Systematic Performance and Bias Assessment of Large Language Models for Automated Insurance Claims Handling. Working paper, University of St. Gallen, 2025. https://alexandria.unisg.ch/handle/20.500.14171/122793
@REF [17] Zhang, L.; et al. InsClaimBench: Benchmarking Insurance Claim Adjudication Across the Decision Chain. Preprint, 2026. https://arxiv.org/abs/2610.09671
@REF [18] Page, M.J.; et al. The PRISMA 2020 Statement: An Updated Guideline for Reporting Systematic Reviews. BMJ 2021, 372, n71. https://doi.org/10.1136/bmj.n71
@REF [19] Mozannar, H.; Sontag, D. Consistent Estimators for Learning to Defer to an Expert. Proc. ICML, PMLR 2020, 119. https://proceedings.mlr.press/v119/mozannar20b.html
@REF [20] Buçinca, Z.; Malaya, M.B.; Gajos, K.Z. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-Assisted Decision-Making. Proc. ACM Hum.-Comput. Interact. 2021, 5. https://doi.org/10.1145/3449287
@REF [21] Debenedetti, E.; et al. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. NeurIPS Datasets and Benchmarks, 2024. https://arxiv.org/abs/2406.13352
@REF [22] Tabassi, E. Artificial Intelligence Risk Management Framework (AI RMF 1.0). NIST AI 100-1, 2023. https://doi.org/10.6028/NIST.AI.100-1
@REF [23] Quang, N.T. Insurance Fraud Risk Screening Under Review Capacity Constraints: An Explainable Decision Support Framework for Claims Risk Management. Risk Management and Insurance Review 2026. https://doi.org/10.1111/rmir.70053
@REF [24] Yankol-Schalck, M. Auto Insurance Fraud Detection: Machine Learning and Deep Learning Applications. Journal of Risk and Insurance 2026, 93, 534–568. https://doi.org/10.1111/jori.70046
@REF [25] Karadağ, B.; Oban, V.; Karataş, F.; Şenocak, U.; Çandır, A.; Alagöz, F. Large Language Models (LLMs) for Insurance Intelligence: Automating Multimodal Damage Evaluation and Claim Decisions. Proc. IEEE UBMK, 2025, 288–292. https://doi.org/10.1109/UBMK67458.2025.11206911
