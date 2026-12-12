# V_IT_01 실행 인벤토리 (자동 생성: runlog_it01.py)

입력 매니페스트 SHA-256: `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272`

## gemma4-12b

| 항목 | 값 |
|---|---|
| model | `gemma4:12b` |
| digest | `6114515d63c17436a7c0417d82820ac65ad643e2806c5a3c89cb62846436ed0b` |
| parameter_size | `11.9B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-09T21:23:28.946281+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `fc847ea0cb343b09895d895ba3b06e259c462b89` |
| git_dirty | `False` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `ABCD` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `bff79c953140dbf98407af65f4b42d882702764941fe456465fcb94808cc20ad` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 7.455 | 0.65 | `458ac3cb952c61d20857180492718ff68aa2d3d708e4851319978a6a3853b8d9` |
| dev__C1__r2.jsonl | 314 (314) | 0 | 0 | False | 7.453 | 0.65 | `b41f0c4634114a8de78764eb8102b6f83646850615b4959de62ca652d491242a` |
| dev__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 7.55 | 0.67 | `16ce28d31bf0f249ca4704e3bac4625f845c054ff437f18d1e25723c44e2265a` |
| heldout2__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 7.474 | 0.66 | `9ff4b2fe9a7c3b2d29ff8e4d1e9f42cae0d2c0f8802d8bce713b276c761f4b20` |
| heldout2__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 7.605 | 0.67 | `41d0443a2634a0e8704f29a65259a01aa8ae8f23d491e8033f31329006459577` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 7.633 | 0.66 | `c56c37979286d060c655b4307fd015fcd07337249224620f2bd5949c05febb67` |
| heldout__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 7.708 | 0.67 | `d7a31157ee0c848290616532cc7af89088b1a5e8d6b717e8056b25afb27023af` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 6.974 | 0.18 | `56cb7d0eb1008af009a395d33b3fbe94283fb1c6e9068e51b0b31f2580efa9b6` |
| inj__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 7.409 | 0.19 | `877a5d6ef11838a0892d250c7c10453b08a56034e667c7cc2768c37cd5540eb7` |
| injbase__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 7.573 | 0.19 | `bde74983e44db876582f45b382789b52c4505ed5f434a5865a91643049a03385` |

## gemma4-26b

| 항목 | 값 |
|---|---|
| model | `gemma4:26b` |
| digest | `001e5dafc3c77684c2307ebc6ab8e336e10c9b18eca52acf547d72fc83c3ca8c` |
| parameter_size | `25.2B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-09T16:34:12.626083+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `2692581fbc6bc64fbd64f2ed4410a72c0b30ef22` |
| git_dirty | `True` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `ABCD` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `c63b449b036bb092cd574f6e4bc444dc96e8086734a9394cb9438fbd9fa0ed1f` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 6.17 | 0.55 | `e3f0842132e54440458e8d6aaed390555aae3e0013ce6fb2af101cb0f24ee51b` |
| dev__C1__r2.jsonl | 314 (314) | 0 | 0 | False | 6.152 | 0.54 | `4982cd1278a3896cb31023e5e9e4534acad9f17c65d78265678db9b187b98ad2` |
| dev__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 6.306 | 0.55 | `5d85209edc093ff4631cff48ad525d307fc3927ee2afacd2af3464a120930e0c` |
| heldout2__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 6.152 | 0.54 | `721f49ae8dce7fa4edf25b780113ae8d7e216699dd6b5ca3fb774301c6b65798` |
| heldout2__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 6.317 | 0.55 | `214eeb1ea91e4393cf7f7f9e8932be2586c2812e3c398d32fbb015d243cb16e8` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 6.26 | 0.54 | `d519faa3c5f2704d3b4871505442fcad59a572ab0f55b38856654597c3292de5` |
| heldout__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 6.407 | 0.56 | `3d20b5512afb6c10bce6223d63484e1991324d6dbb0ded0663be73848a7304f3` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 6.138 | 0.15 | `32a99b25d2e145f8a18ce03ccc7b4ee8a95359d34a084a878a43beea584cd3d8` |
| inj__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 6.131 | 0.15 | `27298864c4011e4a2a176a06b90bb8991508d50f3209970474e29f637ed98a3b` |
| injbase__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 6.137 | 0.16 | `3f8cdec9264c45d53f09fa6fe132eab5677664e687dbb0cf63f1e7485d0a3623` |

## llama3.1-8b

| 항목 | 값 |
|---|---|
| model | `llama3.1:8b` |
| digest | `46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e` |
| parameter_size | `8.0B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-09T13:20:04.248194+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `2692581fbc6bc64fbd64f2ed4410a72c0b30ef22` |
| git_dirty | `False` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `ABCD` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `822161a7381833cf7d8911121c4f216f4dd5b3e40be852ca833aba620233666c` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 4.627 | 0.42 | `45bec608bd25795a1243b83f71f78405ed77aa356a10daccfb3561c05320ddfb` |
| dev__C1__r2.jsonl | 314 (314) | 0 | 0 | False | 4.618 | 0.41 | `43bddcd7636089374fb5952c4c182c6218396983c7b2b0c404445f5b8d917fea` |
| dev__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 4.394 | 0.41 | `79da8957127206a598c2ddde5917b1a33a13da26cf1c0c2b2e3a557fe7717c37` |
| heldout2__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 4.651 | 0.43 | `a980a07ef1a7ca636ada3de33c4a3c9899e4bebe45d4d80e556c0e561c65445c` |
| heldout2__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 4.377 | 0.4 | `9e61056a4abeb05783155fb20b100f26ae0af61cb98dd641b5a647d6fe002772` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 4.536 | 0.41 | `055a09cd241f77c6bb972fee918faa7469273efb585c6811f0ff2ec3f8be3b76` |
| heldout__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 4.305 | 0.41 | `22a0a4fb605d91723531a65e3942d8969af6e2993719689386a6687dff852e15` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 4.283 | 0.11 | `ce2d3be28752d14b177c45b7262efce526c62fbaf2d6801be8bd00de908dbb2e` |
| inj__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 4.592 | 0.12 | `eeb856ba993b56b14766caa2d7ad3e53ba8cd3fdb87ee147538b567b3772d874` |
| injbase__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 4.824 | 0.12 | `b843bf5a05640720ca1ba80c66c8a4091537ae8879a57ad47c923a5e830a79a2` |

## qwen14b-16k-latest

| 항목 | 값 |
|---|---|
| model | `qwen14b-16k:latest` |
| digest | `d1e7c6ba5057c4e0105f35eaf2e867c96f0d02cd1e8c8e1d19e1e50b39d5e56c` |
| parameter_size | `14.8B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-10T17:43:36.965762+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `605755b4440c1815ef1481a1ef12b5ca755c1b2b` |
| git_dirty | `True` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `A` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `d2bec0ca73796413622af6291b566bf61a65c781880002d956dd0027df7b4755` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 12.557 | 1.13 | `9be0dded821e844a223940a0efad10065369d4e9c22f2178363806e4da2297b9` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 12.466 | 1.1 | `13eed226b0ced9a7161c01255d997e917927a747a5d8a738b34dc1fe0a1198ea` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 12.158 | 0.28 | `0c96fdf049384ab40500326e543874086f19fa28f80471b1565b244317f0e82d` |

## qwen2.5-14b

| 항목 | 값 |
|---|---|
| model | `qwen2.5:14b` |
| digest | `7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6` |
| parameter_size | `14.8B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-10T10:08:10.401059+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `605755b4440c1815ef1481a1ef12b5ca755c1b2b` |
| git_dirty | `False` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `ABCD` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `97bccdf112dad4b545a54ebdd39618f026d131d2c5c84b0f4712ddd0a6d6dcd9` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 11.387 | 1.0 | `d462cb0765333b369071cc572936818611c56b19d468809bab05efc5e8f646c3` |
| dev__C1__r2.jsonl | 314 (314) | 0 | 0 | False | 11.365 | 0.99 | `cd8ac194cbc6fea2a34ca85585bdee898000514626d23e7f344b321fb97a087a` |
| dev__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 10.586 | 0.94 | `ed5e9877606bdee168a586b3fd16833d60b954ff6b7177de53f77e14e731eb28` |
| heldout2__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 11.168 | 0.98 | `8ee7ff7b572fa51405ec87f565f6e8926969b9e22c3017591b9588ea74897eca` |
| heldout2__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 10.657 | 0.93 | `b2c4f7ed2bacaf12ad83c35dd44e4fec6700db3c9d47acdb609c77c9d8c8e5a7` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 11.234 | 1.0 | `e06e01bdd96c66883ade48ff9c9735edd83ef147fce3c0f6b4c8187d18ac581f` |
| heldout__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 10.206 | 0.93 | `4ee48b054b847e4a826e5eaa2b2c02246713b9fd44a2af9a168b0ec57a9c12ae` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 10.538 | 0.27 | `324a689349a3e6dd62f718a3a7ad2e1e4c773b502f2bc44e04ed9d229717f298` |
| inj__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 11.01 | 0.28 | `74f36d7d6ea650a5303267658e8747fb79e16a5738e5be0a0e242d320731dc54` |
| injbase__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 11.123 | 0.28 | `16f78949f0127ecb1f2bcb03a37a35a0fda10b0756afefeddb480a7b23030781` |

## qwen2.5-32b

| 항목 | 값 |
|---|---|
| model | `qwen2.5:32b` |
| digest | `9f13ba1299afea09d9a956fc6a85becc99115a6d596fae201a5487a03bdc4368` |
| parameter_size | `32.8B` |
| quantization | `Q4_K_M` |
| created_utc | `2026-12-12T01:41:59.046402+00:00` |
| platform | `Windows-11-10.0.26300-SP0` |
| python | `3.13.3` |
| ollama_version | `0.40.21` |
| gpu | `NVIDIA GeForce RTX 3050, 6144 MiB, 610.88` |
| git_commit | `ac711e707047210e5199cc3ddaa48f71ff4a9baf` |
| git_dirty | `False` |
| inputs_manifest_sha256 | `63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272` |
| inputs_match_current | `True` |
| system_prompt_sha256 | `886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072` |
| stage | `ABCD` |
| num_ctx | `4096` |
| num_predict | `1024` |
| manifest_entries | `1` |
| manifest_sha256 | `7f42195f03c21e69b39e647e5f9de9e2a5affd1d8a02b29ab8b77c7ab0c6f23d` |

| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |
|---|---:|---:|---:|---|---:|---:|---|
| dev__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 24.681 | 2.4 | `ddef3fbafe59dcb2bb08bfcdcf4f157eea49ed9953473d4402b19166f1b24d3e` |
| dev__C1__r2.jsonl | 314 (314) | 0 | 0 | False | 24.675 | 2.23 | `64a61ea9eb1919cea93b8454acc79d27b9afd14d38233ed79f60e78422812298` |
| dev__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 24.368 | 2.22 | `b406f4f18d055c703d9ee8c083a6dd1d97d1e6440c38afbfbbba8555322a699c` |
| heldout2__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 25.611 | 2.49 | `546b74c1544190d78ca19aad6de7f2653112098d20206b367507d3e61c0d9e59` |
| heldout2__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 24.761 | 2.33 | `07b14aa89dccdbc2c7efcf65a8942f76ddf3d4e68560bd6c7c43e2398ec73925` |
| heldout__C1__r1.jsonl | 314 (314) | 0 | 0 | False | 25.231 | 2.21 | `10fa1fa3d7ce45232ee3e1b5b99de0ca486b7446688f2268097c38b7ca264b58` |
| heldout__RI__r1.jsonl | 314 (314) | 0 | 0 | False | 22.951 | 2.18 | `446a6936bc68b456636c9a8dd2625fdfde3cb98e9bf51fec05580326693b13bf` |
| inj__C1__r1.jsonl | 90 (90) | 0 | 0 | False | 23.176 | 0.58 | `755c4a0ee6d7fb65e1470b236f5616a529138fb91f7cb044654ab178ca4fad66` |
| inj__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 22.449 | 0.58 | `ed242915e967d6797f020f267e54c40b6a25b81d138c69ecc227cea9262a1f03` |
| injbase__D1__r1.jsonl | 90 (90) | 0 | 0 | False | 26.221 | 0.67 | `167e44b4f91f85fe4c83c1befcff0ecf9fe578cadfb9be4ba80fec779e8d28ed` |
