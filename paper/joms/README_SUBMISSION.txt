V_IT_03 -- Journal of Medical Systems (Springer Nature)
Submission package, 23 December 2026
Branch: paper/jmedsys-submission
======================================================================

Article type: Review (main text <= 5,500 words; structured abstract <= 250 words)
Suggested section: Implementation Science and Operations Management
Peer review: double-anonymous

UPLOAD AS "MANUSCRIPT" (review copy, anonymised):
  manuscript_joms.docx     anonymised main manuscript (12 tables, 2 figures,
                           59 numbered references in order of citation)
  manuscript_joms.pdf      same, for checking (14 pages)
  Main text 4,895 words; 5,001 with headings; 5,426 including Statements
  and Declarations. Abstract 243 words (structured). No author identity.

UPLOAD AS "TITLE PAGE" (NOT for reviewers -- contains author identity):
  title_page_joms.docx / .pdf
  Title, Jongjae Lee, Independent Researcher, Seoul, Republic of Korea,
  privat@naver.com, ORCID 0009-0001-2693-1482, keywords, Statements and
  Declarations, abstract.

UPLOAD AS "ONLINE RESOURCE 1" (Supplementary Information):
  PRISMA_2020_checklist_JOMS.docx / .pdf   completed PRISMA 2020 checklist

UPLOAD AS "ONLINE RESOURCE 2" (Supplementary Information):
  PRISMA_S_checklist_JOMS.docx / .pdf      completed PRISMA-S checklist

UPLOAD AS "ONLINE RESOURCE 3" (Supplementary Information):
  SI_JOMS.docx / .pdf
  Tables S1-S12, reproduction procedure, coding definitions, full search
  strategies (41 queries, field tags, filters, exact dates, complete
  request URLs).

COVER LETTER:
  cover_letter_joms.docx / .pdf / .md

FIGURES (only if the portal asks separately; also embedded in the manuscript):
  Fig1_combination.png
  Fig2_injection.png

Build: python3 gen_search_appendix.py && python3 joms_build.py
Check: python3 validate_joms_manuscript.py   (writes VALIDATION.txt)

NOT submitted yet: the portal submission and password entry are done by the author.
