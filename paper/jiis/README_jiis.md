# V_IT_03 — JIIS (Springer) submission package

LaTeX submission of the manuscript *"What Do Local LLMs Add to Rules in Closed-Network Insurance Review? A Systematic Literature Review and a Synthetic Dental Insurance Evaluation Separating Underwriting and Claims"* to the **Journal of Intelligent Information Systems** (Springer, SCIE, subscription model).

## Files (flat structure, no sub-folders)

| File | Role | For reviewers? |
|---|---|---|
| `manuscript_jiis.tex` | Anonymised main manuscript | yes (review copy) |
| `SI_V_IT_03.tex` | Anonymised Supplementary Information (Tables S1–S10, reproduction procedure, coding definitions) | yes (review copy) |
| `title_page.tex` | Title page: author, affiliation, e-mail, ORCID, acknowledgements, full Statements and Declarations, repository name | **no** — editor only |
| `references.bib` | 57 references (53 cited works plus 4 Korean regulatory documents) | yes |
| `sn-jnl.cls`, `sn-basic.bst` | Springer Nature LaTeX class and numbered reference style | build files |
| `Fig1_combination.png`, `Fig2_injection.png` | Figures 1 and 2 | yes |
| `make_figures.py` | Reproducible figure code (matplotlib, English labels) | optional |
| `cover_letter_jiis.md` | Cover letter to the Editor-in-Chief (the .docx is in `documents/jiis-upload-20261217/`) | editor |

Compiled PDFs (`manuscript_jiis.pdf`, `SI_V_IT_03.pdf`, `title_page.pdf`) are kept in this folder for checking; only the sources are uploaded to Editorial Manager.

## Build

    pdflatex manuscript_jiis && bibtex manuscript_jiis && pdflatex manuscript_jiis && pdflatex manuscript_jiis

or, on Overleaf, upload the ZIP and let the default compiler run (class option `pdflatex` is set). `sn-jnl.cls` (v0.1, 2019/11/18) and `sn-basic.bst` come from the Springer Nature LaTeX authoring template; the journal's own package URL (`LaTeX_DL_468198_220518.zip`) returned HTTP 404 on 2026-12-17, so the current Springer Nature template files were used instead. The class requires `manyfoot` and `xcolor` to be loaded, which both documents do.

## Length

25 pages in total for the review copy (title block, abstract, body, 12 tables, 2 figures, references), within the journal's 25-page limit. The Supplementary Information is a separate file (7 pages) and is not counted.

## Anonymisation (double-anonymous review)

`manuscript_jiis.tex` and `SI_V_IT_03.tex` contain no author name, affiliation, e-mail address, ORCID, GitHub handle or identifiable repository URL. The author block reads "Anonymous Author(s)", the affiliation "Affiliation withheld for double-anonymous review", the acknowledgements "Withheld for double-anonymous review", and the data-availability statement and the SI give the anonymised review repository at `https://anonymous.4open.science/r/capstone_project_beta-0BF7/`, which carries no account handle. `title_page.tex` carries all identifying information and is uploaded separately as the title page.

The repository is named in `title_page.tex` by its project name only (`capstone_project_beta`), without the owner account handle or a URL, so that no account name (and nothing derived from one) appears anywhere in the package. The affiliation everywhere in the package is `Independent Researcher, Seoul, Republic of Korea`.

## Verification

`python3 validate_jiis_manuscript.py` (in this folder) checks the abstract word count (150–250), the number of keywords (4–6), that every `\cite` key exists in `references.bib` and every bib entry is cited, brace and environment balance, and the absence of identifying strings in the review copies.
