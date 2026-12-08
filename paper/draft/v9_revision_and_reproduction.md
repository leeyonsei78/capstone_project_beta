# V9 반영 내역 및 재현 절차

기준본: `paper/draft/main_draft_v8_ko_working.docx`. V8은 변경하지 않았다. 산출물은 `main_draft_v9_ko.{md,docx}`, `main_draft_v9_scie_en.{md,docx}`이며, 두 언어는 같은 초록·표·그림·참고문헌을 쓴다.

## 1. 재현 명령

저장소 루트에서 실행한다. 모델 호출은 필요하지 않다.

```text
python paper/eval/review/evaluate_v9.py --check
python paper/eval/review/evaluate_v9.py --out paper/eval/review/results/v9_reanalysis.json
python paper/eval/review/recompute_human_kappa.py
python -m pytest -q paper/eval/review/test_review.py paper/eval/review/test_complex.py
python paper/draft/make_v9_figures.py
python paper/draft/build_v7_docx.py ko paper/draft/main_draft_v9_ko.md paper/draft/main_draft_v9_ko.docx
python paper/draft/build_v7_docx.py en paper/draft/main_draft_v9_scie_en.md paper/draft/main_draft_v9_scie_en.docx
```

- `--check`는 커밋된 `v9_reanalysis.json`과 재계산 결과가 같은지 확인한다. 실패하면 바뀐 키 이름을 출력한다.
- `recompute_human_kappa.py`의 기대값은 R02–R03 2분류 κ = 0.945946, 3분류 Fleiss κ = 0.443340(n = 40)이다.
- 그림에는 `matplotlib`, DOCX에는 `python-docx`가 필요하다.
- Windows에서 `core.autocrlf=true`로 체크아웃하면 블라인드 CSV가 CRLF로 저장되어 시트 ID가 `ba8fa95bcf83`이 된다. LF로 체크아웃하면 `7c48a7ac9285`이다. 두 값은 `input_provenance`에 함께 기록된다.

## 2. 재현 입력 (모두 Git에 추적됨)

| 파일 | 용도 |
|---|---|
| `paper/eval/review/cases/cases_claims.json`, `cases_apps.json`, `cases_claims_complex.json` | 사례 정의(정답 포함) |
| `paper/eval/review/cases/blind_key.json`, `blind_key_complex.json` | 블라인드 ID ↔ 사례 ID |
| `paper/eval/review/cases/review_claims_blind.csv`, `review_claims_complex_blind.csv`, `review_apps_blind.csv` | LLM·전문가에 제시된 블라인드 시트 |
| `paper/eval/review/cases/rater_results/api_rerun_gpt55_20261127/rater_gpt55.json` | 주 분석의 gpt-5.5 저장 판정 |
| `paper/eval/review/cases/rater_results/rerun_gpt-6-astra_1x/gpt-6-astra-ctx.json`, `gpt-6-astra-cal.json` | 보조 C2·C3 단일 실행 |
| `paper/eval/review/cases/rater_results/rerun_gpt-6-astra_3x/gpt-6-astra.json`, `_cache/gpt-6-astra.json` | 보조 C1 반복 3회와 사례별 원응답 |
| `paper/eval/review/cases/rater_results/human_raters_20261127/rater_R02.json`, `rater_R03.json`, `rater_LINA.json` | 전문가 40건 판정 |
| `paper/eval/review/results/three_tier_audit/audit_20261206_211846.json` | 90건 실행 추적 |
| `blockchain-dental/scripts/hospital-provider/mock-provider.js` | 치료 코드별 한도 표 |

같은 내용의 미추적 사본이 있다. 저장소 최상위 `rater_results/rater_*.json`은 `human_raters_20261127/`의 사본이고, `comparison_20261203/rater_gpt5.5-blind.json`은 `api_rerun_gpt55_20261127/rater_gpt55.json`의 사본이다. SHA-256이 각각 같음을 확인했다. 이 사본들은 재현에 필요하지 않다. `cases/.gitignore`는 이 입력을 무시하지 않도록 정리했다.

## 3. 시트 ID 이력

| 해시 대상 | 결과 | 근거 |
|---|---|---|
| 기본 청구 CSV + 청약 CSV (Windows CRLF, 이 순서) | `aa25553d314f` | 커밋 `9a43724`의 `dataset_id()`는 두 파일만 해시했고, 계산값이 일치함 |
| 기본 + 복잡 + 청약 (현재) | `ba8fa95bcf83` | 현재 `import_rater_results.dataset_id()` |
| 위와 같으나 LF (Git blob) | `7c48a7ac9285` | 줄바꿈 차이 |

- 기본·청약 240행의 관측 열(LLM에 보이는 값)은 현재 파일과 240행 모두 동일하다.
- 복잡 청구 74행은 2026-11-15 최초 커밋 이후 Git에서 바뀌지 않았다. 2026-11-26 실행 당시의 작업 사본은 보존되지 않았다.
- 원 프롬프트 바이트와 원시 API 응답은 보존되지 않았다. 따라서 재현 범위는 저장 판정의 재채점이며 API 재호출이 아니다.
- 저장 판정의 블라인드 ID 314건은 모두 현재 블라인드 키를 통해 기존 사례에 일대일로 연결된다.

## 4. 블라인드 공개 시점 (Git 이력 기준)

| 날짜 | 저장소에 처음 공개된 자료 | 이후에 이루어진 실행 |
|---|---|---|
| 2026-11-15 | `gen_cases.py`, `gen_complex_cases.py`(생성 규칙), 블라인드 CSV 3개(정답 열 없음), `cases_claims_complex.json`, `blind_key_complex.json`(복잡 층 정답) | gpt-5.5 (2026-11-26), 전문가 평가 (2026-11-27), gpt-6-astra (2026-12-03) |
| 2026-12-08 | `cases_claims.json`, `cases_apps.json`, `blind_key.json`(기본·청약 정답) | 모든 실행 이후 |

확인 명령: `git log --reverse --format='%h %ad %s' --date=iso -- <파일>`. 이 공개로 블라인드 시험의 전제는 지켜지지 않았다. 원고 8절에 이 사실을 서술했다.

## 5. 순환적 세부 처치 프로브

- `evaluate_v9.py`의 `SUBTYPE_CONFLICTS` 패턴(D2160의 "한·두 면 충전", D7240의 "단순 발치·간단히 뽑")은 `gen_cases.py`의 저가 형제 코드 문구(64–66, 75행)와 같다.
- `gen_complex_cases.py`는 X3 이상을 저가 형제 코드의 서술로 만든다(17행 정의, 114–120행 구현).
- 따라서 이 프로브는 계획된 정의를 구현한다. 규칙 성능의 증거가 아니며, 결과 JSON에서는 `circular_subtype_probe`로 표기하고 원고에서는 민감도로만 보고한다.

## 6. C2 조건과 공통 지시문

- C2는 이상 유형 목록과 인젝션 안내를 포함하므로 생성기 유래 정보다. 순수 맥락 조건이 아니다.
- 모든 조건의 공통 시스템 지시문은 입력 속 지시문이 검토자의 역할을 바꾸지 못한다고 명시한다(`run_model_raters.py` 48–55행). 인젝션 결과는 이 방어 지시문 아래의 관측이다.

## 7. 감사의 도구 범위와 보강 방식

- 1차 언더라이팅 서브에이전트는 19종 공용 도구 전체를 받았다(`orchestrator.py`의 `UNDERWRITING_TOOLS`, 1차 심사 주석 "19종 전부"). 치아 전용 도구 제한은 구현되어 있지 않다.
- `assess_health_credit` 요청 3건은 모두 `underwriting_subagent` 단계에서 발생했다.
- 보강 프로필은 신청 순번(`index % 4`)으로 배정하며 정답 라벨에 의존하지 않는다. 라벨은 감사 기록에만 남기고 모델에는 보내지 않았다(`eval_three_tier_underwriting.py` 93–97행, 214–215행).

## 8. 유병률별 업무량

`evaluate_v9.py`의 `prevalence_sensitivity`가 계산한다. 주 294건의 arm별 민감도 TPR과 위양성률 FPR을 유병률 π(0.03, 0.10, 관측 0.52)로 재가중한다.

- 1,000건당 조사 = 1,000 × [TPR·π + FPR·(1 − π)]
- PPV = TPR·π / [TPR·π + FPR·(1 − π)]
- 1,000건당 미탐 = 1,000 × (1 − TPR)·π

조건부 비율이 운영 모집단으로 옮겨간다는 가정에 의존한다. 검증된 운영 추정치가 아니다.

## 9. 원고 반영 요약

| 검토 항목 | 반영 위치 | 상태 |
|---|---|---|
| 기준선 정의 의존성(X3·A2) | 초록, 3.5, 4.2, 8, 9절 | 반영. 순환 프로브 분리 |
| 블라인드 공개 시점 | 8절, 이 문서 4절 | 반영 |
| 시트 ID 추적 | 3.3절, 이 문서 3절 | 반영. 복구 불가 항목 명시 |
| C2 조건 분류, 공통 방어 지시문 | 3.4절, 표 3, 5절 주 | 반영 |
| 감사 도구 범위 | 3.6절, 6절 | 정정. "치아 전용 범위" 서술 삭제 |
| 업무량(유병률) | 3.5절, 표 7, 7·9절 | 신규 추가 |
| 인용 [25] 확인 범위 | 2.2절 표, 8절 | 제목·서지만 확인, 본문 미확인 명시 |
| 전문가 평가자와 저자의 관계 | 8절 선언 | 저자 확인 필요 |

## 10. 제출 전 외부 확인 사항 (저자 작업)

- 기관 연구윤리 판단과 평가자 자료의 공개 허용 범위.
- 제3 평가자(LINA)가 저자 또는 연구 구성원인지 여부와 그 경우의 주 추정 방식.
- 저자 기여, 연구비, 이해상충 선언.
- [25] 본문 확인과 필요 시 문장 수정.
- 목표 저널의 형식과 범위 확인.
