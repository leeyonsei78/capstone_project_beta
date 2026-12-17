17 December 2026

The Editor-in-Chief
Journal of Intelligent Information Systems (Springer)

Dear Editor-in-Chief,

I am pleased to submit the original research article entitled

  "What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims"

for consideration for publication in the Journal of Intelligent Information Systems.

**What the paper reports.** Insurers that keep their review work inside a closed network can realistically adopt only open-weight language models that run on their own hardware. The paper asks what such a model actually adds to an existing rule engine. It first reports a PRISMA 2020 review of 41 studies on insurance review automation, which shows that no study has compared LLMs with a rule baseline on identical cases and none has evaluated prompt injection against LLM review. It then reports an experiment on synthetic dental insurance cases with labels fixed at design time, in which six local LLMs run on a single consumer PC and are compared with strengthened rule and machine-learning baselines on the same cases, on a development set and on two held-out sets that change only the narratives, under hypotheses fixed before execution.

**Main findings.** No LLM alone exceeded the strengthened rules, but in claims the models detected 14–21 of 24 same-family upcoding cases that the rules cannot detect structurally; for underwriting with numeric fields only, a simple text classifier was more accurate than every LLM. What determined performance was the way the two mechanisms were combined rather than the model. The design with the highest accuracy — investigating only when both the rules and the model flag a case — was also the most vulnerable to injected instructions, whereas investigating when either flags a case reduced missed anomalies from 24 to 3–10 and blocked most of the injection effect irrespective of the model. A preregistered confirmation with six new instructions reproduced that pattern. The paper closes with a design principle for deployment (an LLM should be granted the authority to add investigations, not to approve) and with the error-cost conditions under which each combination design is preferable.

**Why the journal.** The work combines an information-retrieval-style systematic review with a reproducible evaluation of local model deployment, task decomposition between rules, learned baselines and language models, and an adversarial evaluation of an LLM-based decision system. These are central concerns of the Journal of Intelligent Information Systems, and the released artefacts (generators, frozen case files, run outputs, verification scripts) let other groups repeat the procedure with their own models.

**Declarations.**
- The manuscript is original, has not been published previously, and is not under consideration elsewhere. It will not be submitted elsewhere while under review by this journal.
- I am the sole author and I approve the submitted version.
- The study used only synthetic data; it involved no human participants and no personal data, so ethics approval and consent were not required.
- The author is employed by an insurance company. The study was conducted without access to the employer's data, systems or funding, and the views expressed are the author's own. This is stated in the Competing interests section.
- No funding was received for this study.
- Generative AI was used as an aid for coding, analysis scripts and English editing, and a local model formed part of the research procedure (rewriting the narratives of one held-out set). All reported numbers were recomputed with the released scripts. This is declared in the manuscript.
- Data and code availability: the artefacts are held in a project repository, an anonymised copy is provided for review, and the repository will be made public upon acceptance.

**Compliance with double-anonymous review.** The journal uses double-anonymous peer review, and the submission has been prepared accordingly. The uploaded manuscript file (`manuscript_jiis.tex` / `.pdf`) and the Supplementary Information (`SI_V_IT_03.tex` / `.pdf`) contain no author names, affiliations, e-mail addresses, ORCID identifiers, repository URLs or other identifying information; the author block reads "Anonymous Author(s)" with the affiliation withheld, and the data-availability statement refers to an anonymised repository. All identifying material — author name, affiliation, e-mail, ORCID, acknowledgements and the full statements and declarations — is provided in the separate title page file (`title_page.tex` / `.pdf`), which is not part of the review copy.

The submission consists of a flat LaTeX package (main manuscript, bibliography, class and style files, two figures) plus the separate Supplementary Information and the title page, as required by the journal's LaTeX-only submission format. The manuscript, including references, tables and figures, is 25 pages, within the journal's limit.

Thank you for considering this manuscript. I look forward to hearing from you.

Yours sincerely,

Jongjae Lee
Independent Researcher, Seoul, Republic of Korea
E-mail: privat@naver.com
ORCID: 0009-0001-2693-1482
