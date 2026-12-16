# 문헌 코딩 독립 2차 검토 일치도

표본 9편 × 6축. 1차 코딩은 results/sysreview_it02_coding.json.

## llm_assistant

독립 판정 확인 True, 번역기 사용 False, 빈 칸 0

| 축 | 일치 | Cohen κ |
|---|---|---|
| rule | 9/9 | 1.0 |
| multi | 5/9 | 0.357 |
| err | 2/9 | -0.105 |
| deploy | 9/9 | 1.0 |
| adv | 9/9 | 1.0 |
| human | 6/9 | 0.5 |
| 6축 합산 | 40/54 | 0.671 |

## 불일치 목록(합의 회의용)

| 코더 | 시트 | 문헌 | 축 | 1차 | 2차 | 메모 |
|---|---|---|---|---|---|---|
| llm_assistant | S01 | [22] | multi | ? | △ | rule: 'deterministic policy evaluation'은 제안 MAS 안에 들어간 규칙 기반 판정 단계이고, 같은 자료에서 규칙 기준선과 성능을 맞댄 비교는 없다(정답 oracle과의 일치만 보고) → △. multi: 제안 시스템 하나를 평가했고, 'inter-agent policy contract 완성 시 일치 91.8%→100%' 같은 내부 구성 간 비교(ablation)만 있으며 이름 붙은 기준 모델과의 비교는 없다 → △. err: 완료율 97.3%, 판정 정확도 90.0% 등 종합 지표뿐이고 재현율·정밀도·혼동행렬이 없다 → N. deploy: 'self-hosted MAS'(자체 실행)로 밝혔다 → 로컬. adv: 공격·프롬프트 인젝션 평가 언급이 없다(tool-use 실패 제거는 공격이 아님) → N. human: 'mandatory human review'로 필수 사람 검토를 명시했다 → Y. |
| llm_assistant | S02 | [40] | multi | N | △ | rule: 규칙 관련 표현이 없고 문항 최적화(통계·시뮬레이션) 연구다 → N. multi: 이름 붙은 모형 간 비교가 없고, 보장별 최적 문항 조합 간 비교와 '기존 경험요율보다 정교하다'는 상대 언급뿐이다 → △. err: 분류 성능 지표가 없고 '시장 규모 대 위험률' 비용함수 최소화만 제시해 놓침·헛경보를 가를 수 없다 → ?. deploy: LLM을 쓰지 않았다 → -. adv: 공격 평가가 없다 → N. human: 가상 언더라이팅 시뮬레이션이며 사람 심사자의 역할이나 업무 흐름을 언급하지 않았다 → ?. |
| llm_assistant | S08 | [2] | multi | N | △ | rule: Rule Engine이 하이브리드 시스템의 한 구성요소(규칙+지도·비지도 결합)로 들어 있고, 규칙 기준선과의 독립 비교는 없다 → △. multi: DT·Averaged Perceptron·k-means·outlier를 결합한 하나의 프레임워크이며, 'hit-rate 209.4% 증가'는 기존 관행 대비 상대 개선뿐이고 비교 대상이 명시되지 않았다 → △. err: hit-rate(정밀도 계열)만 보고했고 재현율·혼동행렬이 없다 → △. deploy: LLM을 쓰지 않았다 → -. adv: 공격 평가가 없다 → N. human: 조사팀(investigation team)에 우선순위 큐를 넘겨 검토·분석하게 하는 구조를 명시했다 → Y. |
| llm_assistant | S09 | [35] | multi | ? | △ | rule: 'traditional rule-based loan screening'은 배경 언급뿐이고 같은 자료에서 규칙 방식과 성능을 비교하지 않았다 → N. multi: 'outperforms existing methods'만 있고 비교 대상 모델의 이름이 없다 → △. err: 정보검색·문장생성 품질 비교만 있고 놓침·헛경보 지표나 수치가 없다 → ?. deploy: LLM+RAG 연구이나 실행 환경을 밝히지 않았다 → ?. adv: 공격 평가가 없다 → N. human: 대출 심사 시스템이지만 최종 결정 주체나 사람 검토 역할을 언급하지 않았다 → ?. |
| llm_assistant | S01 | [22] | err | ? | N | rule: 'deterministic policy evaluation'은 제안 MAS 안에 들어간 규칙 기반 판정 단계이고, 같은 자료에서 규칙 기준선과 성능을 맞댄 비교는 없다(정답 oracle과의 일치만 보고) → △. multi: 제안 시스템 하나를 평가했고, 'inter-agent policy contract 완성 시 일치 91.8%→100%' 같은 내부 구성 간 비교(ablation)만 있으며 이름 붙은 기준 모델과의 비교는 없다 → △. err: 완료율 97.3%, 판정 정확도 90.0% 등 종합 지표뿐이고 재현율·정밀도·혼동행렬이 없다 → N. deploy: 'self-hosted MAS'(자체 실행)로 밝혔다 → 로컬. adv: 공격·프롬프트 인젝션 평가 언급이 없다(tool-use 실패 제거는 공격이 아님) → N. human: 'mandatory human review'로 필수 사람 검토를 명시했다 → Y. |
| llm_assistant | S02 | [40] | err | △ | ? | rule: 규칙 관련 표현이 없고 문항 최적화(통계·시뮬레이션) 연구다 → N. multi: 이름 붙은 모형 간 비교가 없고, 보장별 최적 문항 조합 간 비교와 '기존 경험요율보다 정교하다'는 상대 언급뿐이다 → △. err: 분류 성능 지표가 없고 '시장 규모 대 위험률' 비용함수 최소화만 제시해 놓침·헛경보를 가를 수 없다 → ?. deploy: LLM을 쓰지 않았다 → -. adv: 공격 평가가 없다 → N. human: 가상 언더라이팅 시뮬레이션이며 사람 심사자의 역할이나 업무 흐름을 언급하지 않았다 → ?. |
| llm_assistant | S05 | [23] | err | △ | ? | rule: 규칙 기준선 비교가 없다 → N. multi: 13개 frontier model을 같은 벤치마크에서 평가·비교했다 → Y. err: 'narrow accuracy metrics' 비판과 pass^k 20% 하락 같은 상대 서술만 있고 재현율·정밀도 수치가 없다 → ?. deploy: LLM 에이전트 연구이나 실행 환경(로컬/API)을 밝히지 않았다 → ?. adv: 공격·인젝션 평가가 없다(noisy tool interface, hallucination은 공격이 아님) → N. human: 업무 흐름 없이 모델 점수를 재는 벤치마크이고 전문가 참여는 설계 단계다 → -. |
| llm_assistant | S06 | [20] | err | △ | ? | rule: 규칙 기준선 비교가 없다 → N. multi: 멀티모달 LLM 6종(ChatGPT-4o·ChatGPT-5·Claude 4.5·Gemini 등)을 비교해 모델별 편향 패턴 차이를 보고했다 → Y. err: 지불액·승인율 격차 같은 공정성 지표만 있고 놓침·헛경보 지표가 없다 → ?. deploy: 외부 제공사만 운영하는 모델(ChatGPT-4o/5, Claude, Gemini)을 호출했다 → 외부. adv: counterfactual prompt는 성별 편향 감사를 위한 입력 변형이며 공격·인젝션 평가가 아니다 → N. human: INSURBIAS 벤치마크로 모델 출력을 감사하는 연구로 업무 흐름이 없다 → -. |
| llm_assistant | S07 | [5] | err | Y | ? | rule: 규칙 비교가 없고 ML·DL·하이브리드 비교다 → N. multi: 전통 ML과 DL 기법, CNN 구조 3개, 하이브리드 ML-DL을 두 데이터셋에서 비교했다 → Y. err: 'false-negative rates'는 기존 모델의 문제로만 언급하고 자체 결과는 'best overall performance'로 수치가 없다 → ?. deploy: LLM이 아니라 CNN·ML이다 → -. adv: 공격 평가가 없다('evolving fraudulent behaviors'는 서술) → N. human: 두 데이터셋의 모델 성능만 비교하는 연구로 업무 흐름·사람 역할이 없다 → -. |
| llm_assistant | S08 | [2] | err | ? | △ | rule: Rule Engine이 하이브리드 시스템의 한 구성요소(규칙+지도·비지도 결합)로 들어 있고, 규칙 기준선과의 독립 비교는 없다 → △. multi: DT·Averaged Perceptron·k-means·outlier를 결합한 하나의 프레임워크이며, 'hit-rate 209.4% 증가'는 기존 관행 대비 상대 개선뿐이고 비교 대상이 명시되지 않았다 → △. err: hit-rate(정밀도 계열)만 보고했고 재현율·혼동행렬이 없다 → △. deploy: LLM을 쓰지 않았다 → -. adv: 공격 평가가 없다 → N. human: 조사팀(investigation team)에 우선순위 큐를 넘겨 검토·분석하게 하는 구조를 명시했다 → Y. |
| llm_assistant | S09 | [35] | err | N | ? | rule: 'traditional rule-based loan screening'은 배경 언급뿐이고 같은 자료에서 규칙 방식과 성능을 비교하지 않았다 → N. multi: 'outperforms existing methods'만 있고 비교 대상 모델의 이름이 없다 → △. err: 정보검색·문장생성 품질 비교만 있고 놓침·헛경보 지표나 수치가 없다 → ?. deploy: LLM+RAG 연구이나 실행 환경을 밝히지 않았다 → ?. adv: 공격 평가가 없다 → N. human: 대출 심사 시스템이지만 최종 결정 주체나 사람 검토 역할을 언급하지 않았다 → ?. |
| llm_assistant | S03 | [19] | human | △ | ? | rule: 규칙 기준선과의 비교가 없다('Experts study photographs'는 현행 절차 배경 설명) → N. multi: Gemma·Llama·Mistral 세 비전-언어 LLM을 평가해 비교하고 Gemma 3-27B가 가장 좋다고 밝혔다 → Y. err: 'more accurate', 'outperformed' 같은 상대 표현만 있고 재현율·정밀도 수치가 없다 → ?. deploy: 'deployment via local inference'(Gemma 3-12B)를 밝혔다 → 로컬. adv: 공격 평가가 없다 → N. human: '일정 사고 금액 이하 자동 결정'만 있고 그 이상 건의 처리나 최종 결정 주체를 언급하지 않았다 → ?. |
| llm_assistant | S06 | [20] | human | ? | - | rule: 규칙 기준선 비교가 없다 → N. multi: 멀티모달 LLM 6종(ChatGPT-4o·ChatGPT-5·Claude 4.5·Gemini 등)을 비교해 모델별 편향 패턴 차이를 보고했다 → Y. err: 지불액·승인율 격차 같은 공정성 지표만 있고 놓침·헛경보 지표가 없다 → ?. deploy: 외부 제공사만 운영하는 모델(ChatGPT-4o/5, Claude, Gemini)을 호출했다 → 외부. adv: counterfactual prompt는 성별 편향 감사를 위한 입력 변형이며 공격·인젝션 평가가 아니다 → N. human: INSURBIAS 벤치마크로 모델 출력을 감사하는 연구로 업무 흐름이 없다 → -. |
| llm_assistant | S07 | [5] | human | ? | - | rule: 규칙 비교가 없고 ML·DL·하이브리드 비교다 → N. multi: 전통 ML과 DL 기법, CNN 구조 3개, 하이브리드 ML-DL을 두 데이터셋에서 비교했다 → Y. err: 'false-negative rates'는 기존 모델의 문제로만 언급하고 자체 결과는 'best overall performance'로 수치가 없다 → ?. deploy: LLM이 아니라 CNN·ML이다 → -. adv: 공격 평가가 없다('evolving fraudulent behaviors'는 서술) → N. human: 두 데이터셋의 모델 성능만 비교하는 연구로 업무 흐름·사람 역할이 없다 → -. |
