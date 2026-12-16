# V9.1 보완 실험 킷 — 집 PC 실행 안내

이 폴더(`paper/eval/review/supp/`)와 같은 브랜치의 문서를 집 PC로 받아 실행하면 됩니다.
**모델 호출은 이 환경에서 하지 않았습니다.** 여기서는 실행용 코드·사전고정 문서·검증만 만들었고,
실제 판정은 집 PC Ollama에서 돌립니다. API 비용은 0원입니다.

- 브랜치: `exp/v9.1-supplementary` (기준 `paper/affiliation-independent-v9.1`, `b967279`)
- 사전고정 문서: `paper/eval/review/V9_1_SUPPLEMENTARY_PREREGISTRATION.md` (가설·지표·Holm·중단 규칙)
- 공개 데이터 조사: `paper/eval/review/V9_1_PUBLIC_DATA_CANDIDATES.md`

## 1. 준비 (한 번만)

```bat
REM 저장소 루트에서
git fetch origin
git checkout exp/v9.1-supplementary
git pull

ollama pull gemma4:12b
ollama pull gemma4:26b
ollama pull qwen2.5:32b
REM 대체 모델이 필요할 때만
ollama pull llama3.1:8b
```

- 디스크 여유 12GB 이상, 실행 중 다른 모델을 쓰지 마세요(6GB GPU·32GB RAM이라 큰 모델은
  RAM으로 내려갑니다).
- `python`이 없으면 `py -X utf8`로 바꿔 쓰면 됩니다.

## 2. 실행 순서

가장 간단한 방법은 한 방 실행 파일입니다.

```bat
paper\eval\review\supp\run_supp_pc.bat preflight   REM 기계·Ollama·모델 스냅샷 + 모델 존재 확인
paper\eval\review\supp\run_supp_pc.bat dry         REM 314건 재구성 + 기존 실행 대조(모델 호출 없음)
paper\eval\review\supp\run_supp_pc.bat             REM 사전고정 3종: gemma4:12b → gemma4:26b → qwen2.5:32b
```

개별로 돌릴 때(권장: 밤에 한 모델씩):

```bat
python -X utf8 paper\eval\review\supp\run_supp_local_raters.py --models gemma4:12b
python -X utf8 paper\eval\review\supp\validate_supp_local_raters.py
python -X utf8 paper\eval\review\supp\analyze_supp_models.py
```

새 시드 재현 세트(2순위, §2.2 참고):

```bat
paper\eval\review\supp\run_supp_pc.bat seed
REM 또는
python -X utf8 paper\eval\review\supp\gen_supp_seed_cases.py
python -X utf8 paper\eval\review\supp\run_supp_local_raters.py ^
    --cases-dir paper\eval\review\cases_supp\seed_20261217 --models gemma4:12b
python -X utf8 paper\eval\review\supp\evaluate_supp_seed.py
```

### 중단되면

같은 명령을 다시 실행하면 저장된 배치부터 이어서 합니다(배치마다 체크포인트). 모델을 바꿔야 하면
`--models`만 바꾸면 되고, 이미 끝난 모델의 배치는 그대로 재사용됩니다.

## 3. 예상 소요 (기존 실측 기반)

같은 조건(314건, 10건 배치, 32회 요청)으로 잰 값입니다.

| 모델 | 기존 실측 | 이 PC 예상 |
|---|---:|---|
| `deepseek-r1-16k` 8.2B (GPU 상주) | 24분 (10.88 tok/s) | 참고값 |
| `qwen14b-16k` 14.8B (VRAM 초과) | 81분 (1.99 tok/s) | 참고값 |
| `gemma4:12b` | — | 0.7~1.7시간 |
| `gemma4:26b` (MoE, 활성 3.8B) | — | 0.5~1.5시간 |
| `qwen2.5:32b` (20GB dense) | — | 2~6시간 |
| `llama3.1:8b` (대체) | — | 0.4~0.6시간 |

총 **4~9시간**(야간 1회). 첫 배치가 끝나면 스크립트가 남은 시간을 실측으로 다시 계산해 출력합니다.
그 숫자가 위 표보다 크게 나오면 그 모델은 중단하고 다음 모델로 넘어가면 됩니다(사전고정 문서 §3의
실패 규칙에 따라 "완료되지 않은 모델"로 기록됩니다).

## 4. 산출물

| 경로 | 내용 |
|---|---|
| `paper/eval/review/cases/rater_results/v9_1_supp_models/rater_<key>.json` | 모델별 판정(240+74), 매 배치마다 갱신 |
| `.../v9_1_supp_models/audit/<key>/batch_XXX.json` | 요청 원문·응답 원문·입력 해시·소요시간 |
| `.../v9_1_supp_models/audit/<key>/run_plan.json` | 모델 digest, 옵션, 순서 키, 프롬프트 해시 |
| `.../v9_1_supp_models/audit/failures/` | 두 번 실패한 배치의 원문(재판정하지 않음) |
| `.../v9_1_supp_models/validation_report.json` | 요청·응답·내보내기 검증 결과 |
| `paper/eval/review/results/v9_1_supp_models/supp_analysis.{json,md}` | R0/R1/R2·gpt-5.5 대비 정확도, McNemar, κ |
| `paper/eval/review/results/v9_1_supp_models/pc_env.json` | RAM·GPU·Ollama 버전·모델 digest |
| `paper/eval/review/cases_supp/seed_20261217/` | 새 시드 세트(정답 파일은 잠금, 해시만 커밋) |
| `paper/eval/review/results/v9_1_supp_seed/seed_analysis.{json,md}` | 새 시드에서의 규칙·모델 성적 |

## 5. 이 환경에서 확인한 것

- `--dry-run`: 314건을 현재 저장소 파일에서 다시 만들어 **기존 qwen·deepseek 실행의 요청 32개와
  건별로 대조해 전부 일치**했습니다(ID 집합 동일, 사실 불일치 0, 시스템 프롬프트 동일).
- `pytest -q paper/eval/review/supp/test_supp_kit.py`: **16 passed** (가짜 Ollama로 전송·감사·재개·
  내보내기·검증·분석 경로를 네트워크 없이 시험).
- `analyze_supp_models.py`: 이미 있는 qwen/deepseek 결과로 돌려 V9 표 5 수치를 그대로 재현
  (R0 182, R1 259, R2 282, gpt-5.5 213/294).
- `gen_supp_seed_cases.py`: 재현성 확인용 시드(7)로만 시험 생성했고, **사전고정 시드 20261217은
  만들지 않았습니다.** 시험 결과 150+90+74=314, 정답 파일 해시 7종 생성 확인.
- 원본 동결 자산(`cases/*.json`, 블라인드 시트, `blind_key*.json`)은 수정하지 않았습니다.

## 6. 알아 둘 점

- **`run_ai_blind_raters.py`는 지금 상태로는 재사용할 수 없습니다.** 이 스크립트는 HTML(240건) +
  복잡 청구 CSV(74건)를 합쳐 314건을 만드는데, 저장소의 `review_blind.html`이 나중에 3시트
  기준(`ba8fa95bcf83`)으로 다시 생성되면서 74건이 HTML에 이미 들어가 있습니다. 그래서 기존 함수는
  388건이 되어 `assert len(rows) == 314`에서 실패합니다(직접 확인). 새 러너는 이 중복을 피해
  314건을 만들고, 위 5절의 대조로 "예전 실행과 같은 사례"임을 증명합니다.
- 입력 해시는 **실행한 체크아웃 기준**입니다. Windows에서 CRLF로 체크아웃하면 이 Linux 체크아웃과
  해시가 다릅니다(원고 §3.3이 이미 이 차이를 설명합니다). 대조는 해시가 아니라 건별 사실로 합니다.
- 사전고정 시드·생성기는 공개라서 정답을 재생성할 수 있습니다. 그래서 새 시드 세트는 **정답 파일을
  커밋하지 않고 SHA-256만** `MANIFEST.json`에 남기고, 분석이 잠긴 뒤에 공개하는 방식으로 만들었습니다.

## 7. 확정이 필요한 결정 (사전고정 문서 §10)

1. 실행 여부(밤새 PC 점유, 공개 브랜치에 약 2MB 추가).
2. 모델 3종 확정 또는 `qwen2.5:32b` 교체(2~6시간이 부담이면).
3. 원고 반영 위치: (추천) §8.2·§9의 "모델 의존성" 주의점 보강, 아니면 부록 표만.
4. 새 시드 세트를 돌릴지(규칙군 검정력이 거의 없다는 점을 감안).
