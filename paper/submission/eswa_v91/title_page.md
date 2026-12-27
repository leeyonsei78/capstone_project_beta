# When Does an LLM Add Value Beyond Rules in Dental Insurance Review? A Paired Synthetic Benchmark and Agent Execution Audit

**Title Page — Author and affiliation details**

**Author (sole and corresponding author):** Jongjae Lee

**Affiliation:** Independent Researcher, Seoul, Republic of Korea

**ORCID:** 0009-0001-2693-1482

**E-mail:** privat@naver.com

**Keywords:** dental insurance; insurance review; large language models; rule-based triage; paired evaluation; asymmetric errors; agent execution

## CRediT authorship contribution statement

**Jongjae Lee:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Visualization, Writing – original draft, Writing – review & editing, Project administration, Supervision.

## Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

## Declaration of competing interest

The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Ethics statement

The study analysed only synthetic case records constructed by the author's code. No human participants, human tissue or personal data were collected or analysed, so the study was not human-subjects research and institutional review board approval or exemption was not required. A purposively selected 40-case subset was additionally scored by three assessors as a quality check on synthetic records; no personal or identifiable data were collected from them. The third assessor (legal/compliance background) is a member of the research project, so the primary agreement estimate is the binary κ between the two independent practising assessors (Section 5 of the manuscript).

## Data and code availability

The repository at https://github.com/leeyonsei78/capstone_project_beta (branch paper/v9.1-solo-eswa) preserves the synthetic inputs, blind keys, saved model exports, execution trace, the evaluation script `paper/eval/review/evaluate_v9.py`, the re-analysis results `paper/eval/review/results/v9_reanalysis.json`, and the public-data calibration script, results and figures (`paper/eval/review/calibrate_v9_public_data.py`; `paper/eval/review/results/calibration_results.json`, `code_level_comparison.csv`, `nhis_implant_comparison.csv`; `paper/draft/figures/fig_v91_calibration_amounts.png`, `fig_v91_calibration_freq_diag.png`). Public aggregate data used in Section 3.7 are the U.S. Medicaid dental paid-per-claim-line file (T-MSIS × NPPES, 2018–2024; CC BY 4.0; DOI 10.17632/fy2cv46ybz.1) and the Korean NHIS dental care-institution fee-group file (public-data portal dataset 15143761; no licence restriction). A Zenodo archive of the release will be minted upon acceptance.

## Declaration on the use of generative AI and AI-assisted technologies

During the preparation of this work the author used Anthropic Claude (Claude Code) to write and revise analysis and experiment code, check reported numbers against the result files, and draft and copy-edit the English text. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.
