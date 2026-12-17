# S2 2차 코딩 불일치 합의 기록 (확정)

날짜: 2026-12-17 · 상태: **확정 — 저자 확인 완료 (2026-12-18)**
입력: `coding_s2/results/second_coding_llm.json` (LLM 보조 2차 코딩, 9편×6축), `results/sysreview_it02_coding.json` (1차).
기준: `coding_s2/second_coding_sheet.html`의 6축 정의(초록 기준).

## 원칙

- 불일치 14건을 시트 문구를 기준으로 하나씩 검토했다.
- 결과: 14건 모두 **2차(LLM) 판정이 시트 문구에 부합**했다. 1차 코딩은 시트가 다듬어지기 전에 이뤄져 err·multi·human에서 문구보다 관대했다.
- 합의 결과 = 2차 코드 채택. → `sysreview_it02_coding.py`의 해당 행을 고치고 원고 표·빈도를 재계산해야 한다.

## 판정표 (14건)

| 시트 | 문헌 | 축 | 1차 | 2차 | 최종 | 근거 |
|---|---|---|---|---|---:|---|
| S01 | [22] | multi | ? | △ | △ | 정책 계약 전후(91.8%→100%) 구성 비교가 있어 △. 이름 있는 모델 비교가 아니라 Y 아님 |
| S02 | [40] | multi | N | △ | △ | "기존 경험요율보다 정교" 상대 언급은 있으나 비교 대상 이름이 없음 → △ |
| S08 | [2] | multi | N | △ | △ | "hit-rate 209.4% 증가"는 비교 대상 이름 없는 상대 개선 → △ |
| S09 | [35] | multi | ? | △ | △ | "outperforms existing methods"만 있고 대상 이름 없음 → △ |
| S01 | [22] | err | ? | N | N | 정확도 90.0%·완료율·agreement 등 종합 지표만, 놓침·헛경보 분리 없음 → N |
| S02 | [40] | err | △ | ? | ? | 비용함수 언급은 있으나 결과 수치 없음(상대 서술뿐) → ? |
| S05 | [23] | err | △ | ? | ? | 오류 방향 수치 없음, pass^k 20% 하락 등 상대 표현만 → ? |
| S06 | [20] | err | △ | ? | ? | 공정성 지표(지급액 격차)만 있고 놓침·헛경보 지표 없음 → ? |
| S07 | [5] | err | Y | ? | ? | "high false-negative rates"는 배경 인용이고 자체 결과 수치는 없음 → ? |
| S08 | [2] | err | ? | △ | △ | hit-rate(한쪽 방향) 209.4% 증가 수치 → △ |
| S09 | [35] | err | N | ? | ? | 숫자 없이 "significantly outperforms"만 → ? |
| S03 | [19] | human | △ | ? | ? | "Experts study photographs"는 현행 절차 배경, 제안 시스템의 사람 역할 언급 없음 → ? |
| S06 | [20] | human | ? | - | - | 업무 흐름 없이 모델 편향만 측정한 벤치마크 → - |
| S07 | [5] | human | ? | - | - | 업무 흐름 없는 모델 성능 비교 → - |

## 지침 보완 (coding_s2/second_coding_sheet.html)

시트의 `mistakes`에 다음을 추가했다.

- **err**: 배경의 `false-negative rates` 언급만으로는 Y 아님(→ ?); 숫자 없는 "outperforms"만 → ?; hit-rate·재현율만 → △, 정확도 하나만 → N; 공정성 지표(승인율·지급액 격차)는 err 지표가 아님.
- **multi**: 같은 시스템의 구성 변형(ablation)은 △; 이름 없는 "기존보다 개선"은 △.
- **human**: 현행 절차 배경("Experts study…")은 사람 구조 아님 → ?; 업무 흐름 없는 벤치마크는 -.

## 반영 결과 (2026-12-17)

- `sysreview_it02_coding.py` 14건 반영 → `results/sysreview_it02_coding.{json,md}` 재생성.
  빈도: multi Y19·△5·?6·N4 / err Y6·△8·?16·N4 / human Y8·?21·-5.
- `score_second_coding.py` 재실행 → 9편×6축 54/54 일치, κ 1.0 (합의 전: 40/54, κ 0.671 — `results/s2_agreement_pre_adjudication.{md,json}`에 보존).
- `main_draft_V_IT_03_ko.docx` 표 3(축별 빈도)과 부록 A1(행별 코드) 갱신, `build_it03.js`의 빈도 숫자도 동일하게 수정.
- 확정: 저자(이종재) 14건 합의 판정 확인 및 동의 완료 (2026-12-18).
