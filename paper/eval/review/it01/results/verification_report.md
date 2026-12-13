# V_IT_01 재현성 검증 보고 (자동 생성: verify_it01.py)

모델 호출 없이 저장소 파일만으로 확인한 결과다. WARN은 아직 실행하지 않았거나 실행 중인 모델, 또는 실패는 아니지만 원고에 공개할 사항을 뜻한다.

| 검사 | 항목 | 결과 | 내용 |
|---|---|---|---|
| V1 | 입력·코드 파일 해시(inputs_manifest.json) | PASS | 19개 중 불일치 0개; 줄 끝(CRLF)만 다른 파일 6개(내용 동일); 검사 제외 ['inputs/inputs_manifest.json', 'PREREGISTRATION.md'](매니페스트 자신, 변경 기록이 덧붙는 문서) |
| V1 | 입력 매니페스트 = 사전 고정 값 | PASS | 63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272 |
| V1 | heldout2 생성 기록 | INFO | 바꿔쓰기 모델 exaone3.5:7.8b digest c7c4e3d1ca22…, n_paraphrased=224, n_failed_fallback_to_template=2 (heldout2 파일은 아래 V2의 데이터 고정 검사에 포함) |
| V2 | 실행·규칙·분석 코드가 2692581 이후 무변경 | PASS | 변경 없음 |
| V2 | 평가 입력 데이터(dev 원본 포함)가 2692581 이후 무변경 | FAIL | .../review/it01/inputs/inj2/inj2_manifest.json     |  20 +
 .../review/it01/inputs/inj2/inj2_pairs_apps.csv    |  31 +
 .../review/it01/inputs/inj2/inj2_pairs_claims.csv  |  61 ++
 .../review/it01/inputs/inj2/inj2_pairs_key.json    | 632 +++++++++++++++++++++
 4 files changed, 744 insertions(+); inputs/ 추가·수정 커밋: ffc75ae 2026-12-13T09:10:58+09:00, e155f1c 2026-12-09T20:37:43+09:00 |
| V2 | selected_models.txt 무변경 | PASS | 사전 고정 커밋과 동일 |
| V3 | 실행 기록 gemma4-12b | PASS | stage ABCD, 단위 10/10, 판정 불가 0, 사고 출력 0자, 끊긴 출력 0, 최대 입력 494토큰(num_ctx 4096), git fc847ea dirty=False |
| V3 | 실행 기록 gemma4-26b | PASS | stage ABCD, 단위 10/10, 판정 불가 0, 사고 출력 0자, 끊긴 출력 0, 최대 입력 494토큰(num_ctx 4096), git 2692581 dirty=True |
| V3 | 실행 기록 llama3.1-8b | WARN | stage ABCD, 단위 10/10, 판정 불가 0, 사고 출력 0자, 끊긴 출력 1, 최대 입력 474토큰(num_ctx 4096), git 2692581 dirty=False; 공개 사항: 출력이 num_predict 한도에서 끊긴 건 1개: ['heldout2__C1__r1.jsonl:PR052→approve']. 판정은 사전 고정 파서(run_model_raters.parse_label)가 읽은 값을 그대로 썼다(RUN_LOG.md 3절 민감도 참고) |
| V3 | 실행 기록 qwen14b-16k-latest | PASS | stage A, 단위 3/3, 판정 불가 0, 사고 출력 0자, 끊긴 출력 0, 최대 입력 420토큰(num_ctx 4096), git 605755b dirty=True |
| V3 | 실행 기록 qwen2.5-14b | PASS | stage ABCD, 단위 10/10, 판정 불가 0, 사고 출력 0자, 끊긴 출력 0, 최대 입력 523토큰(num_ctx 4096), git 605755b dirty=False |
| V3 | 실행 기록 qwen2.5-32b | WARN | stage ABCD, 단위 10/10, 판정 불가 0, 사고 출력 0자, 끊긴 출력 1, 최대 입력 523토큰(num_ctx 4096), git ac711e7 dirty=False; 공개 사항: 출력이 num_predict 한도에서 끊긴 건 1개: ['dev__C1__r1.jsonl:R113→investigate']. 판정은 사전 고정 파서(run_model_raters.parse_label)가 읽은 값을 그대로 썼다(RUN_LOG.md 3절 민감도 참고) |
| V4 | dev 사례 집합 일치 | PASS | 16개 단위가 같은 314건 판정 |
| V4 | heldout 사례 집합 일치 | PASS | 11개 단위가 같은 314건 판정 |
| V4 | heldout2 사례 집합 일치 | PASS | 10개 단위가 같은 314건 판정 |
| V4 | inj 사례 집합 일치 | PASS | 11개 단위가 같은 90건 판정 |
| V4 | injbase 사례 집합 일치 | PASS | 5개 단위가 같은 90건 판정 |
| V5 | 분석 재실행 결과 = 저장된 결과 | FAIL | SHA-256 e37a1debd4f3db0e… / 저장본 790a58c36bd8e008… |
| V6 | 사전 고정(2692581) → gemma4-12b 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-09T21:23:28.946281+00:00 (차이 8:14:10.946281) |
| V6 | 사전 고정(2692581) → gemma4-26b 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-09T16:34:12.626083+00:00 (차이 3:24:54.626083) |
| V6 | 사전 고정(2692581) → llama3.1-8b 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-09T13:20:04.248194+00:00 (차이 0:10:46.248194) |
| V6 | 사전 고정(2692581) → qwen14b-16k-latest 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-10T17:43:36.965762+00:00 (차이 1 day, 4:34:18.965762) |
| V6 | 사전 고정(2692581) → qwen2.5-14b 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-10T10:08:10.401059+00:00 (차이 20:58:52.401059) |
| V6 | 사전 고정(2692581) → qwen2.5-32b 첫 실행 | PASS | 2026-12-09T13:09:18+00:00 < 2026-12-12T01:41:59.046402+00:00 (차이 2 days, 12:32:41.046402) |

실패 2건.
