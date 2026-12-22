# Cover Letter

23 December 2026

The Editor-in-Chief

Dr. Allan F. Simpao, MD, MBI

Journal of Medical Systems (Springer Nature)

Dear Editor-in-Chief,

I am pleased to submit the manuscript entitled

**"What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims"**

for consideration as a **Review** article in the Journal of Medical Systems. I suggest the section **Implementation Science and Operations Management**, as the work concerns the deployment, workflow and operational performance of AI decision support in health-insurance review; the editors may of course reassign it if another section fits better.

**What the manuscript reports.** Health insurers' underwriting and claims review processes sensitive personal credit and health data, so open-weight large language models (LLMs) running inside a closed network are the realistic deployment option. The manuscript first reports a systematic review, conducted in line with PRISMA 2020 and PRISMA-S, of 41 studies on insurance review automation; the completed checklists and copy-paste executable search strategies are provided as Online Resources 1–3. The review found that no study had compared LLMs with a rule baseline on identical cases and none had evaluated prompt injection against LLM review. The manuscript then reports a comparative evaluation on synthetic dental insurance cases with design-defined labels (main scope n = 294), with a development set and two held-out sets that change only the narratives, in which six local LLMs running on a single consumer PC were compared with strengthened rules and machine-learning baselines under hypotheses fixed before execution.

**Main findings.** No LLM alone exceeded the strengthened rules, but in claims the models detected 14–21 of 24 same-family upcoding cases that the rules cannot detect structurally (rules: 1); for numeric-only underwriting, a simple character n-gram classifier was more accurate than every LLM. The way rules and the LLM were combined mattered more than the model. Investigating only when both flagged a case gave the highest accuracy (up to 83.0%) but was vulnerable to injected instructions, whereas investigating when either flagged cut missed anomalies from 24 to 3–10 and structurally blocked most of the injection effect regardless of model; a preregistered confirmation with six new instructions reproduced the pattern. The manuscript closes with a deployable design principle—an LLM should be granted the authority to add investigations, not to approve—and with the error-cost conditions under which each design is preferable.

**Why the Journal of Medical Systems.** The work addresses how a clinical/health-insurance information system should be designed, evaluated and governed when generative AI is placed inside a closed-network review workflow. It speaks to the journal's interests in clinical decision support, accountable operation and safety of clinical AI, data quality and reproducible evaluation: it reports data provenance and label definitions, train/validation/test separation, baseline comparators, a reproducibility plan, the operational trade-off between reviewer workload and payment delay, and the security governance of LLM authority. All artefacts (preregistered hypotheses, frozen case files, input hashes, model digests, raw run outputs and verification scripts) are released so that other institutions can repeat the procedure with their own models and rules.

**Prior submission and originality.** The manuscript is original, has not been published previously, and is not under consideration by any other journal. It was previously submitted to the Journal of Intelligent Information Systems (Springer Nature; Submission ID 4a2f79be-1b0e-4dce-a515-1f09436c8127) and was declined by the editor on 22 December 2026 on scope grounds, with the recommendation to target a journal focusing on AI/healthcare. No peer review reports were issued, and no preprint has been posted. The manuscript has been revised for this journal: the main text was shortened to the Review limit, the structure was reorganised along the Review template (rationale and question; methods; results; critical synthesis; practice and research implications; limitations), the framing was aligned to health-system informatics and clinical AI governance, and the PRISMA 2020 and PRISMA-S checklists and executable search strategies were added.

**Declarations.**
- I am the sole author and I approve the submitted version. The author is an Independent Researcher (Jongjae Lee, ORCID 0009-0001-2693-1482).
- The study used only synthetic data; it involved no human participants and no personal data, so ethics approval and consent were not required.
- The author is employed by an insurance company. The study was conducted without access to the employer's data, systems or funding, and the views expressed are the author's own. This is stated in the Competing interests section.
- No funding was received for this study.
- Generative AI was used as an aid for coding, analysis scripts and English editing, and a local model formed part of the research procedure (rewriting the narratives of one held-out set). Tool, access, representative inputs and verification procedures are declared in the Statements and Declarations.
- Data and code availability: the artefacts are held in a project repository; an anonymised copy is provided for review, and the repository will be made public upon acceptance.

**Double-anonymous review and files.** The journal uses double-anonymous peer review, and the submission has been prepared accordingly. The manuscript file (`manuscript_joms.docx` / `.pdf`) contains no author name, affiliation, e-mail address, ORCID, repository URL or other identifying information; the author appears as "Anonymous Author(s)" with the affiliation withheld, and the data-availability statement refers to an anonymised repository. All identifying material is provided in the separate title page (`title_page_joms.docx` / `.pdf`). The submission comprises: the anonymised main manuscript (12 tables, 2 figures, 59 references; main text 4,895 words, or 5,001 words including section headings and 5,426 words including Statements and Declarations, within the 5,500-word Review limit; structured abstract 243 words); the title page; Online Resource 1 (PRISMA 2020 checklist); Online Resource 2 (PRISMA-S checklist); and Online Resource 3 (Supplementary Information, including Tables S1–S12 and the full search strategies).

Thank you for considering this manuscript. I look forward to hearing from you.

Yours sincerely,

Jongjae Lee
Independent Researcher, Seoul, Republic of Korea
E-mail: privat@naver.com
ORCID: 0009-0001-2693-1482
