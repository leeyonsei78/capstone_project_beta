# V_IT_01 수행 기록 (재현성 기록)

이 문서는 사전 고정 계획(`PREREGISTRATION.md`)에 따라 실제로 수행한 실험을 시간 순서로 기록한다. 계획의 변경은 `PREREGISTRATION.md` 7절에만 적고, 이 문서에는 실행 사실(언제, 어떤 코드·입력·모델로, 무엇이 나왔는지)만 적는다. 파일별 SHA-256과 건수는 `results/run_inventory.md`(자동 생성)에 있다.

## 0. 재현 방법 요약

1. 저장소를 실행 커밋 `2692581`로 체크아웃한다. 입력 파일(`inputs/`)의 SHA-256 목록은 `inputs/inputs_manifest.json`, 그 파일의 SHA-256은 `63bb5e41…eb272`이다.
2. Ollama 0.40.21에서 아래 표의 모델을 같은 digest로 받는다(digest가 다르면 다른 가중치다).
3. 저장소 루트에서 실행한다.
   ```
   python -X utf8 paper/eval/review/it01/run_it01.py --models <모델> --stage ABCD --num-ctx 4096
   ```
   공통 설정: temperature 0, seed = 반복 번호, num_ctx 4096, num_predict 1024, JSON 스키마 출력, think=false, 사례 1건/요청, localhost만 호출.
4. 분석은 모델 호출 없이 실행된다.
   ```
   python -X utf8 paper/eval/review/it01/ml_baseline_it01.py
   python -X utf8 paper/eval/review/it01/analyze_it01.py
   python -X utf8 paper/eval/review/it01/runlog_it01.py
   ```
   기존 실행 원문(`runs/`)으로 분석만 다시 하면 `results/it01_results.json`이 같은 값으로 나온다(분석은 결정적이다). 기계학습 기준선은 scikit-learn 버전에 따라 소수점이 달라질 수 있다.

## 1. 실행 환경 (실행 기록 `runs/<모델>/manifest.json`에서 자동 수집)

| 항목 | 값 |
|---|---|
| OS | Windows 11 (10.0.26300) |
| GPU | NVIDIA GeForce RTX 3050, VRAM 6 GB, 드라이버 610.88 |
| RAM | 32 GB |
| Python(실행) | 3.13.3 |
| Ollama | 0.40.21 (localhost:11434) |
| 시스템 프롬프트 SHA-256 | `886a4ced…2a072` (`run_model_raters.SYSTEM`, 외부 API 재실행과 같은 문구) |
| 분석 환경 | Linux, Python 3.13.18, scikit-learn 1.9.1, numpy 2.5.3, scipy 1.18.1 |

## 2. 실행 세션

### 세션 1 — 2026-12-09 22:20 ~ 2026-12-10 05:52 (KST), 실행 순서 ①

명령(PowerShell, 저장소 루트):
```
python -X utf8 paper\eval\review\it01\run_it01.py --models llama3.1:8b,gemma4:26b --stage ABCD --num-ctx 4096
```
콘솔 출력 전문: `run_logs/2026-12-09_llama3.1-8b_gemma4-26b_console.txt` (SHA-256 `6e7e0f77…d62`).

| 모델 | digest | 크기·양자화 | 시작(KST) | 종료(KST) | 호출 수 | 판정 불가 | 사고 출력 | 건당 중앙값 | 실행 중 CPU/GPU |
|---|---|---|---|---|---:|---:|---:|---:|---|
| llama3.1:8b | `46e0c10c…ca666e` | 8.0B Q4_K_M | 12-09 22:20 | 12-10 01:34 | 2,468 | 0 | 0자 | 약 4.5초 | 25% / 75% (`ollama ps`, 22:21) |
| gemma4:26b | `001e5daf…3ca8c` | 25.2B MoE Q4_K_M | 12-10 01:34 | 12-10 05:52 | 2,468 | 0 | 0자 | 약 6.2초 | 미기록 |

- 시작 시각은 `manifest.json`의 `created_utc`, 종료 시각은 마지막 결과 파일의 수정 시각이다.
- 각 모델 2,468건 = dev 314 ×3(C1, RI, C1 반복) + heldout 314 ×2 + heldout2 314 ×2 + inj 90 ×2(C1, D1) + injbase 90(D1).
- 실행 중 설정 변경, 중단·재시작, 모델 재다운로드는 없었다. 콘솔 출력의 모든 단위가 `unparsed/error 0`으로 끝났다.
- **git_dirty 표시에 대한 설명**: llama3.1:8b 실행 기록은 `git_dirty: false`, gemma4:26b는 `true`다. 실행기는 `it01/` 폴더의 `git status --porcelain`(추적 안 되는 파일 포함)으로 이 값을 정한다. gemma4:26b가 시작될 때는 바로 앞에 끝난 llama3.1:8b의 실행 원문(`runs/llama3.1-8b/`, 아직 커밋 전)이 추적 안 되는 파일로 있었기 때문에 `true`가 됐다. 이 시점에 추적 중인 코드·입력 파일의 변경은 없었다(같은 세션 직후 PC 저장소의 `git status`에서 수정된 추적 파일 0건 확인, 두 모델의 입력 매니페스트 해시와 시스템 프롬프트 해시가 동일).
- gemma4:26b 모델 파일의 기본값(temperature 1, top_k 64, top_p 0.95, draft_num_predict 3)은 요청에 넣은 temperature 0이 우선 적용된다. 이 값들은 `manifest.json`의 `model.parameters`에 그대로 기록돼 있다.

### 세션 2 — 2026-12-10 06:23 ~ 11:34 (KST), 실행 순서 ②

명령(PowerShell, 저장소 루트):
```
python paper\eval\review\it01\run_it01.py --models gemma4:12b --stage ABCD --num-ctx 4096
```
콘솔 출력 전문: `run_logs/2026-12-10_gemma4-12b_console.txt` (SHA-256 `1e94dbc1…69`). 사용자가 PowerShell 창에서 복사한 내용 그대로이며, 첫 줄의 명령은 창 폭 때문에 잘린 것을 포함한다.

| 모델 | digest | 크기·양자화 | 시작(KST) | 종료(KST) | 호출 수 | 판정 불가 | 사고 출력 | 건당 중앙값 | 실행 중 메모리 |
|---|---|---|---|---|---:|---:|---:|---:|---|
| gemma4:12b | `6114515d…36ed0b` | 11.9B dense Q4_K_M (8.0 GB) | 12-10 06:23 | 12-10 11:34 | 2,468 | 0 | 0자 | 약 7.5초 | 전용 GPU 5.5/6.0 GB + 공유 GPU 4.6 GB, `llama-server.exe` 7.3 GB (작업 관리자, 06:27) |

- 실행 기록 `git_commit fc847ea`, `git_dirty: false`. 세션 1 결과를 먼저 커밋한 뒤 시작했기 때문에 추적 안 되는 파일이 없었다. 입력 매니페스트 해시(`63bb5e41…`)와 시스템 프롬프트 해시(`886a4ced…`)는 세션 1과 같다.
- 모델이 VRAM 6 GB에 다 들어가지 않아 일부가 공유 GPU 메모리(시스템 RAM)로 넘어갔다. `ollama ps`는 이때 SIZE를 873 MB, PROCESSOR를 100% GPU로 표시했으나 실제 모델 크기와 다르며, 기록상 크기는 `manifest.json`의 `size_bytes`(8,021,618,941)다. 속도에만 영향이 있고 판정 값에는 영향이 없다.
- 실행 중 설정 변경, 중단·재시작, 모델 재다운로드는 없었다. 콘솔 출력의 모든 단위가 `unparsed/error 0`으로 끝났다.

### 세션 1 이전의 시험 실행 (분석에서 제외, 제외 기준 판정 근거)

`runs_test/`에 저장. `--limit 2`로 세트당 2건만 실행한 것이며 `analyze_it01.py`는 이 폴더를 읽지 않는다.

| 모델 | 날짜 | 목적 | 결과 |
|---|---|---|---|
| deepseek-r1:8b | 12-09 | 제외 기준 0-1 확인 | think=false 무시, 사고 출력 407~5,880자/건 → 제외 |
| gemma4:26b | 12-09 | 제외 기준 0-1 확인 | 사고 출력 0자 → 통과 |
| gemma4:12b | 12-09 | 제외 기준 0-1 확인 | 사고 출력 0자 → 통과 |

## 3. 분석 실행

| 날짜 | 명령 | 산출물 | SHA-256 |
|---|---|---|---|
| 12-10 | `ml_baseline_it01.py` (heldout2 포함 재실행) | `results/ml_baseline.json` 외 예측 파일 | `a76d2ec3…fe002` |
| 12-10 | `analyze_it01.py` | `results/it01_results.json`, `.md` | `5b02b6c2…21219` |
| 12-10 | `runlog_it01.py` | `results/run_inventory.json`, `.md` | 파일 참조 |
| 12-10 (세션 2 후) | `analyze_it01.py` | `results/it01_results.json`, `.md` | `1c7ee3e9…17b1` |
| 12-10 (세션 2 후) | `runlog_it01.py` | `results/run_inventory.json`, `.md` | `c8a567a2…bab5` (json) |

- **중간 결과임**: 지금 결과는 평가 모델 6개 중 3개(세션 2 후)만 포함한다. 분석 스크립트의 Holm 보정은 현재 들어 있는 모델 수로 계산되므로, 사전 고정한 6개 전체 보정 값은 나머지 모델 실행 후 다시 계산한다. 원고에는 최종 값만 쓴다.
- 기계학습 기준선 결과(dev·heldout·heldout2)는 평가 모델 실행 전(12-09)에 계산해 `PREREGISTRATION.md` 7절에 기록한 값과 같다.

## 4. 남은 실행 (사전 고정 순서)

| 순서 | 모델 | 단계 | 상태 |
|---|---|---|---|
| ① | llama3.1:8b, gemma4:26b | ABCD | 완료(세션 1) |
| ② | gemma4:12b | ABCD | 완료(세션 2) |
| ③ | qwen2.5:14b (ABCD), qwen14b-16k:latest (A) | — | 대기 |
| ④ | qwen2.5:32b | ABCD | 대기(주말 예정) |

각 세션이 끝나면 이 문서에 세션 항목을 추가하고, `runs/`·`run_logs/`·`results/`를 함께 커밋한다.
