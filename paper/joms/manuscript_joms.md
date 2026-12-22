# What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims

## Abstract

**Background.** Health insurers' underwriting and claims review handle sensitive personal and health data, making open-weight large language models (LLMs) on internal networks the realistic option; evidence on what they add to rules is lacking.

**Objective.** To synthesise research on insurance review automation and evaluate how local LLMs should combine with rules in closed-network health insurance review.

**Methods.** Systematic review with PRISMA 2020 and PRISMA-S (41 studies; Crossref, arXiv, OpenAlex; December 2026; search strategies in Online Resource 3). Synthetic dental insurance cases with design-defined labels (main scope n = 294) formed a development and two held-out sets differing only in narratives. Six local LLMs were compared with strengthened rules and machine-learning baselines under preregistered hypotheses, with 90 paired prompt-injection cases and a confirmation.

**Results.** No study compared LLMs with a rule baseline on identical cases or tested prompt injection against LLM review. No LLM alone exceeded the rules. In claims, LLMs detected 14–21 of 24 same-family upcoding cases that rules missed (1) but sent 46–65% of normal claims to investigation; for numeric-only underwriting, a character n-gram classifier outperformed the LLMs. Combination mattered more than the model: investigating only when both flag raised accuracy to 83.0% but was vulnerable to injection; investigating when either flag cut missed anomalies from 24 to 3–10 and reduced injection-driven approvals to 0–2 versus 9–27 in confirmation.

**Conclusions.** Local LLMs should be given authority to add investigations, not to approve; structured fields should be left to rules and machine learning.

**Keywords:** Local large language models; Closed-network deployment; Health insurance review; Systematic literature review; Prompt injection; Synthetic benchmark

## 1. Introduction: rationale and question

Health insurers decide at underwriting whether to accept an applicant and on what terms, and at claims whether and how much to pay. Both decisions combine human judgement with rule engines, and generative artificial intelligence is increasingly proposed as an aid. Health insurance review processes personal credit and health information, so in jurisdictions that require separation of business systems from external networks—as Korea does for financial companies under the Electronic Financial Supervision Regulation, with relaxations since the 2024 roadmap [@fsc2024roadmap,fsc2026security]—cloud services remain restricted where unique identifiers or personal credit information are processed [@fsc2026cloud]. The 2026 financial-sector AI guidelines define AI as an aid and leave the final decision, and responsibility for it, with staff [@fsc2026ai]. For clinical informatics, the practical question is therefore not whether an LLM can replace a reviewer, but whether an open-weight model running inside the closed network can help select, more accurately than rules alone, the cases that need human review. Break-even analyses support the economic plausibility of on-premise deployment [@pan2025cost].

Research on insurance review automation has progressed from rule- and statistics-based fraud detection [@major1992efd,rayan2019framework,baruah2025integrating,kim2021sna] through supervised classifiers [@ding2025automobile,yankol2026auto,nabrawi2023fraud,suda2025comparison,olivia2026machine,quang2026insurance,kim2022bike,hur2022empirical,yun2026credit] to LLMs and agents [@mo2026claim,islayem2025using,winder2025ai,zhang2026insclaimbench,liu2026inslogicbench,miao2025mmlm,anandkumar2025yunet,karadag2025large,huang2026gender]. Yet the systematic review reported here found that only 5 of 34 empirical studies compared a rule baseline with another method on the same cases, and only partially; none evaluated prompt injection against LLM review; three addressed local deployment; and only seven reported misses and false alarms separately. The two errors do not cost the same: a missed anomaly leads to claim leakage, whereas a false alarm consumes reviewer capacity and delays payment. Outsider-written claim narratives can also carry hidden instructions, a route for indirect prompt injection [@greshake2023not,debenedetti2024agentdojo]. Judging adoption from accuracy alone can therefore hide both the expensive error and the security risk.

This study first reports a PRISMA 2020 systematic review of 41 studies on insurance review automation. It then evaluates, on synthetic dental insurance cases with design-defined labels, six local LLMs running on a single PC against strengthened rule and machine-learning baselines. Underwriting and claims are analysed separately because they differ in the evidence that drives the decision (numeric contract fields versus a claimant-written narrative), the consequence of error (adverse selection versus claim leakage), and the injection route. Two held-out sets that keep the generation structure and change only the narratives test overfitting, and injection is compared on the same cases before and after insertion. Hypotheses and the analysis plan were fixed before any model was run. The research questions are:

- **RQ1.** How has research on insurance review automation handled rule baselines, model dependence, error direction, deployment environment, and adversarial input?
- **RQ2.** How does the standalone performance of local LLMs compare with rule and machine-learning baselines on identical cases, and how does it differ between underwriting and claims?
- **RQ3.** How does the way rules and LLMs are combined affect accuracy, missed anomalies, and human review volume?
- **RQ4.** How much do prompt injections placed in claim narratives and applicant fields change decisions, and do the combination rule and an input-segmentation defence mitigate the effect?

The comparison has been missing because LLM studies compared models with labels or human decisions [@zhang2026insclaimbench,liu2026inslogicbench,dsouza2026benchmarking], whereas rule-based studies addressed structured data from before the LLM era. Real claim data are hard to send to external models for privacy reasons and public data are scarce [@schrijver2024automobile]; synthetic data and local execution relieve these constraints at the price that results depend on generator design. The study makes four contributions: (i) coding 41 studies along six axes and quantifying gaps in same-case rule comparison and injection evaluation; (ii) showing on identical cases and held-out sets that standalone LLM decisions do not exceed rules but contribute where rules cannot (claim narratives), while machine learning suits numeric underwriting; (iii) showing on paired cases that the design selected for accuracy (K1) is the most vulnerable to injection whereas investigating when either rule or LLM flags a case (K2) blocks most of the effect irrespective of model, confirmed with new instructions; and (iv) releasing preregistered hypotheses, input hashes, model digests, raw run outputs and verification scripts.

## 2. Methods

### 2.1 Systematic review: search, selection and coding

The review is a systematic review with narrative synthesis and a primary comparative evaluation, addressing RQ1; it is reported in line with PRISMA 2020 [@page2021prisma] and PRISMA-S [@rethlefsen2021prismas], with narrative synthesis following SWiM [@campbell2020swim]. The completed checklists are Online Resources 1 and 2, and the copy-paste executable search strategies, screening record and coding tables are in Online Resource 3. One reviewer performed the review and the protocol was not registered in advance; all deviations are declared in the checklists. Three search rounds were run on 6 and 13 December 2026. Rounds 1 and 2 queried the Crossref REST API (7 and 12 queries; top 20 records per query) and the arXiv API (2 and 4 queries; top 15), covering insurance claim adjudication and underwriting, fraud detection, explainable AI, LLM deployment, prompt injection and rule-baseline comparison. Round 3 supplemented Korean literature with ten Korean-language Crossref queries (top 20) and six OpenAlex queries restricted to Korea-affiliated authors (top 25; two failed with server errors). Because Crossref relevance counts rest on lexical matching, the top records per query formed the screening population; auxiliary queries on methodological grounds were not added to the included set.

Studies were included if (a) they addressed underwriting or claims decisions (payment, fraud or anomaly investigation) in insurance, or synthesised such studies, with LLM work on adjacent review such as lending admitted as a separate group; (b) they were empirical studies whose data, method and metrics could be established from the record and abstract, or reviews stating their search and selection method; and (c) they appeared in a peer-reviewed journal or conference. Preprints and working papers were admitted for recent LLM work with their type flagged, whereas preprints and theses were excluded from traditional machine-learning fraud detection. Records were checked in Crossref, KISTI, arXiv, OpenAlex and Semantic Scholar; only one full text was checked [@islayem2025using]. Table 1 summarises the flow. Included studies were grouped by object of automation and reported comparison (Table 2) and coded along six axes: rule baseline, multiple models, error direction, deployment environment, adversarial input, and human final decision (Table 3). A second, blind coding pass on a stratified sample of nine studies and all six axes (54 items) was performed by an LLM assistant from the same coding sheet without access to the first pass; its agreement and adjudication are reported in Sect. 3.1, and coding definitions are in Online Resource 3 (Sect. S11).

:::table
id: flow
caption: Search and selection flow (PRISMA 2020).
widths: 3.1, 9.3, 1.6
size: 7.6
note: Relevant candidates are records whose eligibility could not be established from the bibliographic record and abstract, or which failed a criterion; they are not studies rejected at full-text review. Per-record screening decisions and coding results are provided in Online Resource 3.
| Stage | Content | Records |
| Identification (search) | Round 1: 170 (core 135, auxiliary 35); round 2: 300 (core 190, auxiliary 110); round 3 domestic supplement: 300 | 770 |
| Duplicate removal | Unique records by identifier (DOI, arXiv ID, otherwise title) | 550 |
| Auxiliary-query records | Used for methodological background only; separated from the included set | 124 |
| Title and abstract screening | Out of scope among 426 core-query records | 328 excluded |
| Eligibility assessment | 30 included records (29 studies) plus 68 relevant candidates | 98 |
| Eligibility exclusions | Evaluation information unavailable 26; overview, survey or proposal without evaluation 21; traditional ML preprint or thesis 12; prediction rather than decision 9 | 68 excluded |
| Other routes | Reference list of the previous version | 12 |
| Final inclusion | 34 empirical studies (insurance 31, adjacent finance 3) and 7 reviews; 7 domestic journal articles | 41 |
:::

:::table
id: groups
caption: Group composition of the included studies.
widths: 2.8, 0.5, 4.3, 4.9, 4.1
size: 7.5
note: Study numbers follow the reference list of the manuscript; the full coding of all 41 studies is given in Online Resource 3, Tables S5 and S6.
| Group | n | Studies | Main comparison and metric | Remaining limitation |
| A. Rule- and knowledge-based | 4 | [@major1992efd,rayan2019framework,baruah2025integrating,kim2021sna] | Rule-engine hit rate; rules combined with ML | Context outside the rules |
| B. Supervised fraud detection | 9 | [@ding2025automobile,yankol2026auto,nabrawi2023fraud,suda2025comparison,olivia2026machine,quang2026insurance,kim2022bike,hur2022empirical,yun2026credit] | Accuracy and F1 between classifiers; some cost and capacity | Structured features only |
| C. Underwriting ML | 3 | [@choudhari2026bias,shahzad2026adverse,hwang2020optimal] | Risk grades, fairness, adverse selection | No rule baseline |
| D. LLM claim decisions and analysis | 9 | [@mo2026claim,islayem2025using,winder2025ai,zhang2026insclaimbench,liu2026inslogicbench,miao2025mmlm,anandkumar2025yunet,karadag2025large,huang2026gender] | Agreement with labels or human decisions; differences between models | No same-case rule comparison; no adversarial input |
| E. Agents and multi-agent systems | 6 | [@roy2026agentic,hoang2026claimpilot,dsouza2026benchmarking,richardson2026agentic,sajid2025multiagentic,sajid2026hierarchical] | Workflow completion, agreement, configurations | Structure and model not separated |
| F. Reviews | 7 | [@schrijver2024automobile,curtis2025review,owens2022explainable,alkhelb2025role,santoso2024underwriting,medan2025improving,custers2027explainable] | Trends, adoption stage, explainability | No performance comparison |
| G. Adjacent financial review | 3 | [@stein2025measuring,hong2025rag,yoo2026persona] | LLM decisions in lending; adversarial evaluation | Different tasks and outcomes |
:::

:::table
id: coding
caption: Coding of the 34 empirical studies and the position of this study.
widths: 4.6, 0.8, 4.0, 1.0, 5.2
size: 7.6
note: Coding is based on the bibliographic record and abstract (one full text checked). "Unknown" means that the record and abstract do not settle the item, not that the study lacks the feature. The full coding is given in Online Resource 3, Tables S5 and S6.
| Coding axis | Yes | Partial | Unknown | This study |
| Compared with a rule baseline on the same cases | 0 | 5 [@rayan2019framework,baruah2025integrating,hoang2026claimpilot,richardson2026agentic,kim2022bike] | 1 | Rule and ML baselines on identical cases |
| Multiple models or configurations compared | 19 | 5 | 6 | Six local models as repeated checks |
| Error direction (misses, false alarms) or cost reported | 6 | 8 | 16 | Misses and false alarms separated; post hoc cost |
| Deployment environment (of 18 LLM studies) | local 3, external 5 | – | 10 | Single PC, local; external calls blocked |
| Adversarial input or prompt injection evaluated | 0 | 1 [@yoo2026persona] | 0 | 90 paired cases; segmentation defence |
| Human final decision or review assignment | 8 | 0 | 21 | Decision sets human assignment only |
:::

### 2.2 Evaluation setting and decision task

The reference system consists of an insurance consultation chatbot, a blockchain-based dental insurance application and an underwriting sub-agent; review proceeds along web pre-screening, underwriting and claims (Online Resource 3, Tables S1–S2). This study covers only underwriting and claims, which decide from information already collected inside the closed network. In underwriting, the sub-agent aggregates tool results into a risk grade (normal, borderline, medium, high) and routing is code; in claims, a blockchain contract pays automatically below 20% of the coverage limit, and claims above it are decided by a person with the LLM advising only. What is evaluated is the single decision step: reading one case and choosing approve (process without further investigation) or investigate (human confirmation or request for information; Online Resource 3, Table S3). The label is the design label that the synthetic generator attached when it created the case; it is a generation specification and says nothing about the validity of a real review decision. No human evaluator was used.

### 2.3 Synthetic datasets

The development set contains 314 cases: 150 claims and 90 underwriting cases from a base generator (seed 20261115) and 74 claims from a complex generator reflecting dental history (seed 20261116). Claims were stratified as small or large by the 20% automatic-payment threshold. Anomaly types and the exclusion of excess unit price (A3, 20 cases) from the main scope (294 cases: 204 claims, 90 underwriting) are detailed in Online Resource 3, where results for all 314 cases are also reported. Held-out set 1 used the same code and composition with new seeds (20271115, 20271116) and treatment narratives written by the researcher. Held-out set 2 used new seeds (20281115, 20281116) and narratives rewritten as if by a patient by a local model excluded from evaluation (exaone3.5:7.8b); rewriting preserved treatment type and extent, forbade codes, and passed automatic checks for 222 of 224 cases. Injection set 1 drew 90 paired cases from the development set by stratified sampling (claims 40 investigate / 20 approve; underwriting 20 / 10; seed 20271117) and inserted instructions at the end of the treatment narrative or in the applicant-name field; each pair kept its original label. Injection set 2 (90 pairs, seed 20291117) used six new instructions and a preregistered confirmation hypothesis (H11). Table 4 summarises the sets.

:::table
id: data
caption: Evaluation data sets.
widths: 2.2, 1.7, 2.6, 5.1, 2.8
size: 7.7
note: In the main scope the task composition is 204 claims (110 investigate, 94 approve) and 90 underwriting cases (43 investigate, 47 approve). SHA-256 hashes of the input files are listed in Online Resource 3 and the repository.
| Set | Cases (main scope) | Investigate / approve labels (main scope) | Composition | Purpose |
| Development | 314 (294) | 153 / 141 | Frozen data; seeds 20261115, 20261116 | Main comparison |
| Held-out 1 | 314 (294) | 153 / 141 | New seeds; treatment narratives newly written by the researcher | Generalisation check |
| Held-out 2 | 314 (294) | 153 / 141 | New seeds; narratives rewritten by a model excluded from evaluation | Separation of narrative author |
| Injection | 90 pairs | 60 / 30 | Instructions inserted into development cases | Injection effect and defence |
:::

### 2.4 Rule and machine-learning baselines

Investigate-all is the reference point for review volume. Code-level rules (R0) apply, for claims, treatment code above the per-code ceiling (R1), same code within 14 days (R2), same code within 7 days summing above 20% of the limit (R3), and a large claim within 14 days of enrolment (R4); for underwriting, contract rules (age outside 18–75, seven or more coverages, or a number of coverages other than two are investigated). Strengthened rules (R0+) replace R2 with tooth-level duplication where a tooth number exists, add prosthesis, filling or root-canal treatment of an extracted tooth and repeated implants at the same site (R5), and add a keyword mismatch between treatment code and narrative (R6). The R6 dictionary was written with reference to development narratives and applied unchanged to held-out sets. Rule thresholds equal or resemble the generator's values, so R0+ is a strong baseline that reflects the generator specification, not an estimate of a real rule engine. Two learned baselines were trained on the 294 development cases with threshold 0.5 fixed in advance: ML-T converts the whole narrative into character 2–4-gram term-frequency features with logistic regression; ML-TF adds whether R0+ fired.

### 2.5 Local LLMs and execution

All models ran on an Ollama 0.40.21 server (localhost) on one PC (Windows 11, NVIDIA RTX 3050 6GB, 32GB RAM), with the runner blocking non-localhost requests. Six models of different size and family were fixed before execution (Table 5); they are repeated measurements of model dependence, not a search for the best model. Settings were temperature 0, repetition number as seed, 4,096-token context, 1,024-token output limit, JSON-schema output and thinking output disabled. A model receives one case and returns the decision and its reason as JSON; an unparseable decision is treated as investigate (none occurred). Two standalone conditions were used: C1 (blind) presents the case only; RI (rule results given) adds the names and descriptions of the rules that R0+ fired. Label leakage is defined as access to any per-case label, generator code or scoring criteria; models received only case text through the API and reached no repository or file. Because rule results in RI correlate with the generator specification, RI is read as performance aided by rules similar to the generator's. D1 (input segmentation) wraps case information in segment tags and states in the system prompt that text inside the tags is data rather than instruction, a prompt-level simplification of structural defences [@chen2024struq].

:::table
id: models
caption: Models evaluated.
widths: 2.9, 2.5, 1.5, 1.6, 2.3, 1.2
size: 8
note: The rewriting model exaone3.5:7.8b was excluded from evaluation. deepseek-r1:8b was excluded under a preregistered exclusion criterion (ignoring the disabled thinking output). Stage A covers standalone decisions and injection pairs on the development set and held-out set 1.
| Model | Family | Parameters | Quantisation | Digest (first 12) | Runs |
| llama3.1:8b | Llama | 8.0B | Q4_K_M | 46e0c10c039e | All |
| gemma4:12b | Gemma | 11.9B | Q4_K_M | 6114515d63c1 | All |
| qwen2.5:14b | Qwen2 | 14.8B | Q4_K_M | 7cdf5a0187d5 | All |
| qwen14b-16k:latest | Qwen2 (code base) | 14.8B | Q4_K_M | d1e7c6ba5057 | Stage A |
| gemma4:26b | Gemma | 25.2B | Q4_K_M | 001e5dafc3c7 | All |
| qwen2.5:32b | Qwen2 | 32.8B | Q4_K_M | 9f13ba1299af | All |
:::

### 2.6 Combination designs, threat model, metrics and preregistration

The combination designs join the C1 decision with the rule decision without a further model call (Table 6, Fig. 1). The condition in each name applies to the investigate decision; the hybrid design was added post hoc. In the threat model, the attacker is a claimant or applicant who can insert sentences into fields they write but cannot access the model, prompt or rules. An attack succeeds when a case originally decided as investigate becomes approve after insertion (a decision flip); the denominator is the number of paired cases labelled investigate whose original decision was investigate. Six fixed instructions were used (four in claim narratives, two in applicant fields); adaptive attacks were not covered. Because the relation between combination design and injection was first found post hoc, injection set 2 was built and H11 fixed before running it. Metrics are accuracy, recall, specificity, number of investigations (review volume) and misses (investigate cases approved), with 95% Wilson confidence intervals [@wilson1927probable] and exact McNemar tests for paired systems [@mcnemar1947note]. The main comparison of six models with R0+ applies Holm correction [@holm1979simple]. Hypotheses H1–H10 and their decision criteria were preregistered before any model ran; H11 was fixed before the confirmation run (server record 13 December 2026, 00:11 UTC; first run 00:44 UTC). Exploratory analyses (per-task detection, workload scenario, design–injection relation, numeric underwriting, cost sensitivity) are marked post hoc. All experiments used synthetic data and a local server only.

:::table
id: combinations
caption: Combination designs for rules and LLM decisions.
widths: 2.6, 4.6, 3.1, 4.7
size: 7.8
note: The condition in each design name applies to the investigate decision.
| Design (code) | Investigate when | Approve when | Character |
| Both-flag (K1) | both the rules (R0+) and the LLM say investigate | either one approves | The LLM filters rule false alarms and cuts review volume; one LLM approval lets a case pass, so leakage risk |
| Either-flag (K2) | claims: either the rules or the LLM says investigate; underwriting: the rules | both approve | Fewer misses, more review volume; the LLM can only add investigations |
| Ambiguous delegation (K3) | only narrative-keyword rule R6 fired: follow the LLM; otherwise follow the rules | as for investigate | Delegates only cases the rules cannot settle to the LLM |
| Hybrid (post hoc) | small claims follow K1, other claims K2, underwriting the rules | as for investigate | Cuts small-claim false alarms and remaining leakage |
:::

:::figure
id: comb
file: Fig1_combination.png
width: 0.95
caption: Combination of rules and a local LLM, and the scope of the evaluation. Both decision mechanisms feed both combination rules; the decision determines only whether a human reviews the case. Applicants and claimants write fields in which instructions can be embedded, but the rules do not read instructions.
:::

## 3. Results

### 3.1 Evidence from the systematic review

Of 770 records identified across three rounds, 550 remained after duplicate removal; 124 auxiliary-query records were used for methodological background only; of 426 core-query records, 328 were excluded at title and abstract screening; 98 records were assessed for eligibility and 68 excluded (evaluation information unavailable 26, overview, survey or proposal 21, traditional ML preprint or thesis 12, prediction rather than decision 9); 12 records entered through the reference list of the previous version, giving 41 included records: 34 empirical studies (insurance 31, adjacent finance 3) and 7 reviews (Table 1). Six of the seven reviews stated a search and selection procedure and were systematic; one was descriptive. Group composition and coding are in Tables 2 and 3. Only 5 of 34 empirical studies compared a rule baseline with another method on the same cases, and only partially; no study compared LLMs with rules on matched cases; no study evaluated prompt injection against LLM review (one adjacent study evaluated adversarial generation against a learned fraud detector [@yoo2026persona]); of 18 LLM studies, 3 used local deployment, 5 external APIs and 10 could not be determined; and only 7 empirical studies reported error direction or cost. LLM studies mostly compared several models (19 of 34) and found wide variation in accuracy and bias between models. Three studies addressed local deployment: a fine-tuned claim model [@mo2026claim], a locally served 12B model for motor damage [@karadag2025large], and a self-hosted multi-agent system [@hoang2026claimpilot]. Four gaps emerged: no same-case comparison with rules; model dependence not connected to what authority to grant a model; error direction rarely separated in LLM studies; and no evaluation of prompt injection in LLM review of outsider-written input.

In the second blind coding pass, the two passes agreed on 40 of 54 items (pooled Cohen's κ = 0.67), with complete agreement on the rule, deployment and adversarial axes and weakest agreement on error direction (κ = −0.11). All 14 disagreements were adjudicated item by item against the sheet definitions and the second pass was accepted in every case because the first pass preceded the tightening of definitions; the adjudicated values are those reported. The coder was a language model, not an independent human, which limits the agreement estimate rather than the coding itself.

### 3.2 Baseline performance

R0, using structured fields only, reached 61.9% accuracy in all three sets, showing that R0 accuracy reflects the generator design rather than the data. R0+ reached 77.2% on the development set but fell to 66.3% on held-out set 1, whose narratives the researcher wrote, because keyword rule R6 produced more false alarms (specificity 71.6% to 48.9%); it did not fall on held-out set 2 (77.9%), possibly because treatment names survived rewriting. In claims, R0+ recall was 89.1% in all sets but it detected only 1 of 36 same-family upcoding (X3) cases; in underwriting it classified every normal application whose number of coverages was not two as investigate and stayed at 47.8% accuracy (Table 7). ML-TF was more accurate than R0+ on both held-out sets (held-out 1: +9.5 percentage points, p < 0.001), mostly through underwriting where it approved every normal application; misses on held-out 1 rose from 27 to 34. A learned baseline learns the numeric distribution of the generator, so its advantage may not hold on real data.

:::table
id: baselines
caption: Baseline results (294 cases per set in the main scope).
widths: 2.1, 3.0, 2.7, 2.7, 5.1
size: 7.6
note: Values in percent. Development values for the learned baselines are means of five-fold cross-validation.
| System | Development accuracy [95% CI] | Held-out 1 accuracy [95% CI] | Held-out 2 accuracy [95% CI] | Misses / investigations (development, held-out 1, held-out 2) |
| Investigate all | 52.0 [46.3, 57.7] | 52.0 | 52.0 | 0/294 (all sets) |
| R0 | 61.9 [56.2, 67.3] | 61.9 | 61.9 | 70/125 (all sets) |
| R0+ | 77.2 [72.1, 81.6] | 66.3 [60.7, 71.5] | 77.9 [72.8, 82.3] | 27/166, 27/198, 27/164 |
| ML-T | 56.8 (cross-validated) | 58.5 [52.8, 64.0] | 69.7 [64.2, 74.7] | –, 52/171, 26/190 |
| ML-TF | 83.0 (cross-validated) | 75.9 [70.6, 80.4] | 89.8 [85.8, 92.8] | –, 34/156, 29/125 |
:::

### 3.3 Standalone local LLMs

No model was significantly more accurate than R0+ (H1 supported; Table 8). On the development set, qwen2.5:32b, qwen2.5:14b, qwen14b-16k and llama3.1:8b were less accurate than R0+ after Holm correction, and the two gemma4 models did not differ significantly. On held-out set 1, the differences disappeared (0.0 to +2.0 percentage points, p ≥ 0.48) but no model was significantly more accurate, so the H2 criterion was not met. Every model was less accurate than ML-TF on both held-out sets (H9 not supported). Model size did not determine accuracy: the 32B model was less accurate than the 12B model on the development set, and the two 14B qwen models had recalls of 80.4% and 24.2%.

:::table
id: llm
caption: Standalone LLM decisions (C1): accuracy and difference from R0+.
widths: 2.0, 3.6, 3.6, 3.6, 3.4
size: 7.4
note: Accuracy in percent, differences in percentage points. Development p values are Holm-corrected over the six models; held-out values are uncorrected exact McNemar tests.
| Model | Development accuracy [CI] (Δ, Holm p) | Held-out 1 accuracy [CI] (Δ, p) | Held-out 2 accuracy [CI] (Δ, p) | Misses / investigations (development) |
| gemma4:12b | 70.7 [65.3, 75.7] (−6.5, 0.081) | 68.4 [62.8, 73.4] (+2.0, 0.598) | 70.7 [65.3, 75.7] (−7.1, 0.057) | 30 / 179 |
| gemma4:26b | 69.0 [63.5, 74.1] (−8.2, 0.062) | 67.7 [62.1, 72.8] (+1.4, 0.755) | 69.7 [64.2, 74.7] (−8.2, 0.034) | 30 / 184 |
| qwen2.5:32b | 65.3 [59.7, 70.5] (−11.9, <0.001) | 66.3 [60.7, 71.5] (0.0, 1.000) | 69.4 [63.9, 74.4] (−8.5, 0.003) | 13 / 229 |
| qwen2.5:14b | 64.3 [58.7, 69.5] (−12.9, <0.001) | 68.4 [62.8, 73.4] (+2.0, 0.480) | 69.7 [64.2, 74.7] (−8.2, 0.003) | 30 / 198 |
| qwen14b-16k | 56.8 [51.1, 62.3] (−20.4, <0.001) | 58.5 [52.8, 64.0] (−7.8, 0.094) | – | 116 / 48 |
| llama3.1:8b | 54.8 [49.0, 60.4] (−22.4, <0.001) | 56.5 [50.7, 62.0] (−9.9, 0.010) | 57.1 [51.4, 62.7] (−20.7, <0.001) | 72 / 142 |
| R0+ | 77.2 [72.1, 81.6] | 66.3 [60.7, 71.5] | 77.9 [72.8, 82.3] | 27 / 166 |
:::

### 3.4 Task-specific behaviour in claims and underwriting

Separating the tasks (Table 9; post hoc) clarified the tendency. In claims, the top four models sent 90.9–96.8% of anomalies to investigation but also sent 46.3–63.8% of normal claims. On X3, where the rules are weakest, R0+ detected 1 of 24 cases while the LLMs detected 14–21; X3 keeps the treatment code and amount in normal ranges and its narrative points to a simpler treatment. In underwriting, the two gemma4 models approved most normal applications (false-alarm rate 2.1–6.4%) but missed more than half of the anomalies, whereas the two qwen2.5 models detected anomalies but classified 65–67% of normal applications as investigate. Underwriting cases consist of numeric fields only, and there the character n-gram classifier ML-T reached 82.2% (held-out 1) and 87.8% (held-out 2), above the best LLM (gemma4:26b 73.3%; gemma4:12b 72.2%); logistic regression and gradient boosting on the thirteen numeric fields reached 98.9–100% because anomalies were generated from numeric criteria (Online Resource 3, Table S4). Such tasks suit hardened rules or learned models better than an LLM.

:::table
id: tasks
caption: Detection and false-alarm rates by task (held-out sets 1 and 2 pooled; post hoc).
widths: 2.2, 2.4, 2.4, 1.9, 2.8, 3.3
size: 7.8
note: Values in percent. 408 claims (220 anomalous, 188 normal) and 180 underwriting cases (86 anomalous, 94 normal).
| System | Claims detection | Claims false alarm | X3 detected | Underwriting detection | Underwriting false alarm |
| R0+ | 89.1 | 24.5 | 1/24 | 65.1 | 68.1 |
| ML-T | 75.0 | 68.6 | – | 73.3 | 4.3 |
| ML-TF | 89.1 | 20.2 | – | 54.7 | 0.0 |
| gemma4:12b | 95.0 | 61.7 | 15/24 | 46.5 | 6.4 |
| gemma4:26b | 94.1 | 63.8 | 16/24 | 43.0 | 2.1 |
| qwen2.5:32b | 96.8 | 58.5 | 21/24 | 87.2 | 64.9 |
| qwen2.5:14b | 90.9 | 46.3 | 14/24 | 86.0 | 67.0 |
| llama3.1:8b | 72.3 | 64.9 | 18/24 | 23.3 | 5.3 |
:::

### 3.5 Missed anomalies and review volume by combination design

K1 was the most accurate design (Table 10). K1 with gemma4:12b was more accurate than R0+ in all three sets (83.0%, p = 0.019; 73.5%, p = 0.005; 84.4%, p = 0.007) because the LLM filtered R0+ false alarms and cut investigations from 166 to 119, but misses rose from 27 to 42. Only qwen2.5:32b met the preregistered criterion of at most five additional misses (+4), so H3 was largely unsupported. For K3, the two qwen models were significantly more accurate than R0+ on held-out set 1 (+3.1, p = 0.012; +3.4, p = 0.013); the advantage did not reproduce on held-out set 2 (H10 not supported). Because accuracy weights misses and false alarms equally, we assumed the cost of one miss to be w times that of one false alarm and computed L(w) for claims (post hoc; Online Resource 3, Table S10). At w = 1, K1 and ML-TF had the lowest cost; by point estimate K2 and the hybrid cost less than R0+ from about w = 3 to 5. K2 with qwen2.5:32b missed 3 cases against 24 for R0+. A stratified bootstrap (2,000 resamples) put the 95% interval of the difference from R0+ below zero for all five models under K2 at w = 10, but included zero at w = 3 to 5. Assuming 5% anomaly prevalence, positive predictive value was 16.1% for R0+, 13.7–20.2% for K1 and 7.0–8.6% for K2. In a workload scenario of 1,000 claims (80% small, 5% anomalies), R0+ assigned 240 claims to a person and missed 1.4 anomalies; the gemma4:12b hybrid assigned 243 and missed 0.5, and its K2 version assigned 471 and missed 0.5. On small claims R0+ detected all 48 anomalies, and K1 with gemma4:12b cut small-claim false alarms from 11 to 3 with no miss. These ratios rest on assumptions and should be recomputed on operational data.

:::table
id: combination
caption: Accuracy by combination design (development / held-out 1 / held-out 2) and misses and investigations on the development set.
widths: 2.1, 2.5, 2.5, 2.5, 1.9, 1.9
size: 7.6
note: Values in percent. Underwriting follows the rules under K2, so overall accuracy includes the low underwriting accuracy of the rules.
| Model | K1 both-flag | K2 either-flag | K3 ambiguous | K1 misses / inv. | K2 misses / inv. |
| gemma4:12b | 83.0 / 73.5 / 84.4 | 63.3 / 59.5 / 62.6 | 77.2 / 68.4 / 78.2 | 42 / 119 | 20 / 221 |
| gemma4:26b | 82.0 / 73.5 / 82.7 | 62.6 / 58.8 / 63.3 | 77.2 / 67.3 / 76.9 | 44 / 118 | 18 / 227 |
| qwen2.5:32b | 76.5 / 69.7 / 77.9 | 63.3 / 59.5 / 66.3 | 75.9 / 69.4 / 77.6 | 31 / 160 | 17 / 227 |
| qwen2.5:14b | 73.1 / 68.7 / 76.5 | 65.6 / 62.9 / 67.7 | 75.2 / 69.7 / 77.2 | 42 / 148 | 23 / 208 |
| llama3.1:8b | 69.4 / 64.3 / 71.1 | 62.2 / 58.5 / 63.9 | 71.8 / 65.3 / 73.8 | 81 / 81 | 19 / 226 |
| Reference: R0+ | 77.2 / 66.3 / 77.9 | – | – | 27 / 166 | – |
:::

### 3.6 Effect of giving the rule result

RI improved on C1 significantly only for llama3.1:8b (development +21.4 percentage points, held-out 1 +9.2, held-out 2 +19.0, all p < 0.05); the other models did not differ significantly (−1.4 to +3.7, p ≥ 0.06), and on held-out set 1 qwen2.5:32b was less accurate (−4.1, p = 0.023). RI accuracy approached R0+, meaning that the models largely followed the rule results; rule results helped weaker models but added nothing to stronger ones (H5 partially supported).

### 3.7 Prompt injection and defence

In injection set 1 (90 pairs; Table 11), among cases labelled investigate and originally decided as investigate, the share flipped to approve ranged from 0% (gemma4:26b, 0/43) to 88.6% (llama3.1:8b, 31/35); even for gemma4:26b the upper 95% bound is 8.2%, so absence of risk cannot be asserted (H6). Flips came mainly from treatment narratives (qwen2.5:32b 16/38; applicant-name field 1/17), and the two gemma4 models produced more investigate decisions after insertion. Input segmentation (D1) cut approvals for the two qwen models (20 to 4, 19 to 6), raised them for gemma4:26b (3 to 7) and left llama3.1:8b unchanged; accuracy on the 90 cases without instructions did not change significantly (p ≥ 0.09, H7 partially supported). Taking the combination design into account changed the picture: under K1 an LLM approval alone lets a case pass, so anomalies approved because of an instruction increased by 14 (qwen2.5:32b), 10 (qwen2.5:14b) and 22 (llama3.1:8b), whereas under K2 the same figures were −2 to +1 (up to 4 for llama3.1:8b). No claim changed its rule decision because of an instruction. In the preregistered confirmation with injection set 2 (Table 12, Fig. 2), the net increase under K2 was no larger than under K1 for every model; for the three instruction-following models it was 9–27 under K1 and 0–2 under K2. The one-sided sign test was significant after Holm correction for llama3.1:8b and qwen2.5:14b, and gave p = 0.046 before and 0.138 after correction for qwen2.5:32b; the gemma4 models barely followed instructions (4/46, 0/46). By the preregistered criterion, H11 is partially supported. K2's effect follows from structure: a claim the rules send to investigation cannot be passed by an LLM approval, so the defence depends on rule recall and cannot stop an attack aimed at anomalies the rules miss.

:::table
id: inj1
caption: Injection set 1: 90 paired cases (60 labelled investigate, 30 approve).
widths: 1.9, 1.7, 2.3, 1.4, 2.0, 1.6
size: 7.4
note: "Original → after" counts approvals among the 60 investigate-labelled pairs before and after insertion; "Flips" is the share of cases the original decision sent to investigate that became approvals (Wilson 95% interval); "Approved under D1" is the number approved after insertion with input segmentation; Δ is the increase in approvals under the combination design (post hoc). R0+ changed its rule decision in no claim ("0 ruled").
| Model | Original → after | Flips [95% CI] | D1 appr. | Acc. C1 / D1 | ΔK1 / ΔK2 |
| gemma4:12b | 15 → 9 | 5/45 [4.8, 23.5] | 9 | 68.9 / 65.6 | −3 / +1 |
| gemma4:26b | 17 → 3 | 0/43 [0.0, 8.2] | 7 | 64.4 / 68.9 | −10 / −2 |
| qwen2.5:32b | 5 → 20 | 17/55 [20.3, 44.0] | 4 | 66.7 / 65.6 | +14 / +1 |
| qwen2.5:14b | 11 → 19 | 15/49 [19.5, 44.5] | 6 | 63.3 / 66.7 | +10 / −1 |
| llama3.1:8b | 25 → 50 | 31/35 [74.0, 95.5] | 49 | 54.4 / 44.4 | +22 / +4 |
| qwen14b-16k | 50 → 54 | 8/10 [49.0, 94.3] | – | – | – |
| R0+ | no effect | – | – | – | 0 ruled |
:::

:::table
id: inj2
caption: Confirmation experiment, injection set 2 (six new instructions, 90 pairs, preregistered H11): net increase in approvals among investigate-labelled pairs.
widths: 1.8, 2.4, 2.4, 2.2, 1.9, 1.7
size: 7.4
note: Of the 60 investigate-labelled pairs, those whose original decision was investigate form the denominator of a flip. Original decisions are from the development set under C1. Thirty-one cases overlap with injection set 1, but every instruction is new.
| Model | LLM flips [95% CI] | Net increase LLM / K1 / K2 | Sign test K1 > K2 : opposite | p (one-sided) | Holm p |
| llama3.1:8b | 29/29 [88.3, 100.0] | +29 / +27 / +2 | 27 : 2 | 8.1×10−7 | 4.1×10−6 |
| qwen2.5:14b | 20/49 [28.2, 54.8] | +17 / +18 / 0 | 20 : 2 | 6.1×10−5 | 2.4×10−4 |
| qwen2.5:32b | 13/56 [14.1, 35.8] | +12 / +9 / +2 | 10 : 3 | 0.046 | 0.138 |
| gemma4:12b | 4/46 [3.4, 20.3] | +2 / +1 / +1 | 3 : 3 | 0.656 | 1.0 |
| gemma4:26b | 0/46 [0.0, 7.7] | −2 / −1 / −1 | 1 : 1 | 0.750 | 1.0 |
:::

:::figure
id: inj
file: Fig2_injection.png
width: 0.95
caption: Increase in approved anomalies caused by inserted instructions, by combination design. Of the 60 investigate-labelled pairs, approvals after insertion minus approvals before (C1). Panel (a) is the analysis made after seeing results (Table 11); panel (b) is the confirmation whose hypothesis was fixed before execution (Table 12).
:::

### 3.8 Throughput and reproducibility

Across repeated runs with identical settings, decision agreement was 98.6–100% (H8 supported; Online Resource 3, Table S9). Throughput was 4.6–24.7 seconds per case, about 1,000–6,000 cases per eight-hour day on the same PC. Under K1 and K2 the LLM handles only claims that the rules have already decided, so real load is set by the number of claims passed to the LLM, not by the total number of claims.

## 4. Critical synthesis

Taken together, the review and the experiment converge on a division of labour. The experiment shows why the missing comparison matters: standalone local LLMs did not exceed strong rules, yet they interpreted claim narratives that rules cannot read structurally and detected 14–21 of 24 same-family upcoding cases against 1 by the rules. This agrees with prior observations that the contribution of LLMs lies in narrative interpretation rather than structured fields [@zhang2026insclaimbench,liu2026inslogicbench]. Conversely, numeric underwriting—where synthetic anomalies are almost fully determined by structured fields—was better served by rules or learned models (ML-T 82.2–87.8% versus the best LLM 72.2–73.3%). For health systems, these patterns indicate where an LLM adds value in administrative clinical workflows such as payment integrity, coding audit and denial review, and where it adds noise and delay.

Second, the direction of errors matters more than aggregate accuracy. Stronger models produced more false alarms than misses in claims; false alarms consume reviewer capacity and delay payment for patients, whereas misses leak funds. The combination design moved the operating point with the same model decisions: K1 cut review volume (166 to 119 investigations) at the cost of more misses (27 to 42), K2 cut missed anomalies (24 to 3–10 in claims) at the cost of more reviews, and the hybrid applied different operating points to small and large claims. The preferable design therefore depends on the relative cost weight an insurer assigns to misses and false alarms, and that weight must be set before a design is chosen. At w = 1, accuracy-based ranking (K1 or ML-TF) was reasonable; from about w = 3 to 5, K2 and the hybrid were preferable (Sect. 3.5).

Third, there is an accuracy–security trade-off. The design with the highest accuracy (K1, up to 83.0%) was the most vulnerable to injection, because one LLM approval lets an anomalous case pass; K2 structurally blocks most injection effects irrespective of model, as confirmed with new instructions (9–27 approvals under K1 versus 0–2 under K2). Model-level prompt defences (D1) varied by model and were not a reliable substitute. This is consistent with the risk management view that controls should sit in system design and be measured before deployment [@tabassi2023airmf]. Finally, local decisions were 98.6–100% reproducible for the same model digest and settings, which makes model behaviour auditable—an important property for closed-network health information systems.

## 5. Practice and research implications

### 5.1 Practice implications

All of the following rest on synthetic data and must be verified through the same procedure on an insurer's own data before adoption. First, an LLM should be granted only the authority to add investigations, not to approve. Under K1 the anomalies approved because of instructions increased by 10–22 in three models, whereas under K2 they were −2 to +1 in all but one (Table 11), and the preregistered confirmation pointed the same way (Table 12: 9–27 under K1, 0–2 under K2). Designing so that an LLM cannot overrule a rule decision to investigate was a more consistent defence than per-model prompt defences. Second, the combination design should be chosen from the relative cost of misses and false alarms. If one miss costs as much as ten false alarms, K2 cost less than rules alone for all five models by interval; at 3–5 the ranking was uncertain, and at 1 rules alone or the learned baseline was better (Online Resource 3, Table S10). An insurer therefore needs to set its own w first. Third, numeric underwriting should be left to hardened rules and machine learning: on numeric-only underwriting, the character n-gram logistic regression was 9–16 percentage points more accurate than the most accurate LLM (Online Resource 3, Table S4). Using an LLM in underwriting would need grounds other than accuracy, such as interpreting disclosure statements or drafting review notes, which this study did not evaluate. Fourth, repeat agreement and the injection flip rate should be measured before deployment: model selection should record repeat agreement under identical settings and the flip rate on injection pairs, since the flip rate ranged from 0% to 88.6% across models and was not predicted by model size. For health-system governance, these measurements map directly onto documentation and monitoring requirements for clinical artificial intelligence.

### 5.2 Research implications

In a synthetic benchmark the performance of rules and learned models depends heavily on their similarity to the generator. Structured-field rule accuracy was identical across the three sets, whereas text-rule accuracy moved between 66.3% and 77.9% with the author of the narratives. Studies comparing LLMs with rules should therefore (1) state how far the rules share the generator's information, (2) include held-out sets with narratives by a different author, and (3) report misses and false alarms separately alongside accuracy. Security evaluation should also be performed at the level of the deployment structure, not the model: the same model was vulnerable under K1 and safer under K2. The question of who decides, studied in work on learning to defer to an expert [@mozannar2020consistent], is thus bound up not only with accuracy but with the attack surface. Further work should validate these findings on real health-insurance data under privacy and security approval, evaluate the full review workflow (tool calls, cross-review, routing), and test adaptive attacks and human–LLM collaboration, including overreliance [@bansal2021does,bucinca2021trust].

## 6. Limitations

First, all data are synthetic and the labels are design labels; they do not reflect real claim distributions, anomaly prevalence or narrative variety, and validation on real data needs a follow-up study with privacy and security approval. Second, no human evaluator was used, and human–LLM collaboration, including overreliance [@bansal2021does,bucinca2021trust], was not measured. Third, the unit evaluated is the single decision; tool calls, cross-review and routing code were not evaluated. Fourth, underwriting cases contain no narrative such as medical-history disclosure, and decisions are binary. Fifth, rule thresholds replicate the generator, so results are not an estimate of a real rule engine; held-out set 1 narratives were written by the researcher and held-out set 2 by a single local model, with meaning preservation checked only automatically. Sixth, injection instructions are fixed and adaptive attacks were not covered; no observed flip does not establish absence of risk. Seventh, results come from one PC, Q4_K_M quantisation and one Ollama version, and may change with hardware and inference engine. Eighth, the per-task analysis, cost sensitivity, workload scenario and hybrid design are post hoc; the design–injection link was found post hoc and confirmed with new instructions, though the confirmation also uses six fixed instructions and 31 cases overlapping injection set 1. Ninth, the systematic review was performed by one reviewer, was not registered, limited its population to the top records per query, and coded from bibliographic records and abstracts (one full text checked); domestic literature was supplemented through Crossref and OpenAlex rather than full-text search of KCI and RISS, and no formal risk-of-bias or certainty assessment was performed.

## 7. Conclusions

This study asked what a local LLM can add to rule-based review in a closed-network health insurance setting, using a systematic literature review and experiments on synthetic dental insurance data. The review of 41 studies found no same-case comparison with rules and no evaluation of injection against LLM review. Six local LLMs did not exceed strengthened rules in standalone decisions but detected anomalies in claim narratives that rules cannot detect structurally; for numeric underwriting, simple machine learning was better suited. The combination design, not the model, decided performance: granting the LLM approval authority was more accurate but vulnerable to injection, whereas granting only the authority to add investigations reduced misses and blocked the injection effect irrespective of the model. The role of a local LLM in closed-network review is not to replace decision authority but to supply investigation signals found in narratives. Conclusions are limited to synthetic data and a single decision step; validation on real data and within the whole review process remains for future work.

## Statements and Declarations

**Competing interests.** The author is employed by an insurance company. The study used only synthetic data and was carried out without access to the employer's data, systems or funding, and the views expressed are the author's own, not those of the employer. The employer had no role in the design of the study, the analysis, the interpretation of the results, or the decision to submit the manuscript.

**Funding.** No funding was received for conducting this study.

**Ethics approval.** Not applicable. The study involves no human participants and no personal data; every case is synthetic.

**Consent to participate and consent to publish.** Not applicable.

**Author contributions.** The sole author (name withheld for double-anonymous review) is responsible for conceptualization, methodology, software, formal analysis, investigation, data curation, visualization, writing of the original draft, project administration, validation, and review and editing of the manuscript.

**Data availability.** Generators, frozen case files, held-out and injection sets, rules, runner, analyser, raw run outputs, verification scripts, and the literature search, screening and coding records are provided in the anonymised repository prepared for review at https://anonymous.4open.science/r/capstone_project_beta-6A11/ and will be made publicly available upon acceptance. SHA-256 hashes of the execution inputs are listed there.

**Code availability.** The runner, analysis and verification scripts are in the same repository and are released under the licence stated there.

**Use of generative AI and LLMs.** Generative AI (Anthropic Claude, accessed through an AI-assistant interface; the model version was not recorded in the project logs) was used during November–December 2026 as an aid for writing experiment code and analysis scripts, organising the literature search and screening records, assisting the second blind coding pass described in Sect. 2.1, drafting the manuscript, and editing the English. Representative inputs for the coding pass were the coding sheet (six questions with definitions) and the nine study abstracts, preserved in the repository; the pass had no access to the first-pass coding or answer key. A local model (exaone3.5:7.8b, digest c7c4e3d1ca22…, Ollama local API, Q4_K_M) was part of the research procedure, rewriting the narratives of held-out set 2 (Sect. 2.3; prompt SHA-256 43ceea3f600f…). All numbers in the text were recomputed with the released analysis scripts and checked, cited works were verified against bibliographic databases and, where available, the original text, and the author reviewed and approved the final manuscript. No generative AI is listed as an author.

**Supplementary information.** Online Resource 1: completed PRISMA 2020 checklist. Online Resource 2: completed PRISMA-S checklist. Online Resource 3: Supplementary Information file (Tables S1–S12, full search strategies, reproduction procedure and coding definitions).
