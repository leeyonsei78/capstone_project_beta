# What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims

**Title Page.** Journal of Medical Systems — contains author identity; not part of the anonymous manuscript.


**Article type:** Review (systematic review with a primary comparative evaluation)

**Suggested section:** Implementation Science and Operations Management

**Author.** Jongjae Lee, Independent Researcher, Seoul, Republic of Korea

**Corresponding author.** Jongjae Lee, Independent Researcher, Seoul, Republic of Korea. E-mail: privat@naver.com. ORCID: 0009-0001-2693-1482

**ORCID.** 0009-0001-2693-1482

**Affiliations.** Independent Researcher, Seoul, Republic of Korea (sole author; no institutional affiliation).

**Acknowledgements.** None.

**Keywords.** Local large language models; Closed-network deployment; Health insurance review; Systematic literature review; Prompt injection; Synthetic benchmark

## Statements and Declarations

**Competing interests.** The author is employed by an insurance company. The study used only synthetic data and was carried out without access to the employer's data, systems or funding, and the views expressed are the author's own, not those of the employer. The employer had no role in the design of the study, the analysis, the interpretation of the results, or the decision to submit the manuscript.

**Funding.** No funding was received for conducting this study.

**Ethics approval.** Not applicable. The study involves no human participants and no personal data; every case is synthetic. No institutional review board approval was required.

**Consent to participate.** Not applicable.

**Consent for publication.** Not applicable.

**Author contributions (CRediT).** Jongjae Lee (sole author): Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Visualization, Writing — original draft, Project administration, Validation, Writing — review and editing. The author performed the literature search, screening, coding, experiments, analysis and drafting, and approved the final manuscript.

**Data availability.** Generators, frozen case files, held-out and injection sets, rule sets, runner, analyser, raw run outputs, verification scripts, and the literature search, screening and coding records are held in the project repository `capstone_project_beta` (paths under `paper/eval/review/it01/`, `paper/eval/review/results/` and `paper/joms/`). The repository address is withheld here so that no account name appears in the anonymous review files; an anonymised copy prepared for review is at https://anonymous.4open.science/r/capstone_project_beta-6A11/, and the repository will be made publicly available upon acceptance. SHA-256 hashes of the execution inputs are listed in the repository (`inputs_manifest.json`).

**Code availability.** The generator, rule set, runner, analysis and verification scripts are in the same repository (see Data availability) and are released under the licence stated there. The completed PRISMA 2020 and PRISMA-S checklists are Online Resources 1 and 2; the Supplementary Information is Online Resource 3.

**Use of generative AI and LLMs.** Generative AI (Anthropic Claude, accessed through an AI-assistant interface; the model version was not recorded in the project logs) was used during November–December 2026 as an aid for writing experiment code and analysis scripts, organising the literature search and screening records, assisting the second blind coding pass described in Sect. 2.1 of the manuscript, drafting the manuscript, and editing the English. Representative inputs for the coding pass were the coding sheet (six questions with definitions) and the nine study abstracts, preserved in the repository; the pass had no access to the first-pass coding or answer key. A local model (exaone3.5:7.8b, digest c7c4e3d1ca22…, Ollama local API, Q4_K_M) was part of the research procedure, rewriting the narratives of held-out set 2 (Sect. 2.3 of the manuscript; prompt SHA-256 43ceea3f600f…). All numbers in the text were recomputed with the released analysis scripts and checked, cited works were verified against bibliographic databases and, where available, the original text, and the author reviewed and approved the final manuscript. No generative AI is listed as an author.

## Abstract

**Background.** Health insurers' underwriting and claims review handle sensitive personal and health data, making open-weight large language models (LLMs) on internal networks the realistic option; evidence on what they add to rules is lacking.

**Objective.** To synthesise research on insurance review automation and evaluate how local LLMs should combine with rules in closed-network health insurance review.

**Methods.** Systematic review with PRISMA 2020 and PRISMA-S (41 studies; Crossref, arXiv, OpenAlex; December 2026; search strategies in Online Resource 3). Synthetic dental insurance cases with design-defined labels (main scope n = 294) formed a development and two held-out sets differing only in narratives. Six local LLMs were compared with strengthened rules and machine-learning baselines under preregistered hypotheses, with 90 paired prompt-injection cases and a confirmation.

**Results.** No study compared LLMs with a rule baseline on identical cases or tested prompt injection against LLM review. No LLM alone exceeded the rules. In claims, LLMs detected 14–21 of 24 same-family upcoding cases that rules missed (1) but sent 46–65% of normal claims to investigation; for numeric-only underwriting, a character n-gram classifier outperformed the LLMs. Combination mattered more than the model: investigating only when both flag raised accuracy to 83.0% but was vulnerable to injection; investigating when either flag cut missed anomalies from 24 to 3–10 and reduced injection-driven approvals to 0–2 versus 9–27 in confirmation.

**Conclusions.** Local LLMs should be given authority to add investigations, not to approve; structured fields should be left to rules and machine learning.

*This title page contains author identity and is not part of the anonymous manuscript file submitted for review.*
