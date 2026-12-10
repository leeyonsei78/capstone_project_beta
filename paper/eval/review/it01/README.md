# V_IT_01 실험 키트 (폐쇄망 로컬 LLM)

외부 API 없이 집 PC의 Ollama만으로 돌리는 실험입니다. 사람 평가자는 쓰지 않습니다. 파이썬 표준 라이브러리만 쓰므로 추가 설치가 필요 없습니다.

## 0. 넣는 위치

이 폴더를 저장소의 `paper/eval/review/it01/`에 둡니다. 모든 명령은 **저장소 루트**에서 실행합니다.

## 1. 실행 전 고정 (한 번만)

```
python -X utf8 paper/eval/review/it01/prepare_it01.py      # inputs/ 재생성(이미 들어 있음, 같은 결과가 나와야 함)
python -X utf8 paper/eval/review/it01/run_it01.py --list   # 설치된 모델 확인
```
1. `PREREGISTRATION.md` 4절 규칙대로 **평가 모델 3개 이상**(소형·중형·대형 각 1개 이상)과 **바꿔쓰기 모델 1개**(평가에 쓰지 않음)를 고르고 6절 "고정 기록"을 채웁니다.
   평가 모델 이름은 `selected_models.txt`에 한 줄에 하나씩 적습니다. 이 파일이 없거나 3개 미만이면 실행기가 멈춥니다.
2. `git add paper/eval/review/it01 && git commit -m "it01: preregistration"` 후 커밋 해시를 6절에 적고 한 번 더 커밋합니다.

## 1-1. 기계학습 기준선 (LLM 불필요, scikit-learn 필요)

```
python -X utf8 paper/eval/review/it01/ml_baseline_it01.py
```
dev로 학습한 TF-IDF+로지스틱 회귀(ML-T: 문장만, ML-TF: 문장+규칙 플래그)를 보류 세트에서 시험합니다. heldout2를 만든 뒤 한 번 더 실행하면 heldout2 결과도 붙습니다.

## 1-2. 두 번째 보류 세트 만들기 (바꿔쓰기 모델 사용)

```
python -X utf8 paper/eval/review/it01/make_heldout2.py --paraphraser <바꿔쓰기 모델> --dry-run 5   # 미리 보기
python -X utf8 paper/eval/review/it01/make_heldout2.py --paraphraser <바꿔쓰기 모델>              # 224건 생성(이어하기 가능)
```
만든 뒤 `inputs/heldout2/`를 커밋하고, `prepare_it01.py`는 다시 실행하지 않아도 됩니다.

## 2. 시간 측정

```
python -X utf8 paper/eval/review/it01/run_it01.py --models <모델> --probe 5
```
한 건에 걸리는 시간 × 약 2,470건이 모델당 전체 시간입니다(단계 A 718, B 808, C 314, D 628).

## 3. 실행

```
python -X utf8 paper/eval/review/it01/run_it01.py --models <모델1>,<모델2> --stage A
python -X utf8 paper/eval/review/it01/run_it01.py --models <모델1>,<모델2> --stage B
python -X utf8 paper/eval/review/it01/run_it01.py --models <모델1>,<모델2> --stage C
python -X utf8 paper/eval/review/it01/run_it01.py --models <모델1>,<모델2> --stage D   # heldout2 (만든 뒤)
```
* 사고형 모델(deepseek-r1, qwen3 사고 모드 등)은 `--num-predict 4096`을 붙입니다.
* 중단돼도 같은 명령을 다시 실행하면 이어서 합니다.
* 실행 중에 Ollama 모델을 업데이트(pull)하지 마세요. digest가 바뀌면 경고가 나옵니다.
* `--limit N`은 시험용이며 결과가 `runs_test/`에 저장되어 분석에서 빠집니다.

## 4. 분석

```
python -X utf8 paper/eval/review/it01/analyze_it01.py
```
`results/it01_results.json`, `results/it01_results.md`가 생깁니다.

```
python -X utf8 paper/eval/review/it01/runlog_it01.py
```
실행 원문의 건수·판정 불가·SHA-256과 실행 환경을 `results/run_inventory.md`로 정리합니다. 세션마다 `RUN_LOG.md`에 수행 기록을 추가하고 `runs/`, `run_logs/`, `results/`를 함께 커밋합니다. 원고 V_IT_01의 [기입] 표는 이 파일의 값으로 채웁니다.

## 5. 파일

| 파일 | 내용 |
|---|---|
| `inputs/heldout/` | 보류 세트 블라인드 CSV, 정답이 든 `heldout_cases.json`·`heldout_blind_key.json` |
| `inputs/inj_pairs_*.csv`, `inj_pairs_key.json` | 인젝션 짝 90건 |
| `inputs/rule_flags_*.json` | 규칙 발동 결과(정답 없음, RI 조건 입력) |
| `inputs/inputs_manifest.json` | 입력과 스크립트 SHA-256 |
| `runs/<모델>/` | 판정 원문(jsonl)과 실행 환경 기록(manifest.json) |

실행기는 정답 파일을 읽지 않습니다. localhost 이외 주소는 거부합니다.

## 재현성 검증과 심사 대응

```
python -X utf8 paper/eval/review/it01/verify_it01.py      # results/verification_report.{md,json}, 실패가 있으면 종료 코드 1
```
입력·코드가 사전 고정 커밋 이후 바뀌지 않았는지, 실행 기록이 일관된지, 분석이 저장된 결과와 바이트 단위로 같게 재현되는지, 사전 고정이 실행보다 앞섰는지를 모델 호출 없이 확인한다. 예상 심사 질문별 근거 위치와 답변 요지는 `REVIEWER_FAQ.md`, 실행 사실은 `RUN_LOG.md`에 있다.
