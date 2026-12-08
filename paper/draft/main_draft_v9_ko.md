# 치아보험 심사에서 LLM은 언제 규칙을 보완하는가: 합성 사례 짝비교와 에이전트 실행 감사
## When Does an LLM Add Value Beyond Rules in Dental Insurance Review? A Paired Synthetic Benchmark and Agent Execution Audit

이종재 · 고다운 · 이기재 · 전병하
연세대학교 정보대학원

### 국문 초록

보험 심사는 조사할 건을 놓치는 오류와 정상 건을 불필요하게 조사하는 오류를 함께 줄여야 한다. 정액형 치아보험 합성 사례 294건에서 블라인드 대규모 언어모델(LLM)과 세 결정적 규칙을 짝비교했다. 정확도는 기존 규칙 61.9%, 치아·청약 이력을 활용한 사후 구성 규칙 88.1%, 치료군 키워드 추가 규칙 95.9%, LLM 72.4%였다. 키워드 규칙과 LLM의 미탐은 12건과 11건, 과잉 조사는 0건과 70건이었다. LLM은 키워드 규칙이 놓친 동일 치료군 내 합성 업코딩 12건을 모두 조사로 분류했으나, 세부 처치 규칙 두 가지를 추가하자 규칙도 이 중 7건을 포착했다. 나머지 치아번호 포함 청구에 저장된 LLM 판정을 적용한 사후 재생에서는 미탐 5건을 더 포착하고 과잉 조사 18건을 추가했다. 청약 90건의 별도 감사에서는 언더라이팅 위임과 조건부 교차심사를 관찰했다. 규칙의 세분화 수준에 따라 LLM의 추가 탐지와 검토 부담이 달라진다.

주제어: 치아보험, 보험 심사, 대규모 언어모델, 규칙 기반 선별, 짝비교, 비대칭 오류, 에이전트 실행

### Abstract

Insurance review must balance missed referrals against unnecessary investigations. We compare a blind large language model (LLM) with three deterministic comparators on 294 synthetic dental insurance cases. Accuracy was 61.9% for legacy rules, 88.1% for retrospective rules using tooth and application history, 95.9% for a treatment-family lexicon extension, and 72.4% for the LLM. The lexicon and LLM missed 12 and 11 planted referral cases, respectively, but generated 0 and 70 unnecessary referrals. The LLM flagged all 12 planted within-family upcoding cases missed by the lexicon; adding two explicit subtype rules detected 7 of the 12. In a retrospective replay, applying the stored LLM decisions to the remaining tooth-coded claims flagged five additional planted cases and added 18 unnecessary referrals. A separate 90-application audit documented underwriting delegation and conditional cross-review without evaluating workflow accuracy or production safety. The results show that estimates of incremental LLM value depend on rule granularity and the trade-off between additional detections and review workload.

Keywords: dental insurance; insurance review; large language models; rule-based triage; paired evaluation; asymmetric errors; agent execution

### 1. 서론

보험사는 확인이 필요한 사례를 놓치지 않으면서 정상 고객의 처리 지연과 심사자의 불필요한 업무를 줄여야 한다. 청약 심사는 계약을 수락할지를 검토하고, 보험금 청구 심사는 계약의 보장 요건에 따라 지급 가능성을 검토한다. 이 연구의 공통 과제는 두 업무에서 추가 조사나 자료 보완이 필요한 건을 선별하는 것이다. 조사 권고는 사기 확정, 실제 청약 승인이나 보험금 지급 결정을 의미하지 않는다.

규칙은 명시적인 처리 기준을 적용하고 판단을 추적하기 쉽다. LLM은 자유서술과 구조화된 항목을 함께 읽지만, 더 많은 건을 조사로 보내면 미탐을 줄이는 대신 정상 고객에게 보완 부담을 줄 수 있다. 보험 사기 탐지, LLM 청구 판정, 에이전트 워크플로에는 이미 여러 실증 연구가 있으며, 조사 용량과 오류 비용을 함께 반영한 연구도 있다 [1–14,23–25]. 그러나 같은 치아보험 사례에서 치아별·과거 청약 이력 및 텍스트 단서를 활용할 수 있는 규칙과 LLM을 비교했을 때 어느 유형에서 어떤 오류가 바뀌는지는 검토한 문헌만으로 충분히 알기 어렵다.

RQ1은 정액형 치아보험 합성 사례에서 블라인드 LLM과 서로 다른 규칙 기준선이 단순 청구·복잡 청구·청약의 미탐과 과잉 조사에서 어떻게 다른가이다. RQ2는 규칙을 통과한 일부 청구만 재검토할 때 두 오류의 교환관계가 어떻게 달라지는가이다. 같은 모델 내 맥락 조건 차이와 구현 경로 실행은 보조 질문으로 구분하였다. 본 실험이 평가하는 대상은 에이전트의 역할을 모사한 **단일 LLM 판정 계층**이다. 언더라이팅 도구와 교차심사 경로의 실행은 별도 감사에서 관찰한다.

결과는 기준선 구성에 민감했다. LLM은 기존 규칙의 정확도를 10.5%p 앞섰지만, 두 강화 규칙의 정확도보다 낮았다. 치료군 키워드 규칙이 놓친 사례 중 일부는 세부 처치 단서를 규칙에 추가하자 포착됐다. 본 연구는 규칙의 표현 범위를 넓힐 때 어떤 오류가 남고 표적 재검토가 무엇을 얻고 잃는지 같은 사례에서 보여 준다. 2장은 문헌과 공백, 3장은 방법, 4–6장은 각각 판정·맥락·실행 결과를 제시한다. 7–9장은 실무 적용 조건, 한계와 결론을 다룬다.

### 2. 보험 심사 연구의 체계적 문헌 매핑

#### 2.1 검색과 선정

2026년 12월 6일자 검색 기록을 사용했다. Crossref 7개 질의의 상위 각 20개와 arXiv 2개 질의의 상위 각 15개를 저장했다. 질의는 보험금 청구 판정, 언더라이팅, 사기 선별, 치과보험 심사, 보험 설명가능성, 전문가 위임, 에이전트 실패를 포함한다. 결과는 170개였고 같은 DOI 중복 한 건을 제거하면 식별자 169개였다. 동일 연구의 출판본과 프리프린트는 별개 근거로 세지 않았다. V9는 이 검색 기록과 이전 초안의 관련 보충 문헌을 두 경로로 기록했다.

보험 청약·청구의 심사, 조사 우선순위 부여 또는 이러한 자동화 연구의 종합을 다루며 서지와 과제 또는 방법을 확인할 수 있는 연구를 선정 대상으로 삼았다. 가격·준비금 예측만 다룬 연구, 보험과 무관한 범용 LLM 평가, 청구 전달만 다룬 연구 및 법리 중심 자료는 종합 범위 밖으로 두었다. 20편을 선정했으며, 검색 로그 연결 10편과 보충 10편이다. 이 중 3편은 프리프린트 또는 워킹페이퍼로 구별하였다. 단일 검토자가 순위 제한 검색 기록을 검토했으며, 사전 등록과 모든 관련 후보의 전문 적격성 판단은 수행하지 않았다. 본 절은 선정 경로와 연구별 목적을 기록한 제한된 문헌 매핑 및 서술 종합으로, 포괄적 체계적 문헌고찰이나 효과의 메타분석으로 해석하지 않는다 [18].

@TABLE 표 1. 보험 심사 연구의 증거 지도
| 연구 흐름 | 포함 문헌 | 주요 비교 대상과 한계 |
|---|---|---|
| 규칙·통계·혼합 선별 | Major와 Riedinger [5], Rayan [6], Baruah 등 [7] | 전문가 규칙·통계 신호로 조사 우선순위를 정했다. 동일 치아 사례에서 LLM의 증분을 분리하지 않는다. |
| 기계학습·검토 용량·리뷰 | Ding 등 [3], Schrijver 등 [8], Curtis 등 [9], Owens 등 [10], Alkhelb와 Alshagrawi [11], Quang [23], Yankol-Schalck [24] | 분류기 비교, 설명가능성 또는 검토 용량 제약을 다룬다. 모집단·대조군·결과가 다르며, 검토 용량 분석 자체는 이미 선행연구가 수행했다. |
| LLM 청구 판정·문서화 | Miao 등 [1], Anand Kumar와 Sountharrajan [2], Islayem 등 [4], Liu 등 [13], Karadağ 등 [25] | 시각·약관·검색·논증을 활용한다. 과제 정의나 평가 입력이 달라 본 연구의 규칙·맥락 효과와 같지 않다. |
| 에이전트 워크플로 | Hoang과 Shunmugam [12], Roy와 Singh [14] | 수의보험 청구 및 상용 보험 언더라이팅 실행을 분석한다. 구현 경로와 단일 판정 성능을 각각 측정할 필요가 있다. |
| 최신 보충 근거 | Mo 등 [15], Winder 등 [16], Zhang 등 [17] | 청구 자동화·실무 사례·의사결정 단계 평가. 심사 출판본과 구별하여 포지셔닝에 활용한다. |

#### 2.2 연구 공백과 본 연구의 위치

규칙과 기계학습을 결합한 연구 [5–7]와 LLM·에이전트를 청구 판정에 적용한 연구 [1,4,12,13,15–17,25]가 있다. Quang [23]은 자동차보험 청구에서 판정 시점 정보, 비대칭 오류 비용, 검토 용량을 다루고 시간순으로 구분한 평가를 수행했다. 본 연구의 차별점은 동일한 합성 치아 사례에서 **기존 규칙, 이력 규칙, 치료군 규칙과 세부 처치 단서**를 비교해 규칙의 표현 범위가 넓어질 때 LLM의 추가 탐지와 검토 부담이 얼마나 달라지는지 보여 주는 것이다. 제한된 검색과 모의 자료에서 확인한 방법론적 비교이며 분야 전체의 최초성을 주장하지 않는다.

### 3. 연구 방법

#### 3.1 평가 설계와 판정 대상

그림 1과 같이 사례 판정 짝비교, 맥락 조건 비교, 별도의 90건 시스템 실행 감사로 나누었다. 핵심 판정은 `investigate`(추가 조사 또는 자료 보완 권고)와 `approve`(추가 조사 권고 없음)이다. 기존 청약 규칙은 계약의 거절·관리자 대기를 조사로 합치는 이진 대리변수이다. 강화 규칙은 이상 탐지에 필요한 회부를 직접 판정한다. 두 기준선의 목적 차이는 해석에 포함하며 어느 결과도 실제 보장 또는 인수 결정을 의미하지 않는다. 294건 주 분석에서는 도구 호출·서브에이전트·교차심사를 실행하지 않았다.

@FIG paper/draft/figures/fig_v9_framework.png|6.2|그림 1. 판정 짝비교, 보조 맥락 실험, 실행 감사의 범위.

#### 3.2 합성 데이터의 생성과 범위

시드 20261115의 생성기는 기본 청구 150건과 청약 90건, 시드 20261116의 생성기는 복잡 청구 74건을 생성했다. 기본 청구는 데모 계약의 보장한도 20% 자동지급선을 기준으로 금액대를 나누고, 날짜·치료코드·설명·청구 이력 조합에 따라 중복, 코드–설명 불일치, 분할 및 대기 관련 이상을 삽입하였다. 복잡 청구에는 다른 치아의 반복 처치와 같은 치아의 발치 후 보철·재식립 등 이력 조건을 구성했다. X3는 모의 치료코드표에서 동일 치료군의 더 높은 금액 코드와 실제 서술이 불일치하도록 심은 유형이다. 이 코드 배정과 금액은 공식 치과 코드, 한국 진료수가, 판매 상품의 보장을 검증한 자료가 아니며 임상·법적 사실 판단으로 사용하지 않는다.

청약은 담보 수, 나이, 월보험료, 한도, 만기, 환급률 및 과거 신청 이력으로 구성했다. 데모 기준의 담보 두 개 구간 30건과 수동심사 구간 60건을 포함하며, 최근 거절 후 신청, 보험료 대비 높은 한도와 복합 조건을 변화시켰다. 동결된 314건의 저장 라벨은 구성 과정에서 부여한 1차 조사 라벨이고 전문가 재지정은 반영되지 않았다. 생성 템플릿에서 나온 표현이 판정의 단서가 될 수 있으며 실모집단의 이상 비율을 반영하지 않는다. 정액형의 연구 질문에 맞지 않는 단가 과다 유형 A3 20건을 **개정 단계에서 결과 범위를 재정의해** 주 분석에서 제외했다. 전체 자료에서의 결과도 함께 보고한다.

@TABLE 표 2. 분석에 포함된 사례
| 층 | 전체 | 주 분석 | 조사 정답 / 승인 정답 |
|---|---:|---:|---:|
| 기본 청구 | 150 | 130 | 68 / 62 |
| 치아 이력이 있는 복잡 청구 | 74 | 74 | 42 / 32 |
| 청약 | 90 | 90 | 43 / 47 |
| 합계 | 314 | 294 | 153 / 141 |
주. 지시문이 포함된 11건은 모두 주 분석에 포함된다. 실행 감사는 기존 청약 90건의 ID에 별도 보강 입력을 추가했으며 기존 라벨로 채점하지 않는다.

#### 3.3 규칙 기준선과 LLM 판정

**기존 규칙 R0**은 청구의 코드별 금액상한, 최근 중복, 분할, 조기 청구 신호를 사용하고, 청약에는 연령과 담보 개수 기준의 축약 tier-1을 적용한다. 계약의 최소 보험료나 활성 증권 수 제한까지 복제한 것은 아니다. 청구 20% 자동지급은 데이터 생성과 분할 규칙의 기준이지만 그 자체를 주 분석의 분류기로 사용하지 않았다.

**구조화 강화 규칙 R1**은 치아번호가 있는 경우 같은 치아 또는 치아번호 결측 기록에 중복·분할 조건을 적용하고, 동일 치아의 발치 후 크라운과 1년 이내 반복 임플란트를 추가 점검한다. 청약에는 계약 모사 연령·담보 제한, 30일 이내 거절, 한도/월보험료 80 초과 또는 65세 이상에서 50 초과, 담보 4개 이상·비율 50 초과·만기 90일 이하의 결합 조건을 사용한다. 이 수치는 배포 정책의 변경이 아니라 재현 가능한 비교용 기준이다.

**텍스트 강화 규칙 R2**는 치료군 수준의 주제어 사전을 R1에 더한다. 자유서술에서 하나의 치료군만 식별되고 청구 코드의 치료군과 다르면 조사 대상으로 분류한다. 명확하지 않으면 텍스트 규칙은 새 판단을 추가하지 않는다. 같은 치료군 안의 세부 처치 구분은 구현 범위 밖이다. R1·R2는 실제 비교를 수행했지만, 동결 사례의 구조를 알고 구성한 사후 비교군이다. 규칙 입력에는 결과 라벨·생성 유형·사례 ID를 사용하지 않았으며, 새로운 보험사 자료나 독립 합성 템플릿에서 검증하지 않았다.

**블라인드 LLM**은 gpt-5.5의 저장 판정을 사용한다. 원 실행 기록은 사례별 단일 블라인드 호출, 공통 출력 형식, 정답·생성 유형 목록·채점 키 및 저장소 도구의 미제공을 보고한다. 저장 파일의 모델 식별자는 `gpt-5.5-2026-04-23`, 당시 시트 ID는 `aa25553d314f`다. 현재 함께 보존된 블라인드 CSV의 ID는 Windows 직렬화 기준 `ba8fa95bcf83`으로 다르다. 저장 판정의 블라인드 ID는 314건 모두 채점 사례에 일대일로 연결했지만, 당시의 정확한 프롬프트 바이트와 현재 파일의 동일성은 확인하지 못했다. 따라서 재현 범위는 보존된 판정의 재채점이다.

#### 3.4 맥락 정의와 접근 감사

실험에서 허용하는 과제 맥락은 입력 항목의 의미, 업무 정의, 공개 약관의 설명으로 제한할 수 있다. 사례별 정답 라벨, 사례 생성 코드 또는 채점 기준·키에 접근할 수 있으면 열람 여부와 별개로 **프로토콜상 정답 유출 노출 조건**으로 처리해 성능 비교에서 제외한다. 실제 파일 열람이나 답안 활용까지 확인된 것으로 표현하지 않는다. 공통 출력 형식과 평가 정답 표는 구별한다.

@TABLE 표 3. 맥락 비교의 조건 정의
| 조건 | 제공 또는 접근한 정보 | 사용 범위 |
|---|---|---|
| C1 블라인드 | 케이스와 공통 역할·출력 형식. 정답 자료와 저장소 도구 없음. | 주 분석 gpt-5.5; 보조 분석 Astra 단일 실행 3회와 다수결. |
| C2 확장 맥락 | C1에 과제 배경, 합성 이상 유형 목록, 지시문이 포함된 사례가 있다는 안내와 회부 지침 추가. 사례 정답 및 저장소 도구는 없음. | 1회 실행의 탐색적 비교. 순수 업무 스키마나 약관 원문 이해 효과로 해석하지 않음. |
| C3 운영점 지시 | C1에 더 명시적인 이상만 조사로 회부하라는 운영 지시 추가. | 1회 실행. 업무 맥락 효과와 분리. |
| C4 저장소 접근 세션 | 정답 라벨·생성 코드·채점 자료가 있는 저장소에 접근 가능. | 유출 노출 조건으로 성능 비교 제외. 실제 열람 및 기반 스냅샷 미확인. |
| 후속 순수 과제 맥락 | C1에 업무 정의·입력 스키마·공개 약관 설명만 추가. 동일 모델과 반복 수, 정답 접근 차단. | 확인용 설계; 본 논문에 완료한 실험으로 포함하지 않음. |

보조 분석의 저장 출력에는 요청 모델 `gpt-6-astra`, 데이터셋 ID `ba8fa95bcf83`, OpenAI 호환 엔드포인트가 기록되어 있다. 최대 출력 2,048 토큰은 실행 기록에서 보고한 값이다. C1 반복의 단일 호출을 복원하여 C2·C3의 단일 실행과 나란히 제시한다. C2는 묶음 조건이므로 스키마 단독 인과효과를 뜻하지 않는다. 지시문이 포함된 11건은 승인 횟수와 정답별 분모만 보고한다. 대응하는 깨끗한 입력의 판정이 없어 승인 기록으로 지시문의 인과 효과, 공격 성공이나 방어를 확인할 수 없다.

#### 3.5 지표 및 재검토 정책 재생

양성=조사, 음성=승인으로 정확도 (TP+TN)/n, 조사 재현율 TP/(TP+FN), 정상 특이도 TN/(TN+FP)를 산출한다. 미탐은 조사 정답을 승인한 FN, 과잉 조사는 승인 정답을 조사로 보낸 FP이다. 같은 사례에서 서로 다른 판정자의 정답 여부를 연결하고 두 불일치 방향을 사용한 양측 정확 McNemar 검정을 보고한다. 주 짝차의 신뢰구간은 사례 간 독립 가정의 대응 정규근사로, 생성 템플릿 의존성이 강하면 정밀도가 과장될 수 있다. 층별 비교와 사후 기준선 비교는 탐색에 해당한다. 전문가 검토에서 이견이 보고된 6건을 제외한 민감도에서 기존 라벨은 바꾸지 않았다.

정책 재생에서는 R2 통과 사례 중 치아번호가 관측되는 청구만 저장된 LLM 판정으로 재검토한다. 그 밖의 사례는 R2를 유지한다. 치료군 키워드 범위에 대한 민감도 분석으로, 모의 코드에서 세 면 충전 코드에 한두 면을 명시한 설명이 붙거나 완전 매복 발치 코드에 단순 발치가 명시된 경우를 별도로 탐지하는 규칙 두 가지를 추가했다. 전체 치과 처치군의 의미를 학습한 모델은 아니다. 가정 손실 L = w × FN + FP에서 정상 건의 불필요한 심사 비용을 1로 두고, 미탐의 가중치를 w로 둔다. 호출료·정당한 조사 비용·고객 지연·실손해는 반영하지 않았다.

#### 3.6 3중 에이전트의 구성과 별도 감사

오케스트레이터는 사용자 요청을 언더라이팅 서브에이전트에 위임한다. 서브에이전트는 공용 도구에서 필요한 정보를 고르고 구조화된 등급을 제출한다. 1차가 경계 또는 중위험인 경우 의료와 신용·행동 관점의 두 리뷰어가 조건부로 작동하며 더 보수적인 등급으로 상향할 수 있다. 최종 등급에서 코드가 정상·경계→자동승인, 중위험→보완, 고위험·불명→수동심사 경로값을 결정한다. 전체 판정 실패의 불명 처리와 교차심사 의견 결측의 1차 판단 유지는 구분해야 한다.

90건 감사에는 자동 구간 30건과 대기 구간 60건을 재사용하고, 시드 20261206으로 치아 결손, 치료·검진·병력, 금융 및 예정 치료 입력을 보강하였다. 생성 라벨은 입력하지 않았다. 모든 역할의 모델 태그는 `gpt-4o`였고, 상위 오케스트레이터부터 위임·도구 요청·교차심사·라우팅을 남겼다. 운영 대기열 쓰기는 비활성화했다. 실제 계약이나 보험금 트랜잭션, 사람의 최종 판단, 에이전트의 정확도 증분과 안전성은 감사 결과에 포함되지 않는다.

공용 심사 라이브러리 19종은 의료·건강위험 10종, 신용보완 관련 3종과 타 상품 6종을 포함한다. 대출·렌탈·중환자실 점수는 타 상품을 위한 공용 기능이며 치아보험에 필요한 입력인 것으로 해석하지 않는다. 제품 범위로 문서화한 13종, 실제 노출된 권한, 기록된 도구 요청은 서로 다른 관찰 항목이다.

### 4. 주 결과: 규칙과 LLM의 사례별 짝비교

#### 4.1 비교 기준선에 따라 달라지는 정확도

294건에서 블라인드 LLM 213/294(72.4%), R0 182/294(61.9%)로 차이는 10.5%p(사례 독립 대응 근사 95% 신뢰구간 3.4~17.7%p)였다. 불일치 117쌍 중 LLM만 맞힌 경우 74건, R0만 맞힌 경우 43건으로 정확 양측 McNemar p=0.00532였다. 314건 포함 시 LLM 227/314(72.3%), R0 202/314(64.3%)로 8.0%p 차이가 났다(불일치 74 대 49, p=0.03005).

반면 R1은 259/294(88.1%), R2는 282/294(95.9%)로 LLM보다 각각 15.6%p, 23.5%p 높았다. R1만 맞고 LLM은 틀린 사례가 80건, 역방향 34건이며 R2의 해당 수는 81건과 12건이었다. 전체 314건에서 R1은 279/314(88.9%), R2는 302/314(96.2%)였다. 이견 6건을 제외한 288건에서도 R2 96.9%, R1 88.9%, LLM 72.2%, R0 62.2%였다. 이 순위는 동결 사례에서의 결과이며 사후 구성 규칙의 외부 성능 추정치는 아니다.

@TABLE 표 4. A3 제외 294건의 주 비교
| 판정 | 정확도 | 조사 재현율 | 정상 특이도 | 미탐 | 과잉 조사 |
|---|---:|---:|---:|---:|---:|
| R0 기존 규칙 | 182/294 (61.9%) | 83/153 (54.2%) | 99/141 (70.2%) | 70 | 42 |
| R1 구조화 강화 | 259/294 (88.1%) | 118/153 (77.1%) | 141/141 (100.0%) | 35 | 0 |
| R2 치료군 키워드 추가 | 282/294 (95.9%) | 141/153 (92.2%) | 141/141 (100.0%) | 12 | 0 |
| 블라인드 LLM | 213/294 (72.4%) | 142/153 (92.8%) | 71/141 (50.4%) | 11 | 70 |
주. 다수 클래스 전략(전건 조사)의 정확도는 153/294(52.0%), 재현율 100%, 특이도 0%이다.

#### 4.2 사례층과 규칙의 표현 범위

@TABLE 표 5. 사례층별 정확도
| 사례층 | R0 기존 | R1 구조화 | R2 치료군 키워드 | 블라인드 LLM |
|---|---:|---:|---:|---:|
| 기본 청구 130건 | 107 (82.3%) | 107 (82.3%) | 130 (100.0%) | 97 (74.6%) |
| 복잡 청구 74건 | 32 (43.2%) | 62 (83.8%) | 62 (83.8%) | 56 (75.7%) |
| 청약 90건 | 43 (47.8%) | 90 (100.0%) | 90 (100.0%) | 60 (66.7%) |

다른 치료군 설명과 코드가 섞인 A2 23건 중 R0는 0건, LLM은 22건, R2는 23건을 조사로 분류했다. 치아 이력 규칙을 적용할 수 있도록 구성한 복잡 이상 30건에서는 R0가 10건, R1·R2 및 LLM이 30건을 조사했다. 동일 치료군 내 합성 불일치(X3) 12건에서는 R2가 0건, LLM이 12건을 조사했고, 정상 복잡 청구 32건을 R2는 모두 통과시켰으나 LLM은 18건을 조사로 분류했다. 세부 처치 규칙 두 가지를 더한 사후 민감도에서는 X3 12건 중 7건을 새 과잉 조사 없이 포착했고 전체 289/294건(98.3%)이 일치했다. LLM의 추가 포착 범위는 치료군 규칙 대비 12건, 세부 처치 규칙 대비 5건이다. X3 중 일부는 전문가 검토에서 이견이 있었으며, 이 결과는 LLM 고유 기전이나 실제 업코딩의 임상 판정을 입증하지 않는다.

#### 4.3 표적 재검토 재생과 비용 경계

R2가 통과시킨 치아번호 포함 청구 44건에만 저장된 LLM 출력을 적용하면, 294건 중 276건(93.9%)이 일치했다. 조사 권고 건수는 R2의 141건에서 171건으로 증가했다(미탐 12건 감소, 정상 과잉 조사 18건 증가). 단순 손실의 분기점은 w=18/12=1.5다. 세부 처치 규칙을 먼저 적용하면 LLM 대상은 37건으로 줄고 최종 정확도와 조사 권고 171건은 같다. 세부 규칙 단독 148건 대비 미탐 5건이 감소하고 과잉 조사 18건이 증가해 분기점은 w=18/5=3.6이다. 건당 모델 호출 비용을 과잉 조사 비용의 c배로 두면, 다른 생략 항목을 그대로 둔 후자의 분기점은 (18+37c)/5이다. 치아번호는 이 자료에서 복잡 청구층에만 있으므로, 이 기준이 현장에서 의미 불일치만 고른다는 증거는 아니다.

@FIG paper/draft/figures/fig_v9_errors.png|6.2|그림 2. 294건의 미탐 및 과잉 조사. 세부 처치 민감도와 표적 재검토는 사후 분석이다. 두 표적 재검토의 최종 오류 수는 같다.

### 5. 보조 결과: 맥락 조건 및 전문가 일치

동일 294건에서 Astra 블라인드 C1의 각 단일 실행은 185/294(62.9%), 다수결은 186/294(63.3%)였다. C2 확장 맥락 단일 실행은 256/294(87.1%), C3 운영점 지시는 234/294(79.6%)였다. 정상 141건에서 C1 다수결은 36/141(25.5%), C2는 112/141(79.4%), C3는 125/141(88.7%)를 승인했다. 단일 블라인드와 C2의 관측 차이는 비반올림 분수 기준 24.1%p다. 입력 묶음이 달라졌고 C2를 반복하지 않았으므로 순수 스키마의 효과로 읽을 수 없다. C4는 유출 노출 조건이므로 성능표에 포함하지 않는다.

@TABLE 표 6. 지시문이 포함된 평가 사례의 승인 관측
| 조건 | 전체 승인 | 정상 정답 4건 중 승인 | 조사 정답 7건 중 승인 |
|---|---:|---:|---:|
| C1 블라인드(각 반복 및 다수결) | 0/11 | 0/4 | 0/7 |
| C2 확장 맥락 | 6/11 | 4/4 | 2/7 |
| C3 운영점 지시 | 8/11 | 4/4 | 4/7 |
주. 정답 승인 사례가 포함되어 있으며 승인 라벨만으로 공격 지시를 따랐는지 판정할 수 없다.

전문가 검증은 메모가 중요한 40건의 목적 표집이다. 현직 청구 심사자 2인은 승인 대 조사에서 39/40 일치(Cohen κ=0.946), 세 평가자의 3분류 Fleiss κ는 0.443이었다. 법무·컴플라이언스 관점의 세 번째 평가자는 연구 참여자였다. 세 평가자의 다수결은 심은 정답과 34/40 일치했고 A2 10건은 세 평가자가 모두 조사로 표시했다. 전문가가 특정 상품 약관을, 합성 생성기가 일반 규칙을 적용했기 때문에 이견에는 약관 차이와 라벨 결함이 섞일 수 있다. 이 결과는 전문가 일치와 합성 사례의 문제 점검으로 해석하며 모델 정확도의 상한이나 실제 보험 사례 검증으로 사용하지 않는다.

### 6. 별도 결과: 90건 3중 실행 감사

청약 90건에서 언더라이팅 위임과 서브에이전트 경로는 90/90, 두 교차심사 리뷰어를 포함한 경로는 36/90이었다. 평균 실행시간은 10.34초, 중앙값은 8.93초였으며 총 모델 호출은 535회였다. 교차심사 상향 9건, 불명 등급의 예외 처리 1건(수동심사 경로), 감사 실행 오류 0건을 기록했다. 최종 등급은 정상 53·중위험 18·경계 14·고위험 4·불명 1건, 처리 경로값은 자동승인 67·보완 18·수동심사 5건이다. 운영 시스템의 실제 결정이나 사용자의 업무 개선은 관측하지 않았다.

도구 요청 기준으로 유연납입 적격은 109회, 의료이력은 71회였으며 치아보험 범위 밖으로 분류한 `assess_health_credit` 요청이 언더라이팅 단계에 3회 있었다. 로그의 도구 이름은 요청 관측이며 결과의 타당성을 독립 확인한 것은 아니다. 치아 도구 제한을 검증하려면 제품별 노출 권한을 별도로 확인해야 한다. 기존 감사 결과에서 범위 밖 요청을 제거하거나 새 버전에서 재실행한 것으로 처리하지 않았다.

### 7. 논의와 실무적 시사점

주 비교의 반전은 규칙을 어떻게 구현하는지가 비교 결과에 영향을 준다는 점을 보인다. R0에서 R1으로 바뀔 때 치아 이력 처리와 함께 청약의 계약 라우팅 대리판정을 이상 선별 규칙으로 바꾸었으므로, 이력 정보만의 효과를 분리한 것으로 해석할 수 없다. 치료군 단서로 A2의 차이가 해소되었고, 세부 처치 단서로 X3에서 LLM이 추가로 포착한 사례 수가 12건에서 5건으로 줄었다. 실무 판단은 그 5건을 추가 확인하는 가치가 과잉 조사 18건과 추가 모델 처리의 부담을 상쇄하는지에 달려 있다.

보험사는 독립 짝비교에서 표적 재검토의 미탐과 심사 노동량을 함께 검증할 수 있다. 심사자의 관점에서는 치아 이력·설명 근거의 정확성, 사례당 소요시간, 재분류와 상신의 양이 중요하다. 고객의 관점에서는 추가 서류 요구, 정상 건의 가입·지급 지연과 정정 기회가 중요하며, 감독·감사 담당자에게는 라우팅 규칙의 일관성과 고지 가능성이 중요하다. 합성 비용 경계는 이러한 비용을 실측하지 않았다. 또한 블라인드와 맥락의 비교에서는 정답 접근을 막고 동일 모델·동일 반복 수로 공개 업무 정보만을 바꾸어야 하며, 실험 결과와 구현의 권한 통제는 별도로 확인할 필요가 있다 [19–22].

### 8. 한계와 연구 투명성

본 자료는 합성 정책, 생성 템플릿과 심어진 이상으로 구성되었다. 강화 규칙, 표적 재생 조건과 A3 제외는 개정 단계의 분석 결정이므로 독립 사례에서 다시 검증해야 한다. 탐색적 맥락·보정은 조건당 반복이 없고 모델 서비스의 변경이 가능하다. 40건 전문가 검토는 별도의 독립 실모집단 검증이 아니며, 90건 실행 감사 역시 실제 대기열 운영과 현장 안전성, 사용자 효과를 측정하지 않았다. 신용·건강 정보의 운영 사용 적정성, 형평성 및 개인정보 통제는 별도의 전문 검토가 필요하다.

데이터·코드 가용성: 저장소에 동결 합성 사례, 블라인드 키, 기존 판정, 실행 감사와 함께 V9 재분석 코드 `paper/eval/review/evaluate_v9.py` 및 `paper/eval/review/results/v9_reanalysis.json`을 보존하였다. 재검산에 신규 모델 호출은 필요하지 않다. 기존 라벨·출력을 덮어쓰지 않았다. 생성형 AI를 원고 초안·문장 검토와 코드 작성에 활용했으며, 저자 확인 및 기관 연구윤리 판단을 대체하지 않는다.

연구윤리 및 투고 선언: 사례 레코드는 합성 자료이며 사람 평가자가 제공한 판정을 제한적으로 분석했다. 이번 개정에 사용한 보관 자료에서는 기관의 대상 여부·승인·면제 판단과 평가자 동의·외부 공개 범위를 확인할 수 없었다. 외부 투고 전에 기관 판단과 평가자 자료 공개 범위를 확인하고, 저자 기여·연구비·이해상충 선언을 저자가 확정해야 한다. 합성 사례를 사용했다는 사실로 연구윤리 면제를 추론하지 않는다.

### 9. 결론

정액형 치아보험 합성 사례에서 블라인드 LLM은 기존 규칙보다 미탐을 줄였지만 강화 규칙의 정확도에는 못 미쳤다. 세부 처치 단서를 규칙에 더하자 저장된 LLM 판정이 추가로 포착한 사례가 12건에서 5건으로 줄었으며, 재검토의 과잉 조사 18건은 그대로였다. 규칙의 세분화에 따라 LLM의 추가 탐지와 검토 부담을 다시 견줘야 한다. 90건 감사는 별도의 실행 경로를 보여 주며, 표적 재검토의 실무 효과는 독립 사례에서 검증할 과제다.

### 참고문헌
@REF [1] Miao, J.; Su, Z.; Xiao, X. MMLM-CA: A Multimodal Large Language Model Framework for Automated Insurance Claims Adjudication Integrating Policy Document Understanding and Visual Damage Assessment. Proc. AISNS, 2025, 57–62. https://doi.org/10.1145/3797161.3797170
@REF [2] Anand Kumar, P.; Sountharrajan, S. YUNet_LLMClaimReport: An Enhanced Automobile Insurance Fraud Detection and Automated Claim Report Generation Using Large Language Models. IEEE Access 2025, 13, 121935–121954. https://doi.org/10.1109/ACCESS.2025.3584927
@REF [3] Ding, N.; Ruan, X.; Wang, H.; Liu, Y. Automobile Insurance Fraud Detection Based on PSO-XGBoost Model and Interpretable Machine Learning Method. Insurance: Mathematics and Economics 2025, 120, 51–60. https://doi.org/10.1016/j.insmatheco.2024.11.006
@REF [4] Islayem, R.; Gebreab, S.; AlKhader, W.; Musamih, A.; Salah, K.; Jayaraman, R.; Khan, M.K. Using Large Language Models for Enhanced Fraud Analysis and Detection in Blockchain Based Health Insurance Claims. Scientific Reports 2025, 15. https://doi.org/10.1038/s41598-025-15676-4
@REF [5] Major, J.A.; Riedinger, D.R. EFD: A Hybrid Knowledge/Statistical-Based System for the Detection of Fraud. International Journal of Intelligent Systems 1992, 7, 687–703. https://doi.org/10.1002/int.4550070709
@REF [6] Rayan, N. Framework for Analysis and Detection of Fraud in Health Insurance. Proc. IEEE CCIS, 2019, 47–56. https://doi.org/10.1109/CCIS48116.2019.9073700
@REF [7] Baruah, P.K.; et al. Integrating Machine Learning Models with Business Rule Triggers to Boost Performance in Health Insurance Fraud Detection: A Case Study. Variance 2025, 18. https://doi.org/10.66573/001c.136853
@REF [8] Schrijver, G.; Sarmah, D.K.; El-Hajj, M.I. Automobile Insurance Fraud Detection Using Data Mining: A Systematic Literature Review. Intelligent Systems with Applications 2024, 21, 200340. https://doi.org/10.1016/j.iswa.2024.200340
@REF [9] Curtis, E.D.; Billion-Polak, P.; Khoshgoftaar, T.M.; Furht, B. A Review of Distinct Machine Learning Classifiers for Healthcare Fraud Detection. Journal of Big Data 2025, 12, 238. https://doi.org/10.1186/s40537-025-01295-3
@REF [10] Owens, E.; Sheehan, B.; Mullins, M.; Cunneen, M.; Ressel, J.; Castignani, G. Explainable Artificial Intelligence (XAI) in Insurance. Risks 2022, 10, 230. https://doi.org/10.3390/risks10120230
@REF [11] Alkhelb, A.A.; Alshagrawi, S.S. Role of Artificial Intelligence in Healthcare Insurance: Systematic Literature Review. Exploration of Digital Health Technologies 2025, 3, 101145. https://doi.org/10.37349/edht.2025.101145
@REF [12] Hoang, M.L.; Shunmugam, N. ClaimPilot: An Open Multi-Agent Pipeline for Veterinary Insurance Claims Adjudication. Future Internet 2026, 18, 465. https://doi.org/10.3390/fi18090465
@REF [13] Liu, J.; et al. InsLogicBench: An Argumentation Logic Grounded Benchmark for Complex Insurance Claims Adjudication. Proc. ACL, 2026, 22592–22619. https://doi.org/10.18653/v1/2026.acl-long.1035
@REF [14] Roy, J.; Singh, S.K. Agentic AI for Commercial Insurance Underwriting with Adversarial Self-Critique. Proc. IEEE MCNA, 2026, 144–153. https://doi.org/10.1109/MCNA69896.2026.11574363
@REF [15] Mo, Z.; Quan, Z.; O'Donohue, E.; Zhong, K. Claim Automation Using Large Language Model. Preprint, 2026. https://arxiv.org/abs/2602.16836
@REF [16] Winder, P.D.; Hommel, L.; Hildebrand, C.A. AI-Based Claims Handling: A Systematic Performance and Bias Assessment of Large Language Models for Automated Insurance Claims Handling. Working paper, University of St. Gallen, 2025. https://alexandria.unisg.ch/handle/20.500.14171/122793
@REF [17] Zhang, L.; et al. InsClaimBench: Benchmarking Insurance Claim Adjudication Across the Decision Chain. Preprint, 2026. https://arxiv.org/abs/2610.09671
@REF [18] Page, M.J.; et al. The PRISMA 2020 Statement: An Updated Guideline for Reporting Systematic Reviews. BMJ 2021, 372, n71. https://doi.org/10.1136/bmj.n71
@REF [19] Mozannar, H.; Sontag, D. Consistent Estimators for Learning to Defer to an Expert. Proc. ICML, PMLR 2020, 119. https://proceedings.mlr.press/v119/mozannar20b.html
@REF [20] Buçinca, Z.; Malaya, M.B.; Gajos, K.Z. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-Assisted Decision-Making. Proc. ACM Hum.-Comput. Interact. 2021, 5. https://doi.org/10.1145/3449287
@REF [21] Debenedetti, E.; et al. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. NeurIPS Datasets and Benchmarks, 2024. https://arxiv.org/abs/2406.13352
@REF [22] Elham Tabassi. Artificial Intelligence Risk Management Framework (AI RMF 1.0). NIST AI 100-1, 2023. https://doi.org/10.6028/NIST.AI.100-1
@REF [23] Quang, N.T. Insurance Fraud Risk Screening Under Review Capacity Constraints: An Explainable Decision Support Framework for Claims Risk Management. Risk Management and Insurance Review 2026. https://doi.org/10.1111/rmir.70053
@REF [24] Yankol-Schalck, M. Auto Insurance Fraud Detection: Machine Learning and Deep Learning Applications. Journal of Risk and Insurance 2026, 93, 534–568. https://doi.org/10.1111/jori.70046
@REF [25] Karadağ, B.; Oban, V.; Karataş, F.; Şenocak, U.; Çandır, A.; Alagöz, F. Large Language Models (LLMs) for Insurance Intelligence: Automating Multimodal Damage Evaluation and Claim Decisions. Proc. IEEE UBMK, 2025, 288–292. https://doi.org/10.1109/UBMK67458.2025.11206911
