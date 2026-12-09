# V9.1 반영 내역 및 재현 절차

기준본: `paper/draft/main_draft_v9_ko.md`·`main_draft_v9_scie_en.md`(`18f5133`). V9·V8 파일은 수정하지 않았다. V9.1 산출물은 `paper/draft/main_draft_v9_1_ko.{md,docx}`와 `paper/draft/main_draft_v9_1_scie_en.{md,docx}`이며, 두 언어는 같은 표·그림·참고문헌 번호를 쓴다.

## 1. 재현 명령

`paper/eval/review`에는 `rules_baseline` 등 로컬 모듈이 있으므로, 스크립트는 저장소 루트가 아니라 `paper/eval/review`에서 실행한다. 모델 호출은 필요하지 않다.

```text
cd paper/eval/review
python evaluate_v9.py --check
python evaluate_v9.py --out results/v9_reanalysis.json
python recompute_human_kappa.py
cd ../..
python -m pytest -q paper/eval/review/test_review.py paper/eval/review/test_complex.py
python paper/draft/make_v9_1_prisma_figure.py
python paper/draft/make_v9_figures.py
python paper/draft/build_v7_docx.py ko paper/draft/main_draft_v9_1_ko.md paper/draft/main_draft_v9_1_ko.docx
python paper/draft/build_v7_docx.py en paper/draft/main_draft_v9_1_scie_en.md paper/draft/main_draft_v9_1_scie_en.docx
python paper/draft/check_docx_tables.py paper/draft/main_draft_v9_1_ko.md paper/draft/main_draft_v9_1_ko.docx
python paper/draft/check_docx_tables.py paper/draft/main_draft_v9_1_scie_en.md paper/draft/main_draft_v9_1_scie_en.docx
```

2026-12-09 실행 결과:

- `evaluate_v9.py --check`: `V9 reanalysis matches the committed results.`
- `recompute_human_kappa.py`: R02–R03 이진 κ `0.945946`(39/40), R02–LINA `0.261745`, R03–LINA `0.238095`, 3인 Fleiss κ `0.443340`.
- `pytest`: `27 passed`.
- `check_docx_tables.py`: 국문·영문 모두 10개 표의 열·행 수가 Markdown과 일치.

## 2. V9.1 수정 항목과 위치

| 구분 | 항목 | 반영 위치(국문) | 영문 대응 |
|---|---|---|---|
| P0-1 | "별도 실험에서 보완/다뤄졌다" 삭제, "19종 전체 제공·제품별 제한 미구현·별도 권한 시험 필요"로 교체 | 3.6.3, 6절 | 3.6.3, Section 6 |
| P0-2 | "따라서 이 정답들은 더 이상 블라인드 시험으로 쓸 수 없다" 복원 + "블라인드 시트·평가자 정답 키 없이 채점" 사실을 뒤에 연결 | 9절 블라인드성 문단 | Section 9 blindness paragraph |
| P0-2 | X3 12건 우위가 정답 공개된 복잡 청구 층에서 나온 confound 명시 | 4.2절 | Section 4.2 |
| P0-3 | 저자 기여·연구비·이해상충·IRB·LINA 저자 여부를 `[저자 확정 필요: …]`로 남김, 평가자 원자료 공개 상태 문장 추가 | 9절 연구윤리 및 투고 선언 | Section 9 ethics paragraph |
| 교수 ④ | 도구 19종 표(표 4) 복원, "공용 라이브러리" 설명 4문단 복원, 6종을 "대출·렌탈·신용평가(중환자실 SOFA/APACHE II 포함) 6종"으로 교정, 치과 범위 13종(의료 10+신용보완·역선택·유연납입 3) 명시 | 3.6.1–3.6.3 | 3.6.1–3.6.3 |
| 교수 ⑤ | 8.1 장점 4개·8.2 주의점 4개·표 9 복원(V9 실측 수치로 재작성), 결론에 장점·주의점 강조 문단 추가 | 8절, 10절 | Section 8, 10 |
| 교수 ③ | PRISMA 흐름도(그림 1)와 단계별 집계, 2.2절 흐름별 5문단, 보충 문헌 4편 추가 | 2.1, 2.2, 표 1, 참고문헌 [26]–[29] | 동일 |
| P1-1 | 국문 표 1 Karadağ 행 4칸→3칸 | 2.1 표 1 | (영문은 원래 정상, 행 내용만 갱신) |
| P1-3 | 5~50% 자동지급 임계값 민감도 표를 부록 A(표 A1)로 복원 | 부록 A | Appendix A |
| P1-4 | R1·R2 PPV 100%에 위양성 0/141, 정확 이항 단일측 95% 상한 2.10%와 PPV 하한(3%: 53.2%·57.6%, 10%: 80.3%·83.0%) 병기 | 7절 표 8 주 | Section 7 Table 8 note |
| P1-5 | LINA 이진 κ(R02 0.262, R03 0.238)와 주 추정 근거 명시 | 5절 | Section 5 |
| P1-6 | R1·R2 대 LLM McNemar p(1.96×10⁻⁵, 9.8×10⁻¹⁴)와 사후 비교임을 명시 | 4.1절 | Section 4.1 |
| P1-7 | 초록의 95.9%에 "이상 정의를 그대로 구현한 사후 비교군" 한정어 | 국문 초록·Abstract | Abstract |
| P1-8 | 동결 블라인드 CSV가 생성기 개정 전 판본임을 아래 3절에 명시 | 이 문서 | 이 문서 |

## 3. 동결 블라인드 CSV의 판본 (P1-8)

`paper/eval/review/cases/review_claims_blind.csv`와 `review_claims_complex_blind.csv`는 현재 생성기로 재생성한 결과와 문자열 한 곳이 다르다. 동결 시트는 구간 라벨을 `대액`으로 표기하고, 현재 생성기는 같은 구간을 `고액`으로 표기한다. 따라서 동결 시트는 **생성기 개정 전 판본**이며, 같은 시드를 넣어도 바이트 단위로 재생성되지 않는다.

- `review_apps_blind.csv`는 현재 생성기 출력과 일치한다.
- 블라인드 시트 ID(`ba8fa95bcf83`, `7c48a7ac9285`)는 동결 파일 바이트 기준이므로 이 차이는 원고 수치에 영향을 주지 않는다.
- `reproducibility_record_v8.md` §1의 SHA-256 표는 **CRLF 체크아웃 기준**이다. LF 체크아웃에서는 값이 다르므로, 케이스 JSON은 내용 비교로, 블라인드 CSV는 위 판본 차이를 전제로 비교한다.

## 4. 문헌·PRISMA 갱신

- 단계별 집계와 섹션별 순위 배정, 신규 문헌의 확인 범위는 `paper/design/v9_literature_screening.md`의 "V9.1 갱신" 절에 기록했다(식별 170 → 중복 1 → 선별 169 → 범위 외 108 → 잔여 61 → 미편입 51 → 검색 포함 10 → 보충 14 → 포함 24).
- 그림 1은 `paper/draft/make_v9_1_prisma_figure.py`가 같은 집계로 생성한다(국문 `figures/fig_v9_1_prisma_ko.png`, 영문 `figures/fig_v9_1_prisma_en.png`).
- 신규 참고문헌 [26]–[29]는 arXiv 본문 또는 출판사 DOI 랜딩 페이지에서 제목·저자·식별자·초록을 확인한 뒤에만 인용했다. [25] Karadağ는 초록·서지까지만 확인했고, IEEE 원문 접근 차단(HTTP 403)으로 본문은 검토하지 못했음을 원고 2.1·9절에 명시했다.

## 5. 확인이 필요한 항목 (사용자·저자 확정)

원고 9절에 `[저자 확정 필요: …]`로 남긴 다섯 항목은 임의로 채우지 않았다.

1. CRediT 기준 저자 기여.
2. 연구비 지원 기관·과제번호 또는 지원 없음.
3. 이해상충 선언.
4. 기관 연구윤리심의위원회의 대상 여부·승인번호 또는 면제 사유.
5. 법무·컴플라이언스 배경 제3 평가자(LINA)의 저자·구성원 여부와 그에 따른 주 일치도 추정 방식.

추가로, 평가자 판정 원자료와 정답 키가 공개 저장소(`rater_results/human_raters_20261127/rater_*.json`)에 포함되어 있으므로, 평가자 동의 범위를 확인하기 전에는 저장소를 비공개로 전환하거나 자료를 익명화해야 한다.
