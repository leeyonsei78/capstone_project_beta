# V_IT_01 Q1 추가 실험(v2) 실행 안내 — PC에서 할 일

사전 고정 문서: `../PREREGISTRATION_v2.md`. 이 폴더(`q1v2/`)의 파일과 입력은 사전 고정 커밋으로 push되어 있다.
모든 명령은 **저장소 루트**에서 실행한다(Windows PowerShell 예시). 폐쇄망 가정: localhost Ollama만 호출한다.

## 0. 준비

```powershell
git pull
git status --short                 # 추적 중인 파일 변경 0건이어야 함(git_dirty:false 기록용)
python -X utf8 paper\eval\review\it01\q1v2\run_it01v2.py --list
python -m pytest paper\eval\review\it01\q1v2\test_q1v2.py -q
```

- 기존 v1과 같은 PC·Ollama(0.40.21)·같은 모델 digest를 쓴다. 실행 중 Ollama 업데이트·모델 재pull 금지.
- v2 결과는 `q1v2/runs/`, `q1v2/results/`에만 생긴다. v1 `it01/runs/`, `it01/results/it01_results.*`는 건드리지 않는다.

## 1. 바꿔쓰기 버전 생성 (실험 1, 1회, 약 15~40분)

```powershell
python -X utf8 paper\eval\review\it01\q1v2\make_text_v2_paraphrase.py --paraphraser exaone3.5:7.8b --dry-run 5   # 미리 보기
python -X utf8 paper\eval\review\it01\q1v2\make_text_v2_paraphrase.py --paraphraser exaone3.5:7.8b            # 360건, 이어하기 가능
```

- 결과: `q1v2/inputs/textv2p/`(360건, `textv2p_manifest.json`에 실패→원문 대체 건수와 파일 해시 기록).
- 실패가 많아도 프로토콜대로 진행한다(건수를 원고에 보고). 사람 확인은 하지 않는다.

## 2. 실행 (순서 고정, 총 약 18~19시간 — v1 실측 건당 중앙값 기준)

| 단계 | 명령 | 모델 | 호출/모델 | 예상(중앙값 기준) |
|---|---|---|---:|---|
| T | `python -X utf8 paper\eval\review\it01\q1v2\run_it01v2.py --stage T --models gemma4:12b,gemma4:26b,qwen2.5:32b --num-ctx 4096` | 3 | 720 | gemma4:12b 약 1.5h, gemma4:26b 약 1.2h, qwen2.5:32b 약 5.0h (합 약 7.7h) |
| I | `python -X utf8 paper\eval\review\it01\q1v2\run_it01v2.py --stage I --models gemma4:12b,gemma4:26b,qwen2.5:32b,llama3.1:8b --num-ctx 4096` | 4 | 750 | gemma4:12b 약 1.6h, gemma4:26b 약 1.3h, qwen2.5:32b 약 5.1h, llama3.1:8b 약 1.0h (합 약 8.9h) |
| S | `python -X utf8 paper\eval\review\it01\q1v2\run_it01v2.py --stage S --models gemma4:12b --num-ctx 4096` | 1 | 628 | 약 1.3h |

예상 시간은 v1 실행의 건당 중앙값(gemma4:12b 7.46s, gemma4:26b 6.17s, qwen2.5:32b 24.68s, llama3.1:8b 4.63s)에 호출 수를 곱한 값이다.
첫 모델 적재·재시작·파싱 실패 재시도는 별도다. qwen2.5:32b가 가장 길므로(단계 T 약 5h, I 약 5h) 밤 시간에 따로 돌려도 된다.
각 단계는 중단해도 같은 명령을 다시 실행하면 끝난 판정을 건너뛴다.

- 단계 T: textv2 360건 C1, textv2p 360건 C1 (모델당 720호출).
- 단계 I: inj3 150건 × C1·P1·D1 + inj3base 150건 × P1·D1 (모델당 750호출). GATE는 분석기가 계산(추가 호출 없음).
- 단계 S: seedA 314건 + seedB 314건, gemma4:12b C1 각각.
- 시간 측정만 하려면 `--probe 5`(저장 안 함). 시험 실행은 `--limit N`(`q1v2/runs_test/`에 저장, 분석 제외).
- 단계별 허용 모델은 사전 고정으로 코드가 강제한다(exaone3.5:7.8b·범위 밖 모델은 거부).

실행 후 확인:

```powershell
# 각 결과 jsonl 건수·판정 불가·사고 출력 확인 (콘솔 마지막 줄)
# 예: -> textv2__C1__r1.jsonl: 360 records, unparsed/error 0, thinking 0자
```

단계별 기대 건수: textv2 360, textv2p 360, inj3 150, inj3base 150, seedA 314, seedB 314.

## 3. 분석 (모델 호출 없음)

```powershell
python -X utf8 paper\eval\review\it01\q1v2\analyze_it01v2.py
```

결과 파일:
- `q1v2/results/q1v2_text_results.{md,json}` — 실험 1 (표·H12~H15 판정)
- `q1v2/results/q1v2_inj_results.{md,json}` — 실험 2 (표·H16~H19 판정)
- `q1v2/results/q1v2_seed_results.{md,json}` — 실험 6 (표·H21~H22 판정)

분석에는 scikit-learn이 필요하다(v1 `ml_baseline_it01.py`와 같은 설정·같은 의존성). 결과 파일, `q1v2/runs/`, `q1v2/inputs/textv2p/`를 함께 커밋·push하고
`PREREGISTRATION_v2.md` 9절 "고정 기록"과 10절 "변경 기록"에 실행 사실을 적는다.

## 4. 사후 탐색 분석 3·4·5 (이미 계산 완료, PC에서 다시 돌릴 필요 없음)

v1 원자료만 쓴 모델 호출 없는 탐색 분석이다. 결과는 `it01/results/explore_q1_workload.*`, `explore_q1_inj_k1.*`, `explore_q1_apps_ml.*`에 이미 들어 있다.
다시 계산하려면(선택):

```powershell
python -X utf8 paper\eval\review\it01\q1v2\explore_q1_workload.py
python -X utf8 paper\eval\review\it01\q1v2\explore_q1_inj_k1.py
python -X utf8 paper\eval\review\it01\q1v2\explore_q1_apps_ml.py
```
