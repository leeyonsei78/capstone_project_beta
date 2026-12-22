# V_IT_03 — Journal of Medical Systems (Springer Nature) submission package

Branch: `paper/jmedsys-submission` (created from `paper/it03-jiis-en`, commit `c7fb719`, the latest V_IT_03 manuscript; `main` untouched).

Manuscript: **What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims**

Article type: **Review** (JOMS limit: main text ≤ 5,500 words; structured abstract ≤ 250 words; figures/tables/references not capped)
Suggested section: **Implementation Science and Operations Management**
Editor-in-Chief: Allan F. Simpao, MD, MBI
Peer review: double-anonymous (manuscript anonymised; separate title page)

## Files

| File | Role | Upload slot |
|---|---|---|
| `manuscript_joms.docx` | Anonymised main manuscript (Word source: 12 tables, 2 figures, numbered references [1]–[59] with DOIs) | Manuscript |
| `manuscript_joms.pdf` | Same manuscript as PDF for checking | (optional) Manuscript PDF |
| `title_page_joms.md/.docx/.pdf` | Title page: author, affiliation, e-mail, ORCID, keywords, full Statements and Declarations, abstract | Title Page (NOT for reviewers) |
| `PRISMA_2020_checklist_JOMS.docx/.pdf` | Completed PRISMA 2020 checklist incl. deviations | Online Resource 1 (Supplementary Information) |
| `PRISMA_S_checklist_JOMS.docx/.pdf` | Completed PRISMA-S checklist (16 items) | Online Resource 2 |
| `SI_JOMS.docx/.pdf` | Supplementary Information: Tables S1–S12, reproduction procedure, coding definitions, full search strategies (41 queries + executable URLs) | Online Resource 3 |
| `cover_letter_joms.md/.docx/.pdf` | Cover letter to the Editor-in-Chief | Cover letter / paste in portal |
| `Fig1_combination.png`, `Fig2_injection.png` | Figures (also embedded in the manuscript) | Figures (if the portal asks separately) |
| `references_joms.json` | Formatted reference strings keyed by citation key (used by the builder) | build source |
| `manuscript_joms.md`, `title_page_joms.md`, `SI_JOMS.md`, `PRISMA_*_checklist_JOMS.md`, `cover_letter_joms.md` | Markdown sources | build source |
| `joms_build.py` | Builds every DOCX + PDF from the Markdown sources | build tool |
| `gen_search_appendix.py`, `search_appendix.md` | Generates the search-strategy appendix (S12) from the frozen search records | build tool |
| `validate_joms_manuscript.py`, `VALIDATION.txt` | Validation of word limits, abstract, citations, tables, anonymity, artefacts and table-number consistency against the JIIS source | check |
| `SUBMISSION_STATUS.md` | Status and submission history of this manuscript | record |

## Build

    cd paper/joms
    python3 gen_search_appendix.py
    python3 joms_build.py
    python3 validate_joms_manuscript.py

(`joms_build.py` needs `python-docx`, `reportlab`, `pymupdf`; Liberation Serif and WenQuanYi Zen Hei fonts are used for PDF text and the Korean query strings.)

## What changed from the JIIS version (paper/it03-jiis-en)

- **Length**: main text cut from 6,680 to 4,895 words (5,001 with headings; 5,426 even including Statements and Declarations) to meet the JOMS Review limit of 5,500 words (abstract, references, tables and figure captions excluded). All 12 tables, 2 figures and every key statistic are retained; table numbers match the JIIS source token for token (checked by `validate_joms_manuscript.py`).
- **Structure** reorganised to the JOMS Review template: Abstract; 1 Introduction: rationale and question (RQ1–RQ4); 2 Methods; 3 Results; 4 Critical Synthesis; 5 Practice and research implications; 6 Limitations; 7 Conclusions; Statements and Declarations.
- **Abstract** rewritten as a structured abstract (Background, Objective, Methods, Results, Conclusions; 243 words, ≤ 250).
- **Health-systems / clinical informatics framing** added in the Introduction, Critical synthesis and Implications (decision support, payment integrity, reviewer workload, patient payment delay, governance/auditability of clinical AI).
- **JOMS Review requirements added**: PRISMA 2020 + PRISMA-S citations in Methods; completed checklists as Online Resources 1–2; fully reproducible copy-paste search strategies (all 41 queries, field tags, filters, exact dates 6 and 13 December 2026, complete request URLs) in Online Resource 3 (S12, Tables S11–S12); narrative synthesis cited to SWiM (Campbell et al. 2020); PRISMA-S cited (Rethlefsen et al. 2021).
- **Declarations** expanded to the JOMS list: Competing interests, Funding, Ethics approval, Consent to participate, Consent to publish, Author contributions (CRediT), Data availability, Code availability, AI use disclosure (tool, access, period, representative inputs, settings, human verification), Supplementary information.
- **References** renumbered in order of first appearance as JOMS requires ([1]–[59], 57 from the JIIS list plus PRISMA-S and SWiM); all 59 cited; DOI links included; JIIS alphabetical numbering (sn-basic) replaced.
- **Values retained exactly** — no data or numbers were created or altered. Table 12 keeps the scientific-notation p values (8.1×10⁻⁷ etc.).

## Checks before the actual portal submission (not done here)

1. Open the anonymised repository link (`https://anonymous.4open.science/r/capstone_project_beta-6A11/`) in a browser and confirm it is still live for the JOMS review and holds the artefacts cited in the Data availability statement; refresh the snapshot if it has expired or needs the JOMS files.
2. Optionally confirm the journal's current submission form still lists **Review** with the 5,500-word / 250-word-abstract limits and that Online Resource slots exist for the two checklists and the SI.
3. Confirm the cover letter date and the statement that no preprint exists.
4. Enter author details (Jongjae Lee, Independent Researcher, Seoul, Republic of Korea, privat@naver.com, ORCID 0009-0001-2693-1482), article type Review, section choice, keywords (6) and the structured abstract (copy from `manuscript_joms.md` or `title_page_joms.md`).
5. Complete the portal declarations (competing interests, funding, ethics, consent, data availability, AI disclosure) and any suggested-reviewer fields.
6. Confirm the anonymised files contain no identity (already checked by `validate_joms_manuscript.py`) and that the title page is uploaded separately, not as part of the manuscript.
7. Final **Submit** and password entry is done by the user (Jongjae Lee).
