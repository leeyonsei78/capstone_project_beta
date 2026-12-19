# Academic-tone polish — JIIS manuscript (2026-12-20)

- **Branch:** `polish/academic-tone` (base: `paper/it03-jiis-en` @ `c7fb719`, the submitted state)
- **Scope of this pass:** Abstract, Introduction (including the four contributions and roadmap), Conclusion.
- **Files changed:** `manuscript_jiis.tex`, `title_page.tex` (abstract kept in sync), and the two recompiled PDFs. The submitted LaTeX zip (`V_IT_03_JIIS_LaTeX_submission.zip`) and SI are untouched.

## Representative edits

| Location | Before | After |
|---|---|---|
| Abstract | "No LLM alone was more accurate than the rules." / "The combination rule mattered more than the model." | "No LLM alone was more accurate than the strengthened rules." / "The way rules and LLM were combined had a larger effect on performance than the choice of model." |
| Abstract | "in a preregistered confirmation ... approved anomalies ... rose by 9--27 under the both-flag design ..." (long comma chain) | Split into two sentences with "; in a preregistered confirmation ... the number of approved anomalies ... rose by 9--27 ..." |
| Abstract | "Local LLMs should be given the right to add investigations, not to approve" | "These findings indicate that local LLMs should be granted the authority to add investigations rather than to approve" |
| Introduction, results preview | "What decided performance was not the model but the way rules and LLM were combined." | "Across these comparisons, the way rules and LLM were combined mattered more than the choice of model." |
| Introduction, contributions | "The study makes four contributions. First, we code ... Second, we show ... Third, ... Fourth, ..." + three em-dash enumerations | "The study makes four contributions. The first is a coding of ... The second is an evaluation ... The third is paired evidence ... The fourth is the release of ..." with parenthetical axis list (no em-dashes, no mechanical First/Second/Third openings) |
| Introduction, roadmap | "Sect. ... the design, Sect. ... the results, ..." (elliptical verbs) | Full verb phrases: "describes the design, ... presents the results, ... discusses their meaning ..." |
| Conclusion | "This study asked ... using a systematic literature review and experiments ..." / "six local LLMs did not exceed ..." / "What decided performance was the combination design rather than the model." | "This study examined ... combining a systematic literature review with experiments ..." / "none of the six local LLMs exceeded ..." / "Across the combinations tested, the combination design rather than the choice of model determined performance" |

## Integrity checks

- Recompiled with Tectonic (`tectonic -X compile manuscript_jiis.tex`): 25 pages, identical to the submitted PDF; no undefined references (`??` count 0).
- All numeric tokens in the rendered PDF are identical to the submitted PDF except one punctuation change (`3--10,` → `3--10;`).
- Citation keys, labels, tables and figure references unchanged.
