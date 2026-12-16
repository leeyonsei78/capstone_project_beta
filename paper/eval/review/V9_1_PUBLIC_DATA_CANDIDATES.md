# External validation data for the dental-review benchmark — what actually exists

Compiled 2026-12-17 for the V9.1 ESWA supplement. Method: public web search plus direct reading of
the listed pages on that date. **Nothing here has been downloaded, licensed or tested**; the
"unverified" column says what a page did not state. No option is invented: if a dataset could not be
confirmed to exist with the labels we need, it is listed here as unusable rather than assumed.

What the study needs (from V9.1 §3.2 and §9): dental claim records with (i) a procedure code,
(ii) an amount and a coverage limit, (iii) some free-text or coded clinical detail that can carry a
code–description mismatch, (iv) prior history at tooth level for the same patient, and (v) an
adjudication outcome we can read as approve vs refer-to-human.

Every option below fails at least one of (i)–(v). That is the finding, not a gap in the search.

| # | Source | What it is | Labels | Free text / tooth-level | Cost | Time to access | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **InsLogicBench** — `github.com/lius64909-prog/InsLogicBench`, ACL 2026 long paper (Liu et al.) | 110 Chinese insurance policy documents + 2,621 claim QA instances with clause citations, structured explanations and a final verdict (赔付 / 不赔付) | Yes: approve / deny, with reasoning traces | Free text: yes (Chinese claim narratives). Tooth level: no. Dental: no | Free, Apache-2.0 repository, data via Google Drive link | Immediate | **Usable as a cross-domain, cross-language probe**, not a dental replication |
| 2 | **InsClaimBench** — arXiv:2610.09671 (Fudan, Oct 2026) | 3,780 cases in 375 families, auto/property/health, 86,656 atomic rule judgments, payout amounts | Yes: rule judgments, module decisions, payout | Free text: synthetic claim files. Dental: no | Paper is CC BY 4.0 | — | **Not usable**: no public dataset or repository link found (a benchmark tracker lists "Dataset or repository link" as missing) |
| 3 | **HIRA 보건의료빅데이터개방시스템** — 맞춤형 연구자료 / 환자표본자료 (HIRA-NPS/NIS/APS/PPS) | Real Korean national health-insurance claim statements: 명세서 일반내역, 진료내역, 상병내역, 원외처방내역 | Partial: 심결 (review result) amounts, not an approve-vs-refer triage label | The published 진료내역 columns are code/quantity/amount only — **no tooth identifier and no clinical free-text column** | 50,000원/day, 225,000원/week, 700,000원/month, ≤90 days; 50% academic-paper and 80% thesis discount (so ≈150,000원 for 6 days at 50%) | Application → counselling → documents (공문, 소속증빙, IRB) → monthly 심의 → payment → analysis inside HIRA's system; results-only export, cells ≤2 suppressed | **Real data, wrong shape** for the A2/X3 text mechanisms and X2 tooth history |
| 4 | **HIRA Data Playground** (2026) | Free 2-week sandbox at HIRA HQ: 맞춤형 연구자료 (10,000 patients × 3 years, 4 tables, 62 variables) + patient sample (≈1,000,000 patients, 2009–2020, 1 table, 14 variables) | Same as #3 | Same as #3 — but this is how to check field availability before paying | Free | Application window **2026-12-02 ~ 2026-12-31**, ≤2 weeks on site | **Best first step** if the Korean route is pursued; deadline is 14 days away |
| 5 | **CareQuest Institute Health Data Exchange** — `dataexchange.carequest.org` | Real de-identified US dental claims from Medicaid and commercial sources: claims, encounters, enrollment history, capitation | Yes: claim status (paid/denied) and amounts; no triage label | Procedure codes (US CDT). Free-text narrative and tooth level: **not stated** | Not stated on the page; DUA required | DUA negotiation; publication must be sent to CareQuest ≥60 days before submission and CareQuest may reject "in its sole discretion" | Real dental claims, but the publication veto and an unreviewed code system make it a poor fit for an ESWA revision |
| 6 | **CMS T-MSIS Analytic Files (TAF)** via ResDAC | Real US Medicaid claims; the "Other Services" (OT) file includes dental lines with procedure codes | Payment amounts; no approve-vs-refer label | No free-text; tooth level not available | $4,000–$20,000 per year of the OT file, tiered by cohort size, plus DUA | HIPAA waiver + IRB exemption + DUA + CMS review, **6–8 months** | **Not feasible** for this revision |
| 7 | **MarketScan Dental** (IBM, via Stanford PHS/Redivis) | Real commercial dental claims 2007–2023 | Paid amounts; no triage label | CDT codes; no narrative | 1% sample stated to stay free; full data fee from 2026 | DUA; the Stanford copy states "no new projects should be started" and all manuscripts need PHS approval before submission | **Not usable** in its current form |
| 8 | Kaggle synthetic claim datasets (e.g. "ClaimSaathi" IRDAI-style with `claim_status`, `rejection_reason`, `investigation_triggered`; "Enhanced Health Insurance Claims" 4,500 rows) | Synthetic claim tables, some health-insurance specific | Yes (approved / rejected) | No dental procedure text; synthetic | Free | Immediate | **No external validity gain**: same weakness as our own benchmark |
| 9 | `app.apruvl.com/data/sample-dental.csv` | ~100-row vendor sample of dental claims with D-codes, billed/paid, status, denial reason codes (CO-197, CO-55, CO-16, …) | Yes: PAID / DENIED + reason code | No narrative; looks synthetic | Free download | Immediate | **Not suitable**: unclear licence, vendor sample, no documented provenance |

## What this means for the manuscript

- No free dataset was found that carries **both** dental procedure text and an approve-versus-refer
  label. The V9 claim that the benchmark is synthetic therefore cannot be repaired by swapping in a
  public dataset; it can only be repaired by expert adjudication or by a licensed real cohort.
- Two cheap, real options remain worth naming in §9 as future work: HIRA (real Korean claims, but
  codes and amounts only, no narrative) and InsLogicBench (real policy logic with gold verdicts, but
  Chinese and not dental). Either one changes the research question rather than validating the
  current one.
- If the author wants one concrete next step with a deadline, it is the HIRA Data Playground
  application (free, closes 2026-12-31): two weeks inside HIRA's system would settle whether a
  dental tooth identifier or a free-text field exists anywhere in the claim tables — the fact this
  search could not establish from public documentation.
