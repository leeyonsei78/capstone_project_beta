"""
Verbatim 약관/상품요약서 excerpts for condition T2 (see run_terms.py), the natural next step flagged in
`paper/design/review_experiment_design.md` 5.9 ("the excerpt [T1] is a clean restatement of the profile,
not the verbatim, messy 약관 text -- a T2 condition with verbatim excerpts is the natural next step").

T1 (terms_profiles.render_clause) gives the model a short synthetic paraphrase written to contain
exactly the parameters the rule engine uses, nothing else. T2 instead gives the model real excerpts
copied from the actual source documents identified in paper/data/terms_profile_verification.md and
terms_clause_matrix.md -- denser legal/insurance prose, the company's own section numbering and
terminology, and (for A, whose source is the full 약관 rather than a product summary) a two-coverage,
two-section table structure that is harder to scan than T1's four numbered bullets.

Honesty about what "verbatim" means here: the source PDFs were text-extracted, and the full-약관 pages
(profile A) come out as two newspaper-style columns interleaved line by line -- reading them in the
extracted line order is not how a human reads the PDF page. Below, table rows are reflowed into natural
reading order (row by row, not interleaved-column by interleaved-column); every phrase and number is
quoted unedited. Citations are `file:line` into `paper/data/terms_txt/2026-11-15/`.

Known gap: no excerpt below states a count cap for crown (DB's rider name literally contains
"연간3개한", but decide() never checks a crown cap -- see the note in terms_profiles.py). T2 for profile
A therefore also omits it, consistent with what decide() actually computes.
"""

# Profile A: 참좋은치아사랑보험2607 약관 (DB손해보험, 2026-07-01), 영구치보철치료비 특별약관 (lines
# 1965-2007, 2014-2022) + 치아보존치료비Ⅱ(크라운 연간3개한) 특별약관 (lines 2149-2192).
A = """\
[무배당 프로미라이프 참좋은치아사랑보험2607 약관 — 손해보험/DB손해보험/참좋은치아사랑보험2607_20260701_약관.txt]

1 영구치보철치료비(상해및질병)(갱신형) 특별약관

1. (보험금의 지급사유)
회사는 보험증권에 기재된 피보험자가 「이 특별약관의 보험기간」중 보장개시일(책임개시일) 이후에 진단확정된
질병(치아우식증,치주질환) 또는 상해를 직접적인 원인으로 치과의사의 면허를 가진 자(이하「치과의사」라 합니다)에
의하여 의료법 제3조에서 정한 병원이나 의원 또는 이와 동등하다고 인정되는 의료기관에서 영구치발거를 진단확정
받고, 해당 영구치를 발거한 부위에 대하여 아래의 치아보철치료를 받은 경우에는 치료항목별로 아래와 같이
보장합니다.

① 상해로 치아보철치료를 받는 경우
  치아보철 치료항목              지급금액                           보장한도
  임플란트 치료 (영구치발거 1개당)  이 특별약관 보험가입금액의 100%     한도없음
  브릿지 치료 (1개당)             이 특별약관 보험가입금액의 50%      한도없음
  틀니 치료 (보철물당)            이 특별약관 보험가입금액의 100%     연간 1회한

② 질병(치아우식증,치주질환)으로 치아보철치료를 받는 경우 (최초계약의 경우)
  치아보철 치료항목   보험계약일로부터 경과기간   지급금액                           보장한도
  임플란트 치료       2년미만  (영구치발거 1개당)  이 특별약관 보험가입금액의 50%     한도없음
                     2년이상                     이 특별약관 보험가입금액의 100%
  브릿지 치료        2년미만  (1개당)             이 특별약관 보험가입금액의 25%
                     2년이상                     이 특별약관 보험가입금액의 50%
  틀니 치료          2년미만  (보철물당)          이 특별약관 보험가입금액의 50%     연간 1회한
                     2년이상                     이 특별약관 보험가입금액의 100%

위 ②에서 보장개시일(책임개시일)이라 함은 다음과 같습니다.
  최초계약: 상해를 직접적인 원인의 경우 - 보험계약일 / 질병(치아우식증,치주질환)을 직접적인 원인의 경우 -
  보험계약일로부터 그 날을 포함하여 90일이 지난날의 다음날
  갱신계약: 갱신일

2 치아보존치료비Ⅱ(상해및질병)(유치,영구치)(크라운 연간3개한)(갱신형) 특별약관

② 질병(치아우식증,치주질환)으로 치아보존치료를 받는 경우 (최초계약의 경우)
  치아보존 치료항목   보험계약일로부터 경과기간   지급금액                        보장한도
  크라운치료         1년미만  (치아당)           이 특별약관 보험가입금액의 50%    연간 3개한도
                     1년이상                    이 특별약관 보험가입금액의 100%
"""

# Profile B: two 라이나손해보험 상품요약서 (2026-08-03) -- New보철치료보장 reduction/waiting, from the
# "THE 이로운 보철치료보장보험2607" summary (lines 42-70, clean Q&A text, not column-scrambled), and the
# implant/bridge count cap, from the "든든한 치아안심보험2607" summary (lines 251-259).
B = """\
[상품요약서 — (무)THE 이로운 보철치료보장보험2607, 2026-08-03 — 손해보험/라이나손해보험/상품요약서_(무)THE 이로운 보철치료보장보험2607_260803.txt]

Q) 이 상품의 보장 중에 면책기간이 있는 보장이 있나요?
A) 네, 있습니다. 회사의 보장은 다음과 같습니다.
  (가) New보철치료보장: 임플란트, 가철성의치(틀니) 및 고정성가공의치(브릿지) 치료의 경우, 계약일부터 그날을
       포함하여 180일이 지난날의 다음날 이후에 진단받은 질병부터 시작합니다.
  (나) 신크라운치료보장, 크라운 수리·복구치료보장, 치아충전물 수리·복구치료보장: 계약일부터 그 날을 포함하여
       90일이 지난날의 다음날 이후에 진단받은 질병부터 시작합니다.

Q) 이 상품의 보장 중에 감액기간이 있는 보장이 있나요?
A) 네, 있습니다. 회사의 보장은 다음과 같습니다.
  (가) New보철치료보장: 임플란트, 가철성의치(틀니) 및 고정성가공의치(브릿지) 치료의 경우, 가입 2년 미만에
       질병으로 인한 보험사고가 발생하면 50% 감액 지급합니다.
  (다) 신크라운치료보장, 크라운 수리·복구치료보장, 치아충전물 수리·복구치료보장: 계약일부터 그 날을 포함하여
       270일간 질병으로 인한 보험사고가 발생하면 50% 감액 지급합니다.

[상품요약서 — (무)든든한 치아안심보험2607, 2026-08-03 — 손해보험/라이나손해보험/상품요약서_(무)든든한 치아안심보험2607_260803.txt]

New보철치료보장
  임플란트: (영구치발거 1개당, 계약일부터 2년미만 연간 3개한도, 2년이후 개수제한 없음) 보험가입금액의 100%
  고정성가공의치(브릿지): (영구치발거 1개당, 계약일부터 2년미만 연간 3개한도, 2년이후 개수제한 없음)
  보험가입금액의 100%
"""

# Profile C: 동양생명 무배당우리WON하는치아보험(갱신형) 상품요약서 (2026-01-01) -- extraction-kind
# exclusions (lines 37-47), waiting/reduction basis (lines 124-180), and the extraction-date-based
# implant/bridge reduction + count cap (lines 530-540, 583-604).
C = """\
[무배당우리WON하는치아보험(갱신형) 상품요약서 — 생명보험/동양생명/동양생명_무배당우리WON하는치아보험(갱신형)_2026-01-01_상품요약서.txt]

"영구치 발치"란 치아우식증(충치), 치주질환(잇몸질환) 등의 질환 또는 재해에 의하여 영구치의 전부 또는 일부라도
보존할 수 없다고 판단되어 영구치를 발치한 경우를 말합니다. 다만, 아래의 원인으로 발치하는 경우는 제외합니다.
  1. 제3대구치(사랑니)를 발치하는 경우
  2. 교정 및 위치이상: 교정치료를 위하여 발치하였거나 위치이상으로 심미적인 개선을 위해 발치한 경우
  3. 맹출장애: 부분매복되거나, 완전매복되어 발치한 경우
  4. 보철준비: 치아우식증(충치), 치주질환(잇몸질환) 또는 재해 등이 발치의 직접적인 원인이 아니고, 보철
     치료를 위한 준비로서 영구치를 발치하는 경우

보장개시일 및 유치·영구치 크라운치료, 영구치 보철치료(틀니, 브릿지, 임플란트) 관련 감액기간 (최초계약)
  영구치 보철치료(틀니, 브릿지, 임플란트): 보장개시일 = 계약일부터 그 날을 포함하여 90일이 지난 날의 다음 날.
  감액기간 = 치과치료보장개시일 이후 계약일로부터 2년.
※ 감액기간에는 해당 치료비의 50%를 지급합니다. 다만, 재해로 인한 치료의 경우, 감액하지 않고 해당 치료비의
  100%를 지급합니다.

고정성가공의치(브릿지)보철치료비 / 임플란트보철치료비 (질병 또는 재해)
  피보험자가 보험기간 중 치과치료보장개시일 이후에 "치아우식증(충치), 치주질환(잇몸질환) 또는 재해"를
  직접적인 원인으로 최초로 해당 영구치 발치를 진단확정받고, 해당 영구치를 발치한 부위에 고정성가공의치
  (브릿지)/임플란트 보철치료를 받았을 때: 해당 보험가입금액의 100%(다만, 영구치 발치 1개당 지급하며
  치과치료보장개시일 이후 최초계약의 계약일로부터 2년 미만 발치 시 50%지급(재해로 인한 영구치 보철치료의
  경우 100%지급), 연간 3개 한도)
"""

EXCERPTS = {"A": A, "B": B, "C": C}
