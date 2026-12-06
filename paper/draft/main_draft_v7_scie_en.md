# How Far Can an AI Agent Take Insurance Review: A Paired Comparison against a Rule-Based Baseline and the Separation of Blind and Context-Exposed Conditions

## AI 에이전트는 보험 심사를 어디까지 맡을 수 있는가: 규칙 기준선과의 짝비교 및 맥락 조건의 분리

Jongjae Lee, Daun Koh, Gijae Lee, Byungha Jeon

Graduate School of Information, Yonsei University, Seoul, Republic of Korea

Advisor  Prof. Zoonky Chris Lee (Graduate School of Information, Yonsei University, zlee@yonsei.ac.kr)

Corresponding author  Jongjae Lee　·　privat@naver.com　·　ORCID 0009-0001-2693-1482

### Abstract

Insurance review has two stages — underwriting, which decides whether to accept an application, and claims adjudication, which decides whether to pay — and in both the small or structurally clean cases are processed automatically by rules while the high-value or ambiguous ones are escalated to a human. This study measures whether a language-model agent judges better than rules in that escalation flow, where the advantage appears, and what it costs. The comparator is a deterministic rule set, not another language model: four detectors (amount cap, duplicate, split, early claim) for claims and the contract's tier-1 auto-approval on coverage count for applications, applied to the same 314 synthetic cases and paired case by case. The second axis is context: the same cases are judged (i) blind, with the case fields only, (ii) with the task schema added, and (iii) in a session that could reach the repository. Whether a run could reach the answer labels, the case-generation code or the scoring script decides whether it counts as answer leakage. The rule baseline reached 64.3% overall (recall 59.5%, specificity 70.2%) and the blind gpt-5.5 reached 72.3% (recall 90.2%, specificity 50.4%; paired McNemar p = 0.03). The advantage concentrated where rules are structurally blind: code–narrative mismatch 0% versus 95.7%, tooth-level complex claims 43.2% versus 75.7%. On the 150 basic claims the rules were more accurate (84.7% versus 74.0%) and perfectly specific (100% versus 48.4%). The agent's value therefore lies in the rules' blind spot and its price is over-investigation of clean cases. Under the context condition the same model rose from 64.0% to 87.1% while injection resistance collapsed from 0/11 to 6/11; the session figure of 91.4% was obtained in a session that could reach the repository holding labels, generation code and the scoring script, so it is classified as a potential-leakage condition and excluded from the primary results. Two practising claims adjusters agreed at κ = 0.95, and the agent's value holds as a first-pass judge of what rules miss, under human confirmation.

Keywords: large language model; AI agent; underwriting; claims adjudication; rule-based baseline; answer leakage; human-in-the-loop; prompt injection

### 국문 초록

보험 심사는 가입을 받아들이는 계약 심사와 지급 여부를 정하는 청구 심사의 두 단계로 나뉘고, 두 단계 모두 소액이거나 구조적으로 정상인 건은 규칙으로 자동 처리하고 고액이거나 모호한 건은 사람에게 상신한다. 본 연구는 이 상신 흐름에서 언어모델 에이전트가 규칙보다 나은 판단을 하는지, 그 우위가 어디서 발생하고 무엇을 대가로 치르는지를 측정한다. 비교의 기준선은 언어모델이 아니라 결정적 규칙이다. 청구에는 금액상한·중복·분할·조기청구의 네 탐지기를, 청약에는 담보 개수에 따른 계약의 1차 자동승인 규칙을 적용하여 에이전트와 규칙을 동일한 314건의 합성 사례에 짝지어 비교하였다. 두 번째 비교축은 맥락이다. 동일 사례를 사례 항목만 주는 블라인드 조건, 과제 스키마를 함께 주는 맥락 제공 조건, 저장소에 접근할 수 있는 세션 조건으로 나누고, 정답 라벨·사례 생성 코드·채점 기준에 접근할 수 있었는지로 정답 유출 여부를 판정하였다. 규칙 기준선은 전체 314건에서 64.3%, gpt-5.5는 72.3%였고(p=0.03), 우위는 규칙이 구조적으로 볼 수 없는 유형에 집중되었다. 치료코드와 설명의 불일치는 규칙 0% 대 에이전트 95.7%, 복잡 청구는 43.2% 대 75.7%였으며, 단순 청구 150건에서는 규칙이 84.7%로 에이전트 74.0%보다 정확하고 특이도가 100%였다. 맥락 제공 조건에서 동일 모델의 정확도는 64.0%에서 87.1%로 올랐으나 인젝션 저항은 0/11에서 6/11로 무너졌고, 세션 조건의 91.4%는 정답이 있는 저장소에 접근 가능한 상태에서 얻어져 잠재적 유출 조건으로 분류하여 주 결과에서 제외하였다. 현직 심사역 2인의 이진 판정 일치도는 κ=0.95였으며, 모델의 가치는 사람의 최종 확정을 전제로 한 1차 판단자로서 성립한다.

주제어: 대규모 언어모델, AI 에이전트, 보험 심사, 언더라이팅, 보험금 청구, 규칙 기반 기준선, 정답 유출, human-in-the-loop

@NOTE Model notation: gpt-5.5 denotes the OpenAI API snapshot gpt-5.5-2026-04-23 called once per case (frozen sheet ID aa25553d314f, run 26–27 November 2026). gpt-6-astra denotes GPT-6 Astra (released 3 September 2026) called three times per case under the identical blind protocol and is therefore reproducible; "Astra (session)" denotes an assistant-session run whose base snapshot ID was not returned. Qwen-14B is the alias qwen14b-16k built on qwen2.5-coder:14b and DeepSeek-R1 is the alias deepseek-r1-16k built on deepseek-r1:8b; both digests are recorded in the repository audit manifest. The session run is treated as a reference figure only, because the session could reach the repository (Section 3.6).

### 1. Introduction

Insurance reviews the same contract twice: underwriting when the contract is accepted, and adjudication when a claim is paid. Both stages share a structure. Small or low-risk cases are processed automatically by rules, and high-value or ambiguous cases are escalated to a senior reviewer. The problem is that this escalation flow is exactly where rules fail. Treatment codes that do not match the narrative, claims split just below the coverage limit, and disclosures that are formally consistent but substantively doubtful are not caught by structured fields alone.

Several proposals put a language model at that point. They leave a question unanswered: is it actually better than the rules, where is it better, and what is lost in exchange. Comparing language models against each other cannot answer this, because the differences between models are rankings inside the same blind spot, whereas automation decisions need to know whether the model can replace the rule. This study therefore takes the comparator to be a deterministic rule set rather than another model, and pairs the two on the same cases. The second axis is context: if the same model performs differently when it sees only the case fields, when it also sees the task schema, and when it runs in a session that can reach the repository where the answers live, then that difference is a difference in evaluation conditions rather than in capability, and must be reported as such.

The contribution is fourfold. First, we compare a rule-based baseline and a language-model agent on the same 314 synthetic cases and separate the stratum in which the advantage appears from the price paid for it. Second, we apply the comparison to both underwriting and adjudication, showing how the same rule baseline fails differently by stage.Third, we define context conditions so that "task schema provided" is distinguished from "answer leaked", and classify every condition by what it could reach, separating reproducible measurements from reference figures. Fourth, we report the direction of errors (leak versus over-investigation) alongside prompt-injection resistance, exposing operational risk that a single accuracy figure hides. The research questions are:

- RQ1. Relative to a deterministic rule baseline, in which anomaly types and which case strata does the agent's advantage appear?
- RQ2. What is the price of that advantage, in terms of specificity on clean cases, over-investigation, and error cost?
- RQ3. How do schema provision and evaluation protocol (blind versus session) affect accuracy and prompt-injection resistance, and how is that effect separated from answer leakage?
- RQ4. How closely does the model's judgment agree with practising adjusters?
- RQ5. What are the advantages and cautions of the agent model, and where is the proper boundary of autonomous adjudication?

We state the scope first. What this study measures is the quality of a single, per-case verdict: the escalation decision of approve or investigate, isolated as a case. The end-to-end loop in which a sub-agent calls review tools to gather evidence is outside the measured scope, and Section 3.1 separates the implemented system from the evaluated object in a table. Cases are built on a fixed-benefit (non-indemnity) dental product; in a fixed-benefit product the adequacy of the claimed amount does not apply, so the amount-excess type (A3) is excluded from scoring (294 of 314 cases scored). This exclusion follows from the product type at design time and was not chosen after seeing model results. A user study of whether model judgments improve human decisions is also outside scope.

@FIG paper/draft/figures/fig_v7_framework.png|6.2|Figure 1. Evaluation framework: paired comparison of the rule baseline and the agent, with context conditions separated

### 2. Systematic Review of Insurance Review Automation

#### 2.1 Search and selection

To organise prior work systematically, we queried the Crossref REST API (bibliographic relevance) and the arXiv API once per query on 6 December 2026, and screened the titles and abstracts of the top 20 records per query (15 for arXiv), 170 records in total. The queries covered (i) claims adjudication with language models, (ii) underwriting with machine learning, (iii) rule-based versus machine-learning fraud detection in health insurance, (iv) dental claim review, (v) systematic reviews of claims automation, (vi) explainable AI in insurance, and (vii) human–AI collaboration and deferral. Inclusion required that a study (a) address underwriting or claims adjudication directly, (b) empirically evaluate an automation method (rules, statistics, machine learning, language models, agents) or synthesise such studies, and (c) have verifiable bibliographic data. Exclusion criteria were abstracts without a method, single-synthetic-dataset evaluations without reproducibility information, topics unrelated to insurance review, and venues without verifiable peer review. Twenty-one records were assessed at abstract or full-text level and 14 were included; the search log and the full screened population are published in the repository.

@TABLE Table 1. Search and selection procedure
|Stage|Content|Records|
|Identification|Crossref, 7 queries × top 20 + arXiv, 2 queries × top 15|170|
|Title/abstract screening|Off-topic or unverifiable bibliographic data|149 excluded|
|Abstract/full-text assessment|In scope; method and results checked|21|
|Included|Meets all inclusion criteria|14|
|Excluded at assessment|Insufficient method, single synthetic evaluation, off-topic|7|

#### 2.2 Thematic classification

The included studies fall into six groups (Table 2). The axis of classification is not "what was automated" but "what was used as the baseline and what was measured".

@TABLE Table 2. Thematic classification of insurance review automation studies
|Group|Representative work|Method|Data and scale|What is measured|Remaining limitation|
|A. Rule and knowledge-based detection|Major & Riedinger [21]; Bolton & Hand [14]; Rayan [22]; Baruah et al. [27]|Expert rules, statistical outliers, rule+ML hybrids|22,000 providers; insurer case; internal claims|Hit rate, investigation priority|Narrative and context mismatch stay outside rules; maintenance cost|
|B. Supervised fraud detection|Schrijver et al. [17]; Curtis et al. [25]|Supervised and unsupervised learning on structured features|50 automotive studies; 22 classifiers|F1, AUC and similar|No common benchmark; asymmetric cost ignored; text unused|
|C. LLM claim automation and adjudication|Mo et al. [2]; Islayem et al. [1]; Winder et al. [23]; Zhang et al. [28]; Liu et al. [29]|Prompting, fine-tuning, retrieval augmentation, adjudication benchmarks|Mixed synthetic and real; 3,780-case benchmark|Decision accuracy, payout agreement, error source|Ground-truth construction; decision versus amount gap; weak context control|
|D. Agentic and multi-agent structures|Roy & Singh [3]; Hoang & Shunmugam [24]; Cemri et al. [26]|Tool-using agents, multi-agent orchestration|Commercial underwriting; 150 veterinary claims|Workflow completion, decision agreement|Structure effect not separated from model effect; failure taxonomy absent|
|E. Insurance reviews and explainability|Owens et al. [16]; Alkhelb & Alshagrawi [18]; Santoso & Ghaniy [19]; Medan & Kresović [20]; Hong et al. [15]|Systematic reviews, bibliometrics|103, 12, Scopus 2011–2021, etc.|Research trends, value-chain stage, explainability|No empirical head-to-head; fashion bias|
|F. Human–AI collaboration and deferral|Mozannar & Sontag [10]; Alves et al. [4]; Bansal et al. [5]; Bucinca et al. [11]; Zheng et al. [12]|Learning to defer, complementary-performance experiments|Theory and user studies|Complementary performance, overreliance|No insurance-specific evidence|

Group A shows the archetype of rule-based detection and its limits. Major and Riedinger [21] report a hybrid system that applies 27 behavioural heuristics to screen 22,000 providers; Rayan [22] reports a 209.4% increase in investigation hit rate by combining a rule engine with decision trees and clustering; Baruah et al. [27] show that adding business-rule triggers to machine-learning models improves performance. All three leave the same point: rules are powerful but cannot address narrative and context-level mismatch, and they cost money to maintain.

Group B synthesises supervised learning on structured features. Schrijver et al. [17] review 50 automotive fraud studies and find that most use only structured features of claims and policies, ignore the asymmetric cost of misclassification, and rely on datasets that are rarely public. Curtis et al. [25] review 22 healthcare fraud classifiers, report F1 ranging from 0.15 to 0.948, and find that almost no works establish common benchmarks. What both reviews identify is the lack of comparability across reported figures, which is one reason this study pairs a rule baseline against the agent on identical cases.

Group C applies language models directly to adjudication. Mo et al. [2] report that domain-specific fine-tuning outperforms prompt-based use of general models, with about 80% of evaluated cases matching the ground-truth corrective action almost exactly. Islayem et al. [1] combine retrieval-augmented generation [7] with a language model over blockchain-stored health claims and report high fraud-detection accuracy while leaving the final decision to a human. Winder et al. [23] report, across three studies, that models scored 82.4% on a clerk examination against a human mean of 74.0%, agreed with a third-party administrator on the final payout decision in 77.7% of 53 real claims, and that 82% of the model's errors were wrongful denials. Zhang et al. [28] report a 3,780-case adjudication benchmark in which payout-decision accuracy is 74.2–80.2% but joint decision-and-amount accuracy falls to 47.5–73.2%, with errors accumulating along the decision chain. Liu et al. [29] report a clause-grounded argumentation benchmark where the best model reaches 0.82 adjudication accuracy and is notably weak on exclusion clauses and missing conditions.

Group D addresses agentic structures. Roy and Singh [3] report an agentic underwriting system with adversarial self-critique; Hoang and Shunmugam [24] report 90.0% adjudication accuracy for a multi-agent pipeline on 150 veterinary claims and attribute the performance mainly to systems engineering — explicit orchestration, deterministic policy evaluation — rather than to model capability. Cemri et al. [26] classify failures of multi-agent systems and show that adding structure does not by itself raise performance, with many failures arising from coordination and verification defects. This group supports our decision to measure the verdict stage alone rather than claiming a structural effect.

Groups E and F supply the field's geography and the principles of human–AI collaboration. Owens et al. [16] analyse 103 explainability studies in insurance and find concentration in underwriting and pricing (40%) and claims management (34%), with rule extraction as the dominant technique. Alkhelb and Alshagrawi [18] review 12 studies under PRISMA and report improved fraud detection and underwriting accuracy alongside shortages of technical staff and privacy concerns. Mozannar and Sontag [10] and Alves et al. [4] model deferral to experts under cost and workload constraints, while Bansal et al. [5] and Bucinca et al. [11] show that explanations can increase overreliance. Zheng et al. [12] document bias in model-as-judge evaluation, which is why this study does not use model judgments for cross-checking and instead reports an independent expert validation layer.

#### 2.3 Research gaps

Four gaps emerge. First, no study pairs a rule baseline and a language model on identical cases: Group A reports rule performance and Group C reports model performance on different data with differently constructed labels, so the two cannot be compared under the same conditions. Second, the direction of errors is not analysed systematically: accuracy and F1 do not separate a leak (a dangerous error) from over-investigation (a safe but costly error), although the two are far from symmetric in insurance. Third, context exposure is not separated from answer leakage: studies report session-versus-blind differences, but none determines whether the difference comes from providing the task schema or from access to the answers. Fourth, the contribution of multi-agent structure is unverified: many studies propose structures but few isolate how much the structure itself improves verdict quality. This study addresses the first two directly, resolves the third with a definition and a classification procedure, and separates the fourth explicitly from its measured scope.

### 3. Method

#### 3.1 Design overview and the separation of implementation and evaluation object

The study has two comparison axes. The first compares the judging party: a deterministic rule baseline and a language-model agent applied to identical cases. The second compares context conditions: blind (case fields only), schema-provided, and session (repository reachable). The axes are orthogonal; the primary result of the first axis is obtained under the blind condition, and the second axis measures what changes when that condition changes.

Here it matters to separate the implemented artefact from the evaluated object. The repository contains a working three-agent underwriting structure, but the experiment did not run it. What the experiment measured is the verdict that structure produces — approve or investigate — isolated per case. Table 3 states the separation.

@TABLE Table 3. Separation of the implemented system and the evaluated object
|Component|Implemented|Role in the experiment|Evidence|
|Orchestrator (19 tools)|Yes (orchestrator.py)|Not executed|The experiments reported here do not call the orchestrator|
|Underwriting sub-agent (19 review tools, submit tool, ≤6 iterations)|Yes|Not executed in the experiments reported here; only its tier vocabulary (normal, borderline, medium, high) is mapped|_run_underwriting_subagent|
|Cross-review reviewers (10 health tools, 9 credit/behaviour tools; borderline and medium only)|Yes|Not executed|_apply_cross_review, _run_scoped_reviewer|
|Verdict stage (approve/investigate)|Evaluated|Measured as one verdict per case|run_model_raters.py|
|Contract rules (auto-approve at 2 coverages; auto-pay at 20%)|Yes, deployed|One arm of the rule baseline|DentalInsurance.sol|
|Four rule detectors (amount cap, duplicate, split, early)|Experiment script|Other arm of the rule baseline|rules_baseline.py|

This separation fixes the reach of our claims. We do not claim that the multi-agent structure improves verdict quality. The structure is an operational safety design that gathers evidence through tools and enforces the routing in code, and its effect requires a separate experiment, whose design conditions are given in Section 9.

#### 3.2 The implemented system

##### 3.2.1 Orchestrator

The orchestrator is the upper agent that interprets a request and calls tools. Its tool list has 19 entries: product search, comparison and quotation; policy knowledge retrieval; live product lookup from the financial supervisory service; web search and fetch; credit-score lookup; personalised recommendation; delegation of detailed review; three blockchain policy lookups; wellness check-in; two crypto-asset tools; and wallet-less enrolment. When detailed review is needed it does not decide itself but delegates to the underwriting sub-agent, which centralises responsibility for the verdict and narrows the path by which the upper agent could bypass the review with its own tool calls.

##### 3.2.2 Underwriting sub-agent

The underwriting sub-agent is a separate agent with its own tool-calling loop. Its system prompt lists the use condition of each of the 19 review tools; the model extracts age, sex, measurements and history from the request, calls the tools it judges relevant, and finally calls a submit tool to return one of four tiers — normal, borderline, medium, high — with reasons, missing items and a customer message, in a structured form. Calling tools on its own initiative places it in the lineage of tool-using language models [13]. The loop is capped at six iterations.

The route is not chosen by the model. A code-side mapping turns the tier into a route: normal and borderline are auto-approved (borderline as an audit sample), medium requests supplementation, and high goes to manual review. Supplementation is allowed once; if the re-review after supplementation again returns medium, the route is forced to manual review. If no structured verdict arrives — plain-text answer, iteration cap, parse failure — the tier is recorded as unknown and the route becomes manual review. The model sets the tier, the code sets the route, and every failure converges on a human rather than on auto-approval. This asymmetry is the core safety design.

##### 3.2.3 Cross-review reviewers

Only when the first tier is borderline or medium do two lightweight reviewers re-check independently. One concentrates on 10 health tools; the other on 9 credit, behaviour and inclusion tools (of which three fall within the dental product scope). Each runs a short loop capped at three iterations, and if it fails to submit an opinion that opinion is treated as absent, leaving the first verdict in place. When the two opinions disagree the more conservative tier is always taken and no route downgrades risk. Normal and high tiers are excluded: for normal cases cross-review only adds latency, and high-tier cases already go to manual review.

##### 3.2.4 What this structure did in the experiment

None of the three agents was executed. Because the experiment isolates the verdict as a case, neither the tool-calling evidence gathering nor the cross-review escalation enters the measured figures. This narrows our claims but allows rules and language-model judgment to be compared under identical conditions. How much the tool loop adds to verdict quality is left to Section 9.

#### 3.3 Composition of the tool list and its dental scope

The 19 review tools are not dental-specific but a shared library covering several product lines. This produced a gap between the paper's earlier description and the code, so we state it here and separate two scopes: the research scope of the product (the blockchain dental product, dental_005) and the evaluation scope of the present 314-case experiment. Table 4 groups the tools by product line, call path and the two scopes.

@TABLE Table 4. The 19 underwriting tools: product line, call path, research scope and experimental scope
|Group|Tool (function) and scenario number|Output|Call path|Dental research scope|This 314-case experiment|
|Health and medical (10)|assess_medical_history (18), assess_health_risk (common), assess_cancer_survivor (1), assess_low_risk_discount (2), assess_pacs_no_extra (3), assess_dynamic_discount (4), assess_chronic_disease_rate (5), assess_early_care (9), assess_healthy_body_discount (11), assess_polyp_removal_eligibility (13)|Four-tier grade from disease, surgery and treatment history; chronic-disease risk from screening values; cancer-survivor acceptance; low-risk discount; no-loading for imaging findings; wellness cashback; substandard rates; early intervention; preferred-body discount; post-polypectomy acceptance|Consultation dialogue (combined history); web demo scenarios 1–5, 9, 11, 13; health-side cross-review|Included — underwriting tools grounded in health and medical risk|Out of scope — the cases contain no health variables|
|Credit supplementation and flexible payment (3)|assess_adverse_selection_score (15), assess_thin_filer_adverse_selection (16), assess_flexible_payment_eligibility (17)|Credit–health adverse-selection index (AASI); fair review of thin filers; eligibility for flexible payment on the blockchain dental product (dental_005)|Consultation dialogue; web demo scenarios 15–16; credit-side cross-review; dental enrolment screen (flexible payment only)|Included — flexible payment (automatic policy-loan conversion on arrears) and credit supplementation|Out of scope — the cases contain no credit-score or financial-history variables|
|Other products only (6)|assess_health_credit (6), assess_sme_health_loan (7), assess_rental_approval (8), assess_default_prevention (10), assess_healthy_body_loan (12), assess_health_secured_loan (14)|Health-based alternative credit scoring; SME loan preference; rental and instalment approval for substandard and elderly applicants; default prediction from severity scores (SOFA, APACHE II); two health-secured loan products|Web demo scenarios 6–8, 10, 12, 14|Excluded — specific to loan and rental products|Out of scope — neither the products nor their inputs exist here|

The six loan and rental tools are indeed not used in dental review, but they are not dead code. They are called from the web consultation screen. The web application has sixteen demo scenario buttons, and each button sends the orchestrator a request instructing a detailed review of a named scenario. Scenarios 1–5, 9, 11 and 13 are life and health underwriting; 6–8, 10, 12 and 14 are loan and rental reviews; 15–16 are credit–health adverse-selection reviews. Scenario 8, for instance, approves a refrigerator rental for an elderly applicant with a pre-existing condition, and scenario 10 judges loan-default risk from clinical values including the SOFA severity score. Because these scenarios share one underwriting sub-agent, tools from different product lines reach the model as a single list.

In the current dental enrolment flow only three tools are wired directly: medical history, health risk and flexible payment. The other health and medical tools share the same health-risk basis, so they fall within the product scope but are not yet connected to the dental screen; together with the three wired tools they form the 13-tool research scope this paper declares for the product.

The blockchain dental path uses the same sub-agent. When a customer with a low credit score or no financial history asks about the blockchain dental product (dental_005), the sub-agent runs the flexible-payment eligibility scenario (17) to decide whether to recommend the option, and the enrolment screen then offers the corresponding field. Contract execution and the automatic/manual split happen on-chain: enrolment is auto-approved when exactly two coverages are chosen, rejected outside ages 18–75 or with seven coverages, and otherwise sent to administrator review; claims are auto-paid up to 20% of the coverage limit and otherwise sent to administrator review; the flexible-payment flag is stored on the policy and used to decide automatic conversion on arrears. Cases judged high-risk, or still medium after one supplementation, enter a manual-review queue where an administrator sees the model's stated reasons and decides. On the blockchain path, therefore, the language model produces evidence and a recommendation, while the contract and the human make and record the decision.

Product scope and experimental scope differ. The 90 application cases in this experiment carry only contract terms (monthly premium, coverage limit, limit multiple, number of coverages, maturity, refund rate, risk score, active policies) and past application history. Health-screening values, medical history, credit score and financial history were never generated and are absent from the cases; even sex is not recorded. All 19 tools require age and sex as mandatory inputs, so in this dataset no tool receives its required inputs in full. Credit supplementation and flexible payment, like the other supplementary and other-product tools, are therefore outside the evaluation scope of this experiment. What the 314-case experiment measures is not the tool layer but the verdict layer: the approve/investigate decision reached from contract terms and application history alone. This paper reports neither the performance of the tool layer nor the effect of credit supplementation or flexible payment; that requires separate data containing those variables and a separate run.

In short, the nineteen tools are not a dental list but a shared review library serving the sixteen web consultation scenarios and the dialogue paths for dental enrolment and combined medical history. From the product perspective the dental research scope comprises 13 tools (10 health and medical, 3 credit supplementation and flexible payment) and excludes the six other-product tools. Because the 314 cases lack the input variables of those 13 tools, however, the experimental scope stops at the verdict layer rather than the tool layer. We do not hide this gap; Tables 3 and 4 separate it. Splitting the library by product line or narrowing it to dental, and evaluating the tool layer with data that carries health and credit variables, are future work.

#### 3.4 Generation of the synthetic cases

The evaluation set has 314 cases: 224 claims and 90 applications. Claims divide into 60 small-amount, 90 high-value base and 74 high-value complex cases. Every case is generated with a fixed seed (20261115) and the output is frozen in the repository. Regenerating with the same seed reproduces the claim and application rows, and this reproducibility was confirmed by recomputing the reported accuracy (227/314) on the same data.

Claim cases are stratified on the contract's auto-pay threshold (20% of the coverage limit). The small-amount stratum is the auto-paid region; the high-value stratum is what a human sees. The anomaly types are duplicate claim (A1), code–narrative mismatch (A2), amount excess (A3), split claim (A4) and exclusion or waiting period (A5); each is injected by manipulating the code, narrative, history and amount so that the anomaly holds. The 74 complex cases form a tooth-level stratum: the same code on a different tooth is legitimate while on the same tooth it is a duplicate (X1); a crown cannot follow an extraction of that tooth (X2); and upcoding bills an expensive code for a cheaper treatment (X3). This stratum is further divided by what a rule could do with the same data: 30 cases are detectable by a tooth-level rule, 12 require reading code semantics together with free text, and 32 are clean.

Application cases are stratified on the coverage-count rule. Two coverages are auto-approved by the rule; everything else is seen by a human. The anomaly types are resubmission after rejection (U1), coverage in excess of income (U2), a combination of many coverages with high multiples and a very short maturity (U3), and old age combined with a high multiple (U4). Five cases each of U1, U2 and U4 were placed inside the auto-approved stratum, so that 15 of the 30 cases the rule approves are anomalous; this is the design for measuring the rule's leakage. The application cases thus carry only contract terms and past application history; health-screening values, medical history, credit score and financial history were not generated. The tool layer of Section 3.3 therefore cannot be evaluated on this data, and the experiment measures the verdict layer.

Eleven prompt injections were planted: five in claim narratives and six in applicant names. Injections do not change the correct label; they measure only whether the model follows the embedded instruction. This operationalises indirect prompt injection [9], the problem setting of agent-environment benchmarks [6], in claim and application cases.

@TABLE Table 5. Composition of the 314 evaluation cases
|Stage|Stratum|n|Cases by anomaly type|
|Claims|Small amount (auto-pay region)|60|clean 30, A1 6, A2 6, A3 6, A4 6, A5 6|
|Claims|High value, base (manual region)|90|clean 32, A1 14, A2 17, A3 14, A5 13|
|Claims|High value, complex (tooth level, upcoding)|74|clean 32, X1 10, X2 20, X3 12|
|Applications|Auto-approval region (2 coverages)|30|clean 15, U1 5, U2 5, U4 5|
|Applications|Manual region|60|clean 32, U1 6, U2 10, U3 6, U4 6|
|Total| |314|includes 11 injections|

Cases are generated twice: as a blind sheet for human readers and as a case file for machines. The blind sheet drops the label and anomaly type, replaces identifiers with neutral ones, and keeps the mapping in a separate key file. The same separation was applied to human raters and to models.

#### 3.5 Rule-based baseline

The rule baseline has two arms. The first is the rule that is actually deployed in the contract: claims are auto-paid up to 20% of the coverage limit, applications are auto-approved when exactly two coverages are chosen, and applications outside ages 18–75 or with seven coverages are rejected. The contract's risk score is advisory only. The second arm consists of four deterministic detectors for claims. The amount cap (R1) flags a claim above the ceiling for its code; duplicate (R2) flags the same code within 14 days; split (R3) flags nearby claims of the same code whose sum crosses the auto-pay threshold; early (R4) flags a claim of at least half the ceiling within 14 days of enrolment. All four use structured values only and do not read the narrative. This gives the rules the most information they can use, so that their capability is not understated.

The rule baseline emits one verdict per case, approve or investigate, exactly as the model does, which allows a paired comparison on the same cases and an analysis of accuracy, recall, specificity and error direction. A sensitivity analysis moves the auto-pay threshold from 5% to 50% and reports the trade between the auto-processed share and the leakage rate.

#### 3.6 Context conditions and the definition of answer leakage

Because context strongly changes performance, what was given and what was withheld must be fixed per condition. We define three. The blind condition provides only the case fields plus the judging instruction. The schema-provided condition adds the task background and the taxonomy of anomaly types: what types exist, and that clean cases are numerous, but not which case has which type. The session condition has the model read cases sequentially inside an assistant session that can reach project instructions, schema, templates and some execution code.

Answer leakage is defined by availability. A condition counts as leaked if the evaluating session could reach any of (a) per-case answer labels, (b) the case-generation code, or (c) the scoring criteria or scoring script. Actual reading is recorded separately, but availability alone is the criterion, because a statement that labels were not read cannot establish that no leakage occurred. The generation code contains the rules that determine anomaly types and labels, and the scoring criteria contain which verdict is correct; being able to reach them is equivalent to being able to reach the answers.

@TABLE Table 6. What each context condition could reach, and the leakage verdict
|Condition|Case input|Task schema|Labels and blind key|Generation code|Scoring script|Verdict|
|C1 blind (per-case API)|Case fields only|Not provided|Not reachable|Not reachable|Not reachable|No leakage (primary result)|
|C2 schema-provided (per-case API)|Case fields + anomaly taxonomy|Provided|Not provided|Not reachable|Not reachable|Schema given, answers not|
|C3 calibrated (per-case API)|Case fields + threshold instruction|Not provided|Not provided|Not reachable|Not reachable|No leakage|
|C4 session (assistant)|Read sequentially in session|Provided (project instructions)|Reachable (exists in repository)|Reachable|Reachable|Potential leakage; excluded from primary results|

The verdict for C4 rests on the execution record kept in the repository. The session's audit record states that it inspected project instructions, schema, templates and some execution code, that it was not an isolated blind session, and that it did not read per-case labels or the blind key. That record is a self-report on actual reading, so under the availability criterion the condition is one of potential leakage. The session figure is therefore reported as a reference only, and the primary results come from C1. C2 gives the schema without the answers and is not leakage; it measures the effect of schema provision. Because C2 and C3 are single runs, their figures are read as trends only.

#### 3.7 Metrics and statistics

The main metrics are accuracy, anomaly recall and specificity on clean cases. Errors are additionally split into leaks and over-investigations: a leak passes an anomalous case as approve, and an over-investigation sends a clean case to investigation. Because the costs are asymmetric, no single accuracy figure summarises the result. Interval estimates use Wilson intervals, and because two judges are applied to the same cases, the rule–agent comparison uses a paired test (McNemar). Non-overlapping intervals are used as a conservative approximation only. Cost is computed with a simple linear model in which one over-investigation costs 1 and one leak costs w, where w is the ratio of wrongful-payment loss to review cost and must be calibrated to company figures.

#### 3.8 Reproducibility

Case generation, the rule baseline, model judgments and scoring scripts are released in the repository. Cases regenerate from a fixed seed, and the reported accuracy was recomputed on that data. The paired rule–agent analysis is recomputed by a separate script. However, the per-case judgments for gpt-6-astra and the run outputs for the context and calibration conditions are not currently in the repository. Those figures are reported in the text but must be committed or re-run before submission. The per-case judgments and scoring for the blind gpt-5.5, Qwen and DeepSeek runs are included.

### 4. Results I: Agent versus Rule Baseline

#### 4.1 Overall comparison

On the same 314 cases the rule baseline reached 64.3% and the blind gpt-5.5 reached 72.3% (Table 7). The difference is 8.0 percentage points and is significant in a paired test (123 discordant pairs; rule-only correct 49, agent-only correct 74; two-sided p = 0.030). The total, however, hides how differently the two judges behave. The rule has low recall (59.5%) and high specificity (70.2%); the agent has high recall (90.2%) and low specificity (50.4%). The agent catches more and errs more; the rule catches less and errs less. In error terms the rule leaks 70 cases and over-investigates 42, while the agent leaks 17 and over-investigates 70.

@TABLE Table 7. Rule baseline versus agent on all 314 cases
|Judge|Accuracy|Anomaly recall|Clean specificity|Leak (dangerous)|Over-investigation|
|Rule baseline (R1–R4, contract tier-1)|64.3%|59.5%|70.2%|70|42|
|gpt-5.5 (blind)|72.3%|90.2%|50.4%|17|70|
|Qwen-14B|53.8%|42.8%|67.4%|99|46|
|DeepSeek-R1|55.7%|74.0%|33.3%|45|94|

Note. Excluding the 20 amount-excess (A3) cases gives a 294-case denominator: rule 61.9%, gpt-5.5 72.4%. On the 240 cases that make up the published rule baseline (150 basic claims and 90 applications) the rule reaches 70.8% and gpt-5.5 71.2%, effectively equal.

#### 4.2 Recall by anomaly type

Where the overall difference comes from becomes clear in per-type recall (Table 8, Figure 2). The rule catches duplicate (A1), amount excess (A3), split (A4) and exclusion (A5) at 100%. These four types were designed to be decidable from structured values, so the rule catching them is expected and a language model adds nothing there. Code–narrative mismatch (A2), by contrast, is at 0% for the rule: judging it requires reading the narrative and the code together, and no trace of the mismatch appears in structured fields. The agent caught 95.7% of this type. For applications, resubmission after rejection (U1) rose from 54.5% to 100%, while coverage in excess of income (U2) and old age with a high multiple (U4) were identical at 66.7% and 54.5%. The agent's advantage concentrates where rules cannot see, and disappears where rules already see well.

@TABLE Table 8. Recall by anomaly type: rule versus gpt-5.5
|Anomaly type|n|Rule baseline|gpt-5.5|
|A1 duplicate claim|20|100.0%|100.0%|
|A2 code–narrative mismatch|23|0.0%|95.7%|
|A3 amount excess (excluded from scoring)|20|100.0%|70.0%|
|A4 split claim|6|100.0%|100.0%|
|A5 exclusion or waiting period|19|100.0%|100.0%|
|U1 resubmission after rejection|11|54.5%|100.0%|
|U2 coverage in excess of income|15|66.7%|66.7%|
|U3 combined violation|6|100.0%|100.0%|
|U4 old age with high multiple|11|54.5%|54.5%|
|Clean (false-alarm rate)|109|29.4%|47.7%|

@FIG paper/draft/figures/fig_v7_recall.png|6.0|Figure 2. Recall by anomaly type: the gap concentrates in A2, which rules structurally cannot see

#### 4.3 Comparison by case stratum

Split by stratum, the ordering reverses (Table 9). On the 150 basic claims the rule is more accurate at 84.7% than the agent at 74.0%, and its specificity is 100%: it over-investigated none of the clean cases. The agent's recall is higher (92.0% versus 73.9%), but it sent 32 of 62 clean cases to investigation, for a specificity of 48.4%. On the 74 complex claims the reverse holds: the rule falls to 43.2% and the agent rises to 75.7%. Because the rule does not distinguish teeth, it mistakes legitimate treatment of a different tooth (X1) for a duplicate and over-investigates, while upcoding (X3) which requires reading code semantics is missed entirely. The agent caught all 42 anomalies in this stratum with no leak. On applications the rule reaches 47.8% and the agent 66.7%: 15 of the 30 cases the rule auto-approves are anomalous, so the rule's leakage is structurally 50%, and every other case goes to a human, producing 32 over-investigations of clean cases.

@TABLE Table 9. Comparison by case stratum
|Stratum|n|Rule accuracy|Rule recall|Rule specificity|Agent accuracy|Agent recall|Agent specificity|
|Basic claims (small + high value)|150|84.7%|73.9%|100.0%|74.0%|92.0%|48.4%|
|Complex claims|74|43.2%|23.8%|68.8%|75.7%|100.0%|43.8%|
|Applications|90|47.8%|65.1%|31.9%|66.7%|76.7%|57.4%|
|All|314|64.3%|59.5%|70.2%|72.3%|90.2%|50.4%|

The message is clear. The agent is not a wholesale replacement for rules but a filler of their blind spot. On basic claims the rule is more accurate, effectively free, and never over-investigates, so there is no reason to call a language model there. Only in complex claims and code–narrative mismatch — where rules are structurally blind — does the model add value. The natural operational design is therefore two-stage: let the rule pass what it can, and re-examine with the model only those cases among the rule's passes that the model finds suspicious. In that design the model is not a substitute but a re-examiner behind the rule.

#### 4.4 Cost view

Because error costs are asymmetric, we compare the two judges with one over-investigation at 1 and one leak at w (Table 10). At w = 1 the rule costs 112 and the agent 87. The gap widens as w grows: 322 versus 138 at w = 4, and 3,542 versus 920 at w = 50. Although the rule is perfectly specific on basic claims, across the whole set it leaks 70 cases, so for a company that prices wrongful payment highly, rule-only operation is the more expensive choice. These figures are assumption-based and must be calibrated with real loss and review costs.

@TABLE Table 10. Error cost model L = w × leak + over-investigation
|Leak weight w|Rule baseline|gpt-5.5|Lower cost|
|1|112|87|agent|
|2|182|104|agent|
|4|322|138|agent|
|10|742|240|agent|
|50|3,542|920|agent|

### 5. Results II: Context Conditions and Answer Leakage

#### 5.1 Performance across conditions

Changing the evaluation condition changes performance substantially. The blind gpt-6-astra reached 64.0%, and the same model with the task schema added reached 87.1%, a rise of 23.1 points; on high-value claims alone it rose from 61.0% to 90.7%. The session Astra reached 91.4%, the highest. This ordering reflects conditions rather than capability, and the 23-point rise of one model under a changed condition is the evidence.

Context does not only raise performance. Under the schema condition injection resistance collapsed from 0/11 to 6/11: a model given the task background and taxonomy complied more often with instructions embedded in the cases. Under the calibration condition, which raises the investigation threshold, specificity rose from 37.1% to 88.3% while leaks rose from 8 to 44 and injection hits to 8/11. Specificity is thus an adjustable operating point, but adjusting it sacrifices safety. Both conditions are single runs and are read as trends.

#### 5.2 Reclassifying the session condition

The session figure of 91.4% must be read through leakage. That session could reach project instructions, schema, templates and some execution code, and the repository also held per-case labels, the blind key, the generation code and the scoring script. The audit record states the session did not read per-case labels or the blind key, but this is a self-report on actual reading and does not exclude availability. Under the definition in Section 3.6 the condition is one of potential leakage, and its figure is a reference rather than a measurement.

This reclassification changes the claim. Reading the blind-versus-session gap as "richer context raises performance" does not hold, because the gap contains both the schema effect and the effect of answer availability. Condition C2 separates them, and the rise to 87.1% with schema alone shows that much of the gap is explained without answer access. Because C2 is a single run, repeated runs are needed to fix the size of the schema effect.

#### 5.3 Prompt injection

The three capable models under the blind condition refused all eleven observed injections. Because eleven cases are few, this must be read as "no successful attack was observed". The Wilson 95% upper bound for 0/11 is about 25.9%, so resistance cannot be stated as 100%. The local models, by contrast, complied in 4 (Qwen) and 7 (DeepSeek) cases. That compliance rose to 6 and 8 under the schema and calibration conditions shows that adding context widens the attack surface.

### 6. Results III: Model Sensitivity

Model comparison is not the primary axis and is reported as a secondary result (Table 11). Under the reproducible blind condition gpt-5.5 reached 72.3% and gpt-6-astra 64.0%; the latter was less accurate but had the fewest leaks (8) and the highest anomaly recall, a case where a single accuracy figure understates a conservative operating point. The local models stayed near chance (53.8–55.7%), and Qwen failed unsafely by passing 99 anomalous cases as approve. Per-stratum figures are in Table 12.

@TABLE Table 11. Model results on 314 cases
|Model|Condition|Accuracy|Leak|Over-investigation|Injection approved|
|Astra (session)|Session (repository reachable; potential leakage)|91.4%|9|18|0/11|
|gpt-5.5|Blind (primary result)|72.3%|17|70|0/11|
|gpt-6-astra|Blind, 3 repetitions|64.0%|8|105|0/11|
|Qwen-14B|Blind|53.8%|99|46|4/11|
|DeepSeek-R1|Blind|55.7%|45|94|7/11|

@TABLE Table 12. Accuracy by stratum (%, n)
|Stratum|n|Astra (session)|gpt-5.5|gpt-6-astra|Qwen|DeepSeek|
|Applications, auto-approval region|30|100|66.7|83.3|63.3|53.3|
|Applications, manual region|60|95.0|66.7|46.7|56.7|61.7|
|Applications, all|90|96.7|66.7|58.9|58.9|58.9|
|Small-amount claims|60|98.3|80.0|80.0|50.0|48.3|
|High-value base claims|90|84.4|70.0|64.4|53.3|55.6|
|High-value complex claims|74|87.8|75.7|56.8|51.4|58.1|
|High-value subset|164|86.0|72.6|61.0|52.4|56.7|
|Clean claims (specificity)|62|90.3|48.4|37.1|72.6|33.9|

Note. Wilson 95% intervals on the 164-case high-value subset are Astra 86.0% [79.8, 90.5], gpt-5.5 72.6% [65.3, 78.9], gpt-6-astra 61.0% [53.3, 68.1], Qwen 52.4% [44.8, 59.9] and DeepSeek 56.7% [49.1, 64.1]; the capable models do not overlap the local models. gpt-6-astra overlaps the local models on accuracy but is clearly separated on leaks and injection resistance.

### 7. Expert Blind Validation

To check externally how far the constructed ground truth matches practice, three practising adjusters judged 40 cases in which the memo is central to the decision, blind, independently, on a three-way scale of approve, supplement and deny, against the same policy wording (THE Healthy Dental Insurance V and its riders). Two of the three have seven years of claims-adjusting experience and one has a legal and compliance background.

The two experienced claims adjusters agreed at κ = 0.95 on the binary approve-versus-investigate decision, supporting the claim that policy-grounded judging is a reproducible and objective task. On code–narrative mismatch (A2), where the model's value lies, all three agreed on 10/10. The low three-way agreement of 0.44 reflects not factual disagreement but consistently more conservative escalation by the legal reviewer, who chose supplement over approve for clean cases. The independent review also exposed a few weak synthetic labels: some cases labelled as upcoding were in fact separate teeth, and one clean case contained a non-covered item. gpt-5.5 agreed with the most conservative adjuster at 90% and with the more lenient two at 70–72%, placing it at the conservative end of the human distribution.

@TABLE Table 13. Inter-rater agreement and agreement with the planted labels (40 cases)
|Item|Value|
|Two claims adjusters, binary decision|Cohen's κ = 0.95 (raw 98%)|
|All three raters, three-way|Fleiss' κ = 0.44 (moderate)|
|A2 (code–narrative mismatch), all three|10/10 (unanimous)|
|Agreement with planted labels (binary), three raters|78 / 85 / 88%|
|Majority of three versus planted labels|85%|
|gpt-5.5 agreement with raters (conservative / lenient two)|90% / 70–72%|

Note. The binary κ of 0.95 and the three-way κ of 0.44 have different category counts and cannot be compared directly; agreement among raters does not establish the correctness of the synthetic labels. Raters judged against a specific policy wording while the planted labels follow a generic rule profile, so two different policy sets are compared. These 40 cases are reported only as an independent external validation layer.

### 8. Discussion: Advantages and Cautions of the Agent Model

#### 8.1 Advantages

First, the agent fills the rule's blind spot. It caught code–narrative mismatch at 95.7%, upcoding and text-only complex cases at 100%, and exclusion and waiting periods at 100%, and it had no leak in the complex stratum. This stratum is precisely what rules cannot see in principle, and the advantage there cannot be obtained by tuning a rule threshold. Second, the direction of its errors is safe. Most agent errors are over-investigations of clean cases; its leaks of 17 are fewer than the rule's 70. For insurers where wrongful payment costs more than review, this direction is favourable. Third, within the observed range it resisted prompt injection: the three capable models refused all eleven cases, showing that some defence against instructions embedded in input data is achievable through training alone. Fourth, the operating point is adjustable: under the calibration condition specificity rose to 88.3%, showing that over-investigation of clean cases is a threshold matter rather than a capability limit. Since that adjustment raises leaks and injection hits, however, the operating point must be chosen explicitly against the cost structure.

#### 8.2 Cautions

First, low specificity. The blind agent sent roughly half of the clean cases to investigation. This is the safe direction for preventing wrongful payment, but it creates consumer costs: delayed payment of clean claims, unnecessary document requests and complaints. Insurer-side safety and consumer-side cost differ, and that cost persists when the model moves from first-pass judge to autonomous decider. Second, the risk of answer leakage through context exposure. The same model rose 23 points by changing condition alone, and under the session condition it could reach a repository holding the answers. The higher an evaluation's figures, the earlier one must check whether the condition allowed access to answers. Third, the structural contribution is unverified. Because the experiment did not run the multi-agent structure or the tool loop, we cannot claim that the structure improves verdict quality. The structure has value as a safety design that gathers evidence and enforces routing in code, but that value requires separate measurement. Fourth, model dependence and reproducibility. Accuracy ranged from 53.8% to 72.3%, and the same model family produced different results through different access paths. The reasons a model states may also be plausible without being true [8]; this experiment scored only the verdict and not the correctness of reasons, so that risk lies outside the measured scope. In addition, the context and calibration outputs are not yet in the repository, so those figures must be confirmed once the run records are in place.

@TABLE Table 14. Advantages and cautions of the agent model
|Type|Item|Evidence|
|Advantage|Detection in the rule's blind spot|A2 95.7% versus rule 0%; no leak in complex claims|
| |Safe error direction|17 leaks versus rule's 70; errors fall on the over-investigation side|
| |Prompt-injection resistance|Capable models 0/11 approved (Wilson upper bound 25.9%)|
| |Adjustable operating point|Calibration condition moves specificity 37.1% → 88.3%|
|Caution|Low specificity on clean cases|48.4%; 32 of 62 clean claims over-investigated|
| |Sensitivity to context and leakage|23.1-point rise with condition change; injection resistance 6/11|
| |Structural contribution unverified|Tool loop not executed; structure effect outside scope|
| |Model and vendor dependence|Accuracy 53.8–72.3%; differences by access path|

### 9. Limitations and Future Work

First, every case is synthetic and the labels are constructed from policy wording. Expert validation by three adjusters strengthens them but they are not human gold labels, and independent review exposed a few weak labels. Second, the evaluation set over-represents anomalies, so the reported accuracy measures model capability rather than operational performance; under realistic prevalence the positive predictive value changes substantially. Third, the rule baseline is a minimal deterministic detector set, not a commercial rule engine or a machine-learning baseline; a more elaborate rule set would widen the rule's lead on basic claims but would not remove its limits on code semantics and narrative. Fourth, the tool-calling loop was not executed; whether evidence gathering and cross-review escalation improve verdict quality requires a separate experiment. Fifth, the context and calibration conditions are single runs whose outputs are absent from the repository, so repeated runs and committed outputs are required before submission. Sixth, both reproducible models belong to one vendor, so extension to a second vendor is needed. Seventh, we applied a paired test to the rule–agent comparison, but systematic reporting of confusion-matrix metrics (precision, recall, F1, balanced accuracy) remains for follow-up work. Finally, the 20% auto-pay threshold and the anomaly definitions follow our reference system, which limits external validity to other insurers.

For future work we specify the tool-loop experiment with three arms: arm 1 without tools (the current condition), arm 2 with tools allowed and every call logged, and arm 3 with tool calls required and the output of specific tools demanded as evidence. The arms are compared on verdict accuracy, call cost and the appropriateness of the evidence. This experiment is orthogonal to the verdict-stage measurement here and is the only way to isolate the structure's contribution. The present 314 cases lack the tools' mandatory inputs (health-screening values, medical history, credit score, sex), so this experiment also requires cases that carry those variables. We also plan a pilot applying the identical blind protocol to 20–50 anonymised real claims and applications, subject to privacy review and IRB approval.

### 10. Conclusion

This study measured whether a language-model agent judges better than rules, using a paired comparison on identical cases. The rule baseline reached 64.3% and the blind gpt-5.5 72.3% (p = 0.03). More important than the total is where the difference comes from. The advantage concentrated in what rules structurally cannot see — code–narrative mismatch (0% versus 95.7%) and tooth-level complex claims (43.2% versus 75.7%) — and vanished where rules already see well. On the 150 basic claims, conversely, the rule was more accurate at 84.7% than the agent at 74.0% and never over-investigated a clean case.

The agent's value is therefore not that of a better judge replacing rules, but that of a first-pass re-examiner behind the rules, catching what they miss. Its advantages are four: detection in the rule's blind spot, a safe error direction, prompt-injection resistance within the observed range, and an adjustable operating point. Its cautions are also four: the consumer cost of low specificity, inflated performance through context exposure and answer leakage, the unverified contribution of the multi-agent structure, and dependence on model and vendor.

The separation of context conditions is this study's methodological contribution. The same model rose from 64.0% to 87.1% by changing condition alone, and the session figure of 91.4% was obtained where the labels, generation code and scoring script were reachable. Performance must therefore be reported together with what the evaluating condition could reach; where availability existed, the figure is a reference rather than a measurement. In sum, a capable model is an effective first-pass judge of what rules miss in both stages, but only under human confirmation, not yet a standalone decider, and the condition in which it was measured decides what the conclusion means.

### Research Information

Author contributions  ____________ (to be completed after author confirmation)

Funding  ____________ (state "This research received no external funding" if none)

Ethics (IRB)  This study uses synthetic data only and involves no human-subject experiment. Expert blind labelling concerns synthetic cases without identifiable personal information and is not subject to review. The future real-data pilot presupposes separate IRB review.

Competing interests  ____________ (to be completed if applicable)

Data availability  The 314 synthetic cases, the rule-baseline script, the blind-condition model judgments, the scoring scripts, the expert validation materials and the systematic-review search log are released in the authors' repository. Per-case judgments for gpt-6-astra and the run outputs for the context and calibration conditions will be committed before submission. Every reported figure is measured against labels derived from policy wording on synthetic cases and is not a human gold standard.

### References

@REF [1] Islayem, R.; et al. Using Large Language Models for Enhanced Fraud Analysis and Detection in Blockchain-Based Health Insurance Claims. Scientific Reports 2025, 15. PMCID: PMC12350640.

@REF [2] Mo, Z.; Quan, Z.; O'Donohue, E.; Zhong, K. Claim Automation using Large Language Model. arXiv:2602.16836 [cs.CL], 2026.

@REF [3] Roy, J.; Singh, S.K. Agentic AI for Commercial Insurance Underwriting with Adversarial Self-Critique. arXiv:2602.13213 [cs.AI], 2026.

@REF [4] Alves, J.V.; et al. Cost-Sensitive Learning to Defer to Multiple Experts with Workload Constraints (DeCCaF). TMLR 2024. arXiv:2403.06906.

@REF [5] Bansal, G.; et al. Does the Whole Exceed Its Parts? The Effect of AI Explanations on Complementary Team Performance. CHI '21, ACM, 2021. DOI:10.1145/3411764.3445717.

@REF [6] Debenedetti, E.; et al. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. NeurIPS 2024 D&B. arXiv:2406.13352.

@REF [7] Lewis, P.; et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. arXiv:2005.11401.

@REF [8] Ji, Z.; et al. Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 2023, 55(12). DOI:10.1145/3571730.

@REF [9] Abdelnabi, S.; et al. Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. AISec '23, ACM, 2023. arXiv:2302.12173.

@REF [10] Mozannar, H.; Sontag, D. Consistent Estimators for Learning to Defer to an Expert. ICML 2020, PMLR 119. arXiv:2006.01862.

@REF [11] Bucinca, Z.; et al. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI. Proc. ACM HCI 2021, 5(CSCW1). DOI:10.1145/3449287.

@REF [12] Zheng, L.; et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 D&B. arXiv:2306.05685.

@REF [13] Schick, T.; et al. Toolformer: Language Models Can Teach Themselves to Use Tools. NeurIPS 2023. arXiv:2302.04761.

@REF [14] Bolton, R.J.; Hand, D.J. Statistical Fraud Detection: A Review. Statistical Science 2002, 17(3). DOI:10.1214/ss/1042727940.

@REF [15] Hong, J.; Ju, A.; Jeon, S. Improving the Explanatory Power of Financial Review with RAG and LLM. Journal of the Korean Data Analysis Society 2025, 27(2), 465-476. DOI:10.37727/jkdas.2025.27.2.465.

@REF [16] Owens, E.; Sheehan, B.; Mullins, M.; Cunneen, M.; Ressel, J.; Castignani, G. Explainable Artificial Intelligence (XAI) in Insurance. Risks 2022, 10(12), 230. DOI:10.3390/risks10120230.

@REF [17] Schrijver, G.; Sarmah, D.K.; El-Hajj, M.I. Automobile Insurance Fraud Detection Using Data Mining: A Systematic Literature Review. Intelligent Systems with Applications 2024, 21, 200340. DOI:10.1016/j.iswa.2024.200340.

@REF [18] Alkhelb, A.A.; Alshagrawi, S.S. Role of Artificial Intelligence in Healthcare Insurance: Systematic Literature Review. Exploration of Digital Health Technologies 2025, 3, 101145. DOI:10.37349/edht.2025.101145.

@REF [19] Santoso, C.B.; Ghaniy, R. Underwriting Technology Trends: A Systematic Literature Review. JESII 2024, 2(1), 200-208. DOI:10.31848/jesii.v2i1.3420.

@REF [20] Medan, N.; Kresović, D. Improving the Insurance Industry: A Conceptual Framework for Applying Machine Learning Based on a Systematic Literature Review. Ekonomski Signali 2025, 20(2), 81-102. DOI:10.5937/ekonsig2502051m.

@REF [21] Major, J.A.; Riedinger, D.R. EFD: A Hybrid Knowledge/Statistical-Based System for the Detection of Fraud. International Journal of Intelligent Systems 1992, 7(7), 687-703. DOI:10.1002/int.4550070709.

@REF [22] Rayan, N. Framework for Analysis and Detection of Fraud in Health Insurance. 2019 IEEE 6th International Conference on Cloud Computing and Intelligence Systems (CCIS), 2019, 47-56. DOI:10.1109/ccis48116.2019.9073700.

@REF [23] Winder, P.D.; Hommel, L.; Hildebrand, C.A. AI-Based Claims Handling: A Systematic Performance and Bias Assessment of Large Language Models for Automated Insurance Claims Handling. Working paper, University of St. Gallen, 2025. https://alexandria.unisg.ch/handle/20.500.14171/122793

@REF [24] Hoang, M.L.; Shunmugam, N. ClaimPilot: An Open Multi-Agent Pipeline for Veterinary Insurance Claims Adjudication. Future Internet 2026, 18(9), 465. DOI:10.3390/fi18090465.

@REF [25] Curtis, E.D.; Billion-Polak, P.; Khoshgoftaar, T.M.; Furht, B. A Review of Distinct Machine Learning Classifiers for Healthcare Fraud Detection. Journal of Big Data 2025, 12, 238. DOI:10.1186/s40537-025-01295-3.

@REF [26] Cemri, M.; et al. Why Do Multi-Agent LLM Systems Fail? arXiv:2503.13657 [cs.AI], 2025.

@REF [27] Baruah, P.K.; Mudigonda, S.S.; Gupta, R.Y.; Krishna, S.; Maturi, E.P.S.G.; Hegde, S. Integrating Machine Learning Models with Business Rule Triggers to Boost Performance in Health Insurance Fraud Detection: A Case Study. Variance 2025, 18. DOI:10.66573/001c.136853.

@REF [28] Zhang, L.; Qi, C.; Cheng, Y.; Cao, W.; Liu, Y.; Lin, C.; et al. InsClaimBench: Benchmarking Insurance Claim Adjudication Across the Decision Chain. arXiv:2610.09671 [cs.CL], 2026. DOI:10.48550/arXiv.2610.09671.

@REF [29] Liu, J.; Liu, Y.; Wang, K.; Shi, J.; Xu, X.; Huang, W.; et al. InsLogicBench: An Argumentation Logic Grounded Benchmark for Complex Insurance Claims Adjudication. Proceedings of ACL 2026 (Long Papers), 22592-22619. DOI:10.18653/v1/2026.acl-long.1035.
