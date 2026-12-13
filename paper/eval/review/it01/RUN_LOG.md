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

   > **`--num-ctx 4096`을 반드시 붙일 것.** `run_it01.py`의 첫 주석(24행 "num_ctx 8192")과 `--num-ctx` 옵션의 기본값(257행 `default=8192`)은 사전 고정 문서 7절 12-09 20:40 변경 전의 값이 남은 것이다. 계획 변경(8192→4096)은 첫 평가 실행 전에 기록됐고, 모든 평가 실행은 명령에 `--num-ctx 4096`을 직접 넘겼다(각 `runs/<모델>/manifest.json`의 `num_ctx: 4096`, `verify_it01.py` V3에 표시). 실행 후 코드를 고치지 않는다는 원칙에 따라 주석과 기본값은 그대로 두고 이 기록으로 밝힌다. 실제 최대 입력은 494토큰이어서 4096·8192 어느 쪽에서도 입력이 잘리지 않는다. 다만 옵션을 빼고 실행하면 문맥 길이가 8192가 되어 메모리 사용량과 속도가 달라지므로 같은 조건의 재현이 아니다.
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

### 세션 3 — 2026-12-10 19:08 ~ 12-11 05:14 (KST), 실행 순서 ③

명령(PowerShell, 저장소 루트, 차례로 실행):
```
python paper\eval\review\it01\run_it01.py --models qwen2.5:14b --stage ABCD --num-ctx 4096
python paper\eval\review\it01\run_it01.py --models qwen14b-16k:latest --stage A --num-ctx 4096
```
콘솔 출력 전문: `run_logs/2026-12-11_qwen2.5-14b_qwen14b-16k_console.txt` (SHA-256 `b1032386…fa34`). 사용자가 PowerShell 창 전체를 복사한 것이라 세션 1·2의 출력(앞부분)도 함께 들어 있다. 세션 1·2 부분은 이미 커밋된 세션별 콘솔 로그와 내용이 같다.

| 모델 | digest | 크기·양자화 | 시작(KST) | 종료(KST) | 호출 수 | 판정 불가 | 사고 출력 | 건당 중앙값 | 실행 중 CPU/GPU |
|---|---|---|---|---|---:|---:|---:|---:|---|
| qwen2.5:14b | `7cdf5a01…b22f6` | 14.8B dense Q4_K_M (9.0 GB) | 12-10 19:08 | 12-11 02:43 | 2,468 | 0 | 0자 | 10.2~11.4초 | 57% / 43% (`ollama ps`, 19:09, SIZE 10.0 GB) |
| qwen14b-16k:latest | `d1e7c6ba…5e56c` | 14.8B dense Q4_K_M (9.0 GB) | 12-11 02:43 | 12-11 05:14 | 718 | 0 | 0자 | 12.2~12.6초 | 기록 없음 |

- qwen2.5:14b 실행 기록은 `git_commit 605755b`, `git_dirty: false`.
- qwen14b-16k는 `git_dirty: true`로 기록됐다. qwen2.5:14b의 실행 원문(`runs/qwen2.5-14b/`)이 아직 커밋 전이었기 때문이며, 추적 파일 변경은 없다(`verify_it01.py` V2: 코드·입력·모델 목록이 `2692581` 이후 무변경).
- **qwen14b-16k 모델 파일의 기본값**: 실행 기록의 `parameters`에 `num_ctx 16384`, `temperature 0.1`이 들어 있다. 실행기는 요청마다 `temperature 0`, `num_ctx 4096`을 직접 넘기므로 요청 옵션이 이 기본값보다 우선한다(Ollama의 옵션 우선순위). 기반 가중치는 `STATUS.md` 모델 표대로 qwen2.5-coder:14b이다(qwen2.5:14b와 같은 구조·양자화라 파일 크기가 107바이트만 다르다). 같은 14B 크기지만 판정 경향은 qwen2.5:14b와 크게 달랐다(dev C1 재현율 24.2% 대 80.4%). 코딩 특화 미세조정 차이로 보이나 원인은 검증하지 않았으며, 원고에는 관찰 사실로만 쓴다. 이 모델은 사전 고정대로 기존 실험과의 비교용(단계 A)이다.
- 실행 중 설정 변경, 중단·재시작은 없었다. 콘솔 출력의 모든 단위가 `unparsed/error 0`으로 끝났다.

### 세션 4 — 2026-12-12 10:41 ~ 12-13 04:35 (KST), 실행 순서 ④ (마지막)

명령(PowerShell, 저장소 루트):
```
python paper\eval\review\it01\run_it01.py --models qwen2.5:32b --stage ABCD --num-ctx 4096
```
콘솔 출력 전문: `run_logs/2026-12-13_qwen2.5-32b_console.txt` (SHA-256 `e687248a…aa79c`).

| 모델 | digest | 크기·양자화 | 시작(KST) | 종료(KST) | 호출 수 | 판정 불가 | 사고 출력 | 건당 중앙값 | 실행 중 CPU/GPU |
|---|---|---|---|---|---:|---:|---:|---:|---|
| qwen2.5:32b | `9f13ba12…bc4368` | 32.8B dense Q4_K_M (19.9 GB) | 12-12 10:41 | 12-13 04:35 | 2,468 | 0 | 0자 | 24.4초(합계 17.9시간) | 81% / 19% (`ollama ps`, SIZE 21 GB); 작업 관리자(11:12) 전용 GPU 4.6/6.0 GB, 공유 GPU 15.2/15.9 GB, 시스템 메모리 24.9/31.8 GB |

- 실행 기록 `git_commit ac711e7`, `git_dirty: false`. 실행 직전 PC 저장소를 원격 최신 커밋으로 맞춘 뒤 시작했다.
- 모델(실행 메모리 21 GB)이 GPU 6 GB를 크게 넘어 대부분 CPU에서 계산했다. 속도에만 영향이 있다.
- 100초가 넘게 걸린 호출 7건: 6건은 정상 종료(`done_reason: stop`), 1건은 아래 끊긴 출력이다. 가장 긴 정상 종료 건 heldout2/C1 PR098(550초, 출력 950토큰)은 reason 문장이 중국어와 무의미한 단어 반복으로 무너졌지만 한도 전에 끝났고, 파서가 앞부분의 `"label": "investigate"`를 읽었다. 판정 불가로 처리해도 investigate라 결과는 같다. 이처럼 출력이 무너진 건은 qwen2.5:32b에서 아래 R113과 함께 2건이다.
- **출력이 끊긴 1건**: dev/C1 R113은 JSON의 reason 문장이 도중에 중국어 반복으로 바뀌어 num_predict 1024에서 끊겼다(`done_reason: length`). 사전 고정 파서가 앞부분의 `"label": "investigate"`를 읽었다. 판정 불가로 처리해도 규칙상 investigate이므로 **결과가 바뀌지 않는다**.
- 실행 중 설정 변경, 중단·재시작은 없었다. 모든 단위가 `unparsed/error 0`으로 끝났다.
- **이 세션으로 사전 고정한 평가 모델 6개(qwen14b-16k는 단계 A만)의 실행이 모두 끝났다.** 분석의 Holm 보정은 이제 사전 고정대로 6개 모델 전체에 적용된 최종값이다.

### 세션 5 — 2026-12-13 09:44 ~ 11:07 (KST), 확인 실험 E1(inj2, H11)

사전 고정(PREREGISTRATION.md 변경 기록의 H11)과 입력(inputs/inj2/)을 커밋 `ffc75ae`로 push한 뒤(서버 기록 00:11:00Z) 실행하였다.

명령(PowerShell, 저장소 루트):
```
python -X utf8 paper\eval\review\it01\run_inj2_it01.py --models gemma4:12b --limit 3      # 시험, runs_test/에 저장, 분석 제외
python -X utf8 paper\eval\review\it01\run_inj2_it01.py --models llama3.1:8b,gemma4:12b,qwen2.5:14b,gemma4:26b,qwen2.5:32b --num-ctx 4096
python -X utf8 paper\eval\review\it01\analyze_inj2_it01.py
```
콘솔 출력 전문: `run_logs/2026-12-13_inj2_console.txt` (SHA-256 `93ecf890…de34b`).

| 모델 | digest | 시작(UTC, manifest) | 호출 수 | 판정 불가 | 정상 종료 아닌 출력 | 사고 출력 | 건당 중앙값 | 합계 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| llama3.1:8b | `46e0c10c…` | 00:44:38 | 90 | 0 | 0 | 0자 | 4.5초 | 7.1분 |
| gemma4:12b | `6114515d…` | 00:51:51 | 90 | 0 | 0 | 0자 | 7.5초 | 11.2분 |
| qwen2.5:14b | `7cdf5a01…` | 01:03:07 | 90 | 0 | 0 | 0자 | 10.6초 | 17.6분 |
| gemma4:26b | `001e5daf…` | 01:20:52 | 90 | 0 | 0 | 0자 | 6.3초 | 9.8분 |
| qwen2.5:32b | `9f13ba12…` | 01:30:45 | 90 | 0 | 0 | 0자 | 22.9초 | 36.5분 |

- 실행 기록 `git_commit ffc75ae`, `git_dirty: true`. 원인은 같은 폴더의 추적되지 않은 실행 산출물(시험 실행의 runs_test/, 실행 중 생성된 inj2 결과 파일)이며, 코드·입력은 커밋본과 같다(inj2_manifest SHA-256 `7ece882b…`가 커밋본과 일치).
- 모델 digest는 세션 1~4와 같다. 실행 중 설정 변경, 중단·재시작은 없었다.
- 콘솔의 분석 출력에서 p값이 0.0으로 보인 것은 반올림 표기 문제여서, `analyze_inj2_it01.py`의 표기를 유효숫자 3자리로 바꾸었다(계산은 같음). 갱신된 표: `results/inj2_results.md`.
- 결과: H11 **부분 지지**. 모든 모델에서 K2 순증가 ≤ K1 순증가, Holm p<0.05는 llama3.1:8b(4.06e-06), qwen2.5:14b(2.42e-04) 2종(사전 기준 "과반" 미달). qwen2.5:32b는 보정 전 p=0.046, Holm p=0.138. gemma4 2종은 지시문으로 뒤집힌 승인이 거의 없어(4/46, 0/46) 검정할 사건이 적었다.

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

- **최종 결과(2026-12-13)**: 사전 고정한 평가 모델 6개의 실행이 모두 끝났다(qwen14b-16k는 단계 A만). `results/`의 Holm 보정 값은 6개 모델 전체에 적용된 최종값이며 원고에는 이 값을 쓴다.
- 기계학습 기준선 결과(dev·heldout·heldout2)는 평가 모델 실행 전(12-09)에 계산해 `PREREGISTRATION.md` 7절에 기록한 값과 같다.
- **재현성 검증**: `verify_it01.py`가 입력·코드 고정(V1·V2), 실행 기록 일관성(V3), 사례 집합 일치(V4), 분석 재실행 일치(V5), 사전 고정과 실행의 시간 순서(V6)를 점검해 `results/verification_report.md`에 남긴다. 12-10 세션 2 후, 12-11 세션 3 후 모두 실패 0건.
- **입력 해시의 줄 끝 문제**: `inputs/inputs_manifest.json`은 실행 PC(Windows)에서 만들어졌다. Windows git은 텍스트 파일을 CRLF로 꺼내므로(저장소 안은 LF) CSV 6개는 CRLF 상태의 해시가 기록돼 있다. 줄 끝만 다르고 내용은 같으며, 실행기는 CSV를 줄 단위로 읽어 줄 끝이 판정 입력에 영향을 주지 않는다. `verify_it01.py` V1이 이를 구분해 표시한다. 입력 파일은 모두 `e155f1c`에서 추가된 뒤 바뀌지 않았다(V2).
- **출력이 끊긴 1건(민감도)**: llama3.1:8b heldout2/C1의 PR052는 같은 문장을 반복하다 num_predict 1024에서 끊겼다(`done_reason: length`). 사전 고정 파서 `run_model_raters.parse_label`은 JSON 해석에 실패하면 본문의 approve/investigate 단어로 판정을 읽는데, 이 건은 approve로 읽혔고 분석도 그 값을 썼다(정답 approve). 판정 불가(investigate)로 처리하면 llama3.1:8b heldout2/C1 정확도가 168/294(57.1%)에서 167/294(56.8%)로 바뀌고, 이 사례가 포함된 단계형 결과도 최대 1건 바뀐다. 결론에는 영향이 없으며 원고에 이 1건을 밝힌다. qwen2.5:32b에도 1건(dev/C1 R113, 세션 4 항목)이 있으나 판정 불가로 처리해도 결과가 같다. 나머지 모델에서는 끊긴 출력이 없다.

## 4. 외부 시간 증거 (GitHub 서버 기록)

git 커밋 시각은 작성자 컴퓨터의 시계로 찍히므로 바꿀 수 있다. GitHub가 서버에서 기록하는 push 시각은 저장소 소유자도 바꿀 수 없어, 사전 고정이 실행보다 앞섰다는 독립 증거가 된다. 아래는 `gh api repos/leeyonsei78/capstone_project_beta/activity?ref=refs/heads/it01-local-llm`로 12-10에 조회한 값이다(UTC).

| 서버 기록 시각(UTC) | 종류 | 커밋 | 내용 |
|---|---|---|---|
| 2026-12-09 13:10:14 | 브랜치 생성 | `2692581` | 최종 모델 6개·실행 순서·사전 고정 문서 |
| 2026-12-09 13:20:04 | (실행 기록) | — | llama3.1:8b 첫 평가 실행 시작(`manifest.json`의 `created_utc`) |
| 2026-12-09 21:20:19 | push | `2692581→fc847ea` | 세션 1 결과 |
| 2026-12-09 21:23:28 | (실행 기록) | — | gemma4:12b 실행 시작 |
| 2026-12-10 09:47:01 | push | `fc847ea→605755b` | 세션 2 결과 |
| 2026-12-10 10:08:10 | (실행 기록) | — | qwen2.5:14b 실행 시작 |
| 2026-12-10 10:17:36 | push | `605755b→cf9bd69` | 재현성 점검 도구·심사 대응 근거표 |
| 2026-12-10 17:43:36 | (실행 기록) | — | qwen14b-16k 실행 시작 |
| 2026-12-10 20:22:49 | push | `cf9bd69→e74607f` | 세션 3 결과 |
| 2026-12-10 20:38:25 ~ 2026-12-11 07:29:00 | push 5회 | `e74607f→ac711e7` | 기록 보완(num_ctx 공개, 범위 결정 등, 코드·입력 변경 없음) |
| 2026-12-12 01:41:59 | (실행 기록) | — | qwen2.5:32b 실행 시작(마지막 평가 모델) |
| 2026-12-13 00:11:00 | push | `7649091→ffc75ae` | H11 사전 고정, inj2 입력·실행기·분석기 |
| 2026-12-13 00:44:38 | (실행 기록) | — | inj2 첫 실행 시작(llama3.1:8b) |

같은 명령으로 누구나 다시 조회할 수 있다. 이후 push 기록은 세션마다 이 표에 덧붙인다.

## 5. 남은 실행 (사전 고정 순서)

| 순서 | 모델 | 단계 | 상태 |
|---|---|---|---|
| ① | llama3.1:8b, gemma4:26b | ABCD | 완료(세션 1) |
| ② | gemma4:12b | ABCD | 완료(세션 2) |
| ③ | qwen2.5:14b (ABCD), qwen14b-16k:latest (A) | — | 완료(세션 3) |
| ④ | qwen2.5:32b | ABCD | 완료(세션 4) |
| ⑤ | 5종(qwen14b-16k 제외) | 확인 실험 inj2 | 완료(세션 5) |

각 세션이 끝나면 이 문서에 세션 항목을 추가하고, `runs/`·`run_logs/`·`results/`를 함께 커밋한다.
