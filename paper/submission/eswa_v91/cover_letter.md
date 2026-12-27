# Cover Letter

27 December 2026

The Editors

Expert Systems with Applications

Dear Editor,

I am submitting the manuscript "When Does an LLM Add Value Beyond Rules in Dental Insurance Review? A Paired Synthetic Benchmark and Agent Execution Audit" for consideration as a full-length research article in Expert Systems with Applications.

The manuscript asks when a large language model (LLM) decision layer adds value beyond deterministic rules in a fixed-benefit dental insurance review task. On a paired synthetic benchmark of 294 primary cases (314 in total) with authored anomaly definitions, a blind LLM is compared with legacy rules, rules strengthened with tooth-level and application history, and a treatment-family lexicon; a targeted replay and a separate 90-application execution audit of an implemented agent pipeline follow. Public aggregate payment data from the U.S. Medicaid dental file and the Korean NHIS dental fee-group file are used to calibrate the code support, amount scale and distribution shape of the synthetic benchmark.

The main findings are:

1. The blind LLM exceeds the legacy rules (72.4% vs 61.9% accuracy) but is outperformed by both strengthened rule systems (88.1% and 95.9%). Its exclusive detections lie in the within-family stratum defined by the generator and fall from 12 to five under a comparator written against that definition.
2. At 3% prevalence and under stated reweighting assumptions, the LLM would refer about 51% of claims, against 3% for the lexicon. The targeted replay recovers all 12 family-level misses at the cost of 18 unnecessary referrals.
3. In a separate 90-application audit, delegation, tool use and conditional review were observed, but no accuracy increment or production safety is claimed.
4. Against U.S. Medicaid and Korean NHIS aggregate payment data, code coverage, level-adjusted distribution shape and relative price structure are supported, whereas absolute synthetic amounts exceed Medicaid paid levels (median ratio 2.11). This partial result is reported in the manuscript without embellishment.

The work fits the journal's scope in the design, testing and deployment of intelligent systems: it reports an error-based, comparator-dependent evaluation of an LLM decision layer in a high-stakes financial and health-related review workflow, and it states the limits of its synthetic benchmark and public-data calibration explicitly.

This manuscript is a brand-new submission whose topic and data are entirely different from those of the separate manuscript by the same author currently under review at Expert Systems with Applications ("Spoken numerals and unseen vocabularies: an attack-based evaluation of purpose-aware pseudonymization for Korean unstructured text"; repository open_k_masking; ESWA-D-26-54384), which concerns Korean-language pseudonymization of unstructured text.

The manuscript is not under consideration by any other journal and has not been published elsewhere. The author declares no competing interests and no funding. Generative-AI use is declared in the manuscript and on the Title Page. The synthetic benchmark, evaluation code and public-data calibration artifacts are available at https://github.com/leeyonsei78/capstone_project_beta (branch paper/v9.1-solo-eswa), and the two public aggregate sources are openly licensed and cited in Section 3.7.

The manuscript is prepared for double-anonymized review: the manuscript file contains no author names, affiliations or acknowledgements, and the author details and declarations are supplied in the separate Title Page. I request the subscription (non-open-access) publishing route, for which no article publishing charge is due ($0).

As an independent researcher I have no institutional affiliation and therefore no institutional e-mail address; please use privat@naver.com for all correspondence.

Thank you for considering this submission.

Yours sincerely,

Jongjae Lee

Independent Researcher, Seoul, Republic of Korea

ORCID 0009-0001-2693-1482

privat@naver.com
