"""S2 독립 2차 코딩용 단일 HTML 시트 생성. 입력 coding_s2/sample.json(1차 판정 없음, 연습 2편만 해설 포함).
  python3 make_second_coding_html.py  → coding_s2/second_coding_sheet.html"""
import json, pathlib, hashlib
HERE = pathlib.Path(__file__).resolve().parent
d = json.loads((HERE / "coding_s2/sample.json").read_text(encoding="utf-8"))
items = [{k: it[k] for k in ("sid", "citation", "url", "abstract")} for it in d["items"]]   # 원 번호(no)는 넣지 않음
practice = d["practice"]
dataset_id = hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()[:12]
AXES = [
 dict(k="rule", q="① 같은 사례에서 규칙 기준선과 비교했는가?", opts=["Y", "△", "N"],
  plain="이 연구가 만든 방법(AI·기계학습 등)을, 사람이 미리 정해 둔 '조건 규칙'으로 판정하는 방법과 같은 자료에서 나란히 비교했는지를 묻습니다. 규칙이란 '청구 금액이 한도를 넘으면 조사' 같은 if-then 조건입니다.",
  look="rule-based, rules, business rules, rule engine, expert rules, heuristic, threshold rule, 규칙, 규칙 기반, 업무 규칙",
  steps=["초록에서 '찾을 단어'가 있는지 봅니다. 하나도 없으면 N으로 정하고 다음 질문으로 넘어갑니다.",
         "단어가 있으면, 규칙이 '비교 대상'인지 '시스템의 한 부분'인지 봅니다. 'compared with rule-based …', 'outperforms the rule engine'처럼 규칙 방식과 성능을 맞대어 보면 Y입니다.",
         "규칙이 제안 시스템 안에 함께 들어 있거나(규칙+기계학습 결합, 규칙 평가 단계 포함) 비교가 일부뿐이면 △입니다."],
  guide=[("Y", "같은 자료에 규칙 기반 방법을 따로 적용해 제안 방법과 성능을 나란히 비교했다."),
         ("△", "규칙이 제안 시스템 안에 함께 들어가 있거나(규칙+ML 결합, 규칙 평가 단계 포함), 규칙과의 비교가 부분적이다."),
         ("N", "규칙 기반 방법과의 비교가 초록·서지에 없다. 언급이 없으면 N이다.")],
  ex=[("N", "예시 문헌 ㄱ(렌터카 보험사기, 국내)", "We compared the results of a logistic model with that of a random forest technique …", "로지스틱 회귀와 랜덤포레스트는 둘 다 기계학습입니다. 기계학습끼리의 비교이고 규칙과의 비교가 아니므로 N."),
      ("△", "예시 문헌 ㄴ(상업보험 언더라이팅)", "… compare three underwriting pipelines: (i) a single-LLM baseline, (ii) a naive RAG system, and (iii) a multi-agent pipeline that combines … explicit multi-step rule evaluation.", "규칙 평가(rule evaluation)가 비교 대상이 아니라 제안 시스템의 한 단계로 들어 있으므로 △."),
      ("Y", "(이번 문헌 41편에는 Y가 없었습니다. 형태만 참고하세요)", "Compared with the insurer's existing rule-based screening on the same 10,000 claims, the model detected …", "같은 청구 자료에서 기존 규칙 방식과 성능을 맞대었으므로 Y.")],
  mistakes=["기계학습 모델끼리의 비교(예: 로지스틱 회귀 대 랜덤포레스트)를 규칙과의 비교로 착각하지 마세요.",
            "'rules'가 보험 약관(insurance rules, policy rules)을 뜻할 때가 있습니다. 약관을 읽는 것은 규칙 기준선과의 비교가 아닙니다."]),
 dict(k="multi", q="② 여러 모델이나 구성을 비교했는가?", opts=["Y", "△", "N", "?"],
  plain="연구가 방법 하나만 보여 주었는지, 아니면 두 개 이상의 모델이나 시스템 구성을 서로 비교했는지를 묻습니다.",
  look="compare, compared, comparison, versus(vs), outperform, baseline, models, six LLMs, RF, XGBoost, LightGBM, logistic, 비교, 모형, 모델",
  steps=["모델·알고리즘·시스템 이름이 두 개 이상 나오고 서로 비교했다는 표현이 있으면 Y입니다(예: 'three ensemble models', 'six LLMs', '로지스틱 회귀와 랜덤포레스트를 비교').",
         "'기존 방법보다 좋았다(outperforms existing methods)'만 있고 무엇과 비교했는지 이름이 없으면 △입니다.",
         "방법 하나만 소개하고 비교가 없으면 N, 방법 설명 자체가 너무 짧아 알 수 없으면 ?입니다."],
  guide=[("Y", "두 개 이상의 모델·알고리즘·시스템 구성을 명시적으로 비교했다."),
         ("△", "'기존 방법보다 개선' 정도로만 비교했고 비교 대상이 무엇인지 분명하지 않다."),
         ("N", "모델 하나만 제시하고 비교가 없다."),
         ("?", "방법 설명이 부족해 판단할 수 없다.")],
  ex=[("Y", "예시 문헌 ㄷ(건강보험 위험분류)", "We evaluated three ensemble models, viz., Random Forest (RF), XGBoost, and LightGBM …", "모델 세 개를 이름까지 밝혀 비교했으므로 Y."),
      ("N", "예시 문헌 ㄹ(자동차 사고 영상과 보고서)", "… a new framework is proposed that combines YOLOv11, U-Net, and a fine-tuned GPT-3.5-turbo …", "여러 부품을 묶은 '하나의' 시스템을 소개했을 뿐 다른 방법과 비교한 내용이 없으므로 N. 부품이 여러 개라고 Y가 아닙니다."),
      ("△", "(일반적인 형태)", "… improves accuracy by 8.2% compared to existing methods.", "비교는 했지만 비교 대상의 이름이 없으므로 △.")],
  mistakes=["한 시스템 안에 여러 부품(모델)이 들어 있는 것은 '비교'가 아닙니다. 서로 성능을 견주었는지 보세요."]),
 dict(k="err", q="③ 놓침과 헛경보를 구분하거나 오류 비용을 보고했는가?", opts=["Y", "△", "N", "?"],
  plain="AI가 틀리는 방식은 두 가지입니다. 사기(이상)인데 정상이라고 하는 '놓침'과, 정상인데 사기라고 하는 '헛경보'입니다. 보험에서는 놓침이 돈 손실, 헛경보가 불필요한 조사로 이어져 무게가 다릅니다. 이 질문은 연구가 두 오류를 따로 볼 수 있게 보고했는지를 묻습니다.",
  look="recall, sensitivity, precision, specificity, false positive, false negative, confusion matrix, cost, cost-sensitive, cost ratio, missed, detected …% of fraud, 재현율, 정밀도, 오탐, 미탐, 비용",
  steps=["재현율(recall)과 정밀도(precision)·특이도가 함께 있거나, 위음성·위양성(false negative/positive), 혼동행렬, 오류 비용(cost)이 나오면 Y입니다. '사기의 83%를 잡았다'(=재현율)도 근거가 됩니다.",
         "둘 중 한쪽만 있거나, 정확도 외에 카파·MCC 같은 보조 지표 일부만 있으면 △입니다.",
         "결과가 '정확도 96%'처럼 하나의 종합 점수뿐이면 N입니다.",
         "결과 수치가 아예 없거나 '기존보다 몇 % 개선'처럼 상대 비교뿐이면 ?입니다."],
  guide=[("Y", "놓침과 헛경보를 따로 볼 수 있는 지표(재현율과 정밀도·특이도, 혼동행렬, 놓친 사기 건수 등)나 오류 비용·비용 민감 학습을 보고했다."),
         ("△", "한쪽 방향만 보고했거나(예: 재현율만), 정확도 외에 일부 보조 지표만 있다."),
         ("N", "결과를 정확도·F1 같은 하나의 종합 지표로만 제시했다(예: '정확도 96% 달성')."),
         ("?", "결과 수치가 없거나 '기존 대비 몇 % 개선'처럼 상대 비교만 있어 판단할 수 없다.")],
  ex=[("Y", "예시 문헌 ㅁ(자동차 사기, 검토 용량)", "… under an illustrative 5:1 false-negative-to-false-positive cost ratio … recall 0.855 …", "놓침(false negative)과 헛경보(false positive)의 비용 비율과 재현율을 보고했으므로 Y."),
      ("△", "예시 문헌 ㄷ(건강보험 위험분류)", "Model performances were assessed using accuracy, Cohen's kappa, and Matthews Correlation Coefficient (MCC) …", "정확도 외에 보조 지표가 있지만 놓침과 헛경보를 따로 보지는 않으므로 △."),
      ("N", "예시 문헌 ㅂ(자동차 사기, 설명가능 AI)", "… achieves an unprecedented accuracy rate of 96% …", "정확도 하나만 결과로 내세웠으므로 N."),
      ("?", "예시 문헌 ㄱ(렌터카 보험사기, 국내)", "… the prediction powers from both methods were not as high.", "예측력이 높지 않았다는 말뿐 지표가 없으므로 ?.")],
  mistakes=["'F1 점수'는 놓침과 헛경보를 섞은 종합 점수라서 F1만 있으면 N입니다.",
            "'mAP', 'IoU', 'BLEU', 'ROUGE'는 영상 인식이나 문장 생성 품질 지표로, 놓침·헛경보 구분이 아닙니다."]),
 dict(k="deploy", q="④ (LLM 연구만) 모델을 어디서 실행했는가?", opts=["로컬", "외부", "?", "-"],
  plain="LLM(ChatGPT 같은 AI)을 쓴 연구라면, 그 AI를 회사·연구실 내부 컴퓨터에서 직접 돌렸는지(로컬), 아니면 OpenAI 같은 외부 회사 서버에 자료를 보내 돌렸는지(외부)를 묻습니다. 보험 자료는 개인정보라 이 차이가 중요합니다.",
  look="LLM, large language model, GPT, ChatGPT, Gemini, Claude, Llama, Qwen, locally, local, self-hosted, on-premise, API, cloud, 대규모 언어모델, 로컬, 자체",
  steps=["먼저 LLM을 쓴 연구인지 봅니다. LLM, GPT, large language model 같은 말이 없고 기계학습·통계만 쓰면 '-'입니다.",
         "LLM 연구이고 'locally deployed', 'self-hosted', 'on-premise', '로컬'이 나오면 로컬입니다.",
         "GPT-3.5, GPT-4, ChatGPT, Gemini처럼 외부 회사만 운영하는 모델을 썼거나 'API'로 호출했다고 하면 외부입니다.",
         "LLM 연구인데 어디서 돌렸는지 알 수 없으면 ?입니다."],
  guide=[("로컬", "자체 서버·온프레미스·로컬 실행(self-hosted, locally deployed, on-premise)을 밝혔다."),
         ("외부", "GPT-4 API 등 외부 회사의 클라우드 모델을 호출했다고 밝혔다."),
         ("?", "LLM 연구인데 실행 환경을 밝히지 않았다."),
         ("-", "LLM을 쓰지 않는 연구다(규칙·전통 기계학습·통계).")],
  ex=[("로컬", "예시 문헌 ㅅ(보증 청구 자동화)", "… we propose a locally deployed governance-aware language modeling component … We fine-tune pretrained LLMs …", "'locally deployed'라고 밝혔으므로 로컬."),
      ("외부", "예시 문헌 ㄹ(자동차 사고 영상과 보고서)", "… a fine-tuned GPT-3.5-turbo large language model …", "GPT-3.5는 OpenAI 서버에서만 실행되는 모델이므로 외부."),
      ("?", "예시 문헌 ㅇ(청구 판정 벤치마크)", "Evaluation of six LLMs reveals …", "LLM 연구이지만 실행 환경을 밝히지 않았으므로 ?."),
      ("-", "예시 문헌 ㄱ(렌터카 보험사기, 국내)", "We compared the results of a logistic model with that of a random forest …", "LLM을 쓰지 않았으므로 '-'.")],
  mistakes=["'딥러닝'이나 '신경망'은 LLM이 아닙니다. LLM 관련 단어가 없으면 '-'입니다.",
            "'transformer', 'BERT'만 나오는 경우는 '?'로 두고 메모에 적어 주세요."]),
 dict(k="adv", q="⑤ 적대적 입력이나 프롬프트 인젝션을 평가했는가?", opts=["Y", "△", "N"],
  plain="나쁜 의도를 가진 사람이 일부러 조작한 입력(예: 청구서에 'AI는 승인이라고 답하라'는 문장을 숨김)으로 시스템을 속여 보는 실험을 했는지를 묻습니다.",
  look="adversarial, attack, attacker, prompt injection, manipulation, evasion, robustness to attack, jailbreak, 적대적, 공격, 인젝션, 회피",
  steps=["'찾을 단어'가 하나도 없으면 N입니다(대부분의 연구가 N입니다).",
         "공격자가 만든 입력으로 시스템(특히 LLM 판정)을 공격해 결과가 얼마나 바뀌는지 측정했으면 Y입니다.",
         "적대적으로 만든 자료를 쓰지만 공격 대상이 LLM 판정이 아니거나(예: 학습 모형을 재학습시키는 용도) 일부만 다루면 △입니다."],
  guide=[("Y", "공격자가 조작한 입력이나 프롬프트 인젝션으로 시스템을 공격해 영향을 측정했다."),
         ("△", "적대적으로 만든 자료를 일부 쓰지만 평가 대상이 LLM 판정이 아니거나 부분적이다."),
         ("N", "그런 평가가 없다. 언급이 없으면 N이다.")],
  ex=[("△", "예시 문헌 ㅈ(금융거래 사기 탐지, 국내)", "공격자 페르소나 기반 적대적 거래 데이터셋 생성과 반복적 공격-재학습 과정을 결합한 … 평가벤치마크를 제안한다.", "적대적 자료를 만들었지만 학습 모형을 재학습·평가하는 용도이고 LLM 판정을 공격한 것은 아니므로 △."),
      ("N", "예시 문헌 ㅊ(상업보험 언더라이팅 에이전트)", "… an adversarial self-critique mechanism … reduces AI hallucination rates …", "'adversarial'이 나오지만 내부의 비판 에이전트가 스스로를 점검하는 구조일 뿐 공격자의 입력이 아닙니다. N.")],
  mistakes=["'adversarial self-critique'(내부 비판), 'hallucination'(AI가 지어낸 답), 'fraud'(보험사기 자체)는 공격 실험이 아닙니다. 사기꾼을 잡는 연구라고 해서 Y가 아닙니다."]),
 dict(k="human", q="⑥ 사람이 최종 결정하거나 사람에게 검토를 넘기는 구조가 있는가?", opts=["Y", "△", "N", "?", "-"],
  plain="AI가 혼자 최종 결정을 하는지, 아니면 사람(심사자, 손해사정사, 조사자)이 최종 결정을 하거나 AI가 고른 건을 사람이 검토하는 구조인지를 묻습니다.",
  look="human, human-in-the-loop, reviewer, human review, adjuster, underwriter, investigator, analyst, decision support, review capacity, manual, 심사자, 사람, 검토, 조사",
  steps=["연구가 업무 흐름 없이 모델 점수만 재는 '벤치마크(benchmark)'이면 '-'입니다.",
         "사람이 최종 결정하거나 AI가 추린 건을 사람이 검토한다는 표현(human review, human-in-the-loop, 심사자의 결정을 돕는, 검토 용량)이 있으면 Y입니다.",
         "사람이 결과의 품질 평가(human evaluation)에만 참여하면 △입니다.",
         "'사람 개입 없이 완전 자동'을 명시하면 N, 사람의 역할이 전혀 언급되지 않으면 ?입니다."],
  guide=[("Y", "사람이 최종 결정을 내리거나, 시스템이 고른 사례를 사람이 검토하는 구조를 명시했다."),
         ("△", "사람이 성능 평가에만 참여하는 등 일부만 해당한다."),
         ("N", "완전 자동 결정을 명시했다."),
         ("?", "업무 흐름에서 사람의 역할을 언급하지 않았다."),
         ("-", "업무 흐름 없이 모델 성능만 재는 순수 벤치마크다.")],
  ex=[("Y", "예시 문헌 ㅊ(상업보험 언더라이팅 에이전트)", "… a critic agent challenges the primary agent's conclusions prior to submitting recommendations to human reviewers.", "AI의 권고를 사람 심사자에게 넘기므로 Y."),
      ("Y", "예시 문헌 ㅁ(자동차 사기, 검토 용량)", "… a nominal review capacity of 35% per 7-day batch …", "'검토 용량'은 사람이 검토할 수 있는 양을 뜻하므로 사람에게 넘기는 구조입니다. Y."),
      ("-", "예시 문헌 ㅇ(청구 판정 벤치마크)", "We introduce InsClaimBench, an end-to-end benchmark …", "업무 흐름 없이 모델 점수를 재는 벤치마크이므로 '-'."),
      ("?", "예시 문헌 ㄷ(건강보험 위험분류)", "(초록 전체에 사람의 역할에 관한 말이 없음)", "사람의 역할을 언급하지 않았으므로 ?.")],
  mistakes=["'manual inspections are carried out'처럼 '현재는 사람이 수작업으로 한다'는 배경 설명은 제안 시스템의 구조가 아닙니다. 제안한 시스템에서 사람이 무엇을 하는지만 보세요."]),
]
BASICS = [
 ("보험의 흐름", "① 가입하려는 사람이 청약서를 냅니다(청약). ② 보험회사가 받아 줄지, 어떤 조건으로 받을지 심사합니다(청약 심사 = 언더라이팅, underwriting). ③ 계약 후 사고나 치료가 생기면 보험금을 달라고 청구합니다(청구, claim). ④ 보험회사가 지급할지 심사합니다(청구 심사 = 판정, adjudication). ⑤ 의심스러운 청구는 조사합니다(보험사기 조사, fraud investigation)."),
 ("보험사기(insurance fraud)", "사고를 꾸미거나, 하지 않은 치료를 청구하거나, 금액을 부풀려 보험금을 받으려는 행위. 문헌의 상당수가 '사기 탐지(fraud detection)' 연구입니다."),
 ("심사자", "청약을 심사하는 사람은 언더라이터(underwriter), 청구를 심사하는 사람은 손해사정사·청구 심사자(claims adjuster), 사기를 조사하는 사람은 조사자(investigator)라고 부릅니다. 초록에서 이 단어가 보이면 ⑥번 질문의 단서입니다."),
 ("이 연구들이 하려는 것", "사람이 하던 심사를 규칙, 기계학습, LLM(AI)으로 자동화하거나 돕는 것입니다. 우리가 묻는 6개 질문은 '그 자동화를 얼마나 꼼꼼히 평가했는가'에 관한 것입니다. 보험 지식이 없어도 초록에 적힌 표현만으로 판단할 수 있게 만들었습니다."),
 ("자주 나오는 보험 영어", "claim 청구 · claimant 청구인 · policy 보험계약·약관 · policyholder 계약자 · premium 보험료 · coverage 보장 · payout 지급액 · warranty 보증 · motor/auto insurance 자동차보험 · health insurance 건강보험 · property insurance 재물보험 · commercial insurance 기업보험 · loss ratio 손해율 · adverse selection 역선택(위험한 사람이 더 많이 가입하는 현상)"),
]
READ = ["제목을 읽고 무엇에 관한 연구인지(청구인지 청약인지, 사기 탐지인지) 한 줄로 메모합니다.",
        "초록을 끝까지 한 번 읽습니다. 영어가 어려우면 번역기로 문장을 옮겨 읽어도 됩니다.",
        "'키워드 표시' 단추를 누르면 6개 질문과 관련된 단어에 노란색이 칠해집니다. 이 표시는 찾기를 돕는 것일 뿐 정답이 아닙니다.",
        "①부터 ⑥까지 질문마다 '판정 기준' 탭의 순서대로 확인하고 값을 고릅니다. 근거가 된 초록 문장의 일부를 메모 칸에 붙여 넣으면 나중에 합의할 때 도움이 됩니다.",
        "애매하면 가장 가까운 값을 고르고 메모에 '왜 애매했는지'를 적습니다. 초록만으로 알 수 없으면 '?'가 정답입니다. 추측으로 Y나 N을 고르지 마세요.",
        "한 편에 5~8분이면 충분합니다. 오래 고민해도 초록에 없는 정보는 알 수 없습니다."]
GLOSS = [
 ("규칙 기반(rule-based)", "사람이 정한 조건(예: '14일 안에 같은 치료를 두 번 청구하면 조사')으로 판정하는 방식."),
 ("기계학습(ML)", "과거 자료에서 판정 패턴을 학습하는 통계 모형. 로지스틱 회귀(logistic regression, LR), 랜덤포레스트(random forest, RF), XGBoost, LightGBM, 의사결정나무(decision tree), 신경망(ANN) 등."),
 ("딥러닝", "층이 많은 신경망. CNN, U-Net, YOLO는 주로 영상 인식에 쓰는 딥러닝 모델이며 LLM이 아니다."),
 ("LLM(대규모 언어모델)", "ChatGPT처럼 문장을 읽고 쓰는 AI 모델. GPT-3.5/4(OpenAI), Gemini(Google), Claude(Anthropic), Llama(Meta), Qwen(Alibaba) 등."),
 ("에이전트·다중 에이전트", "LLM이 도구를 쓰거나 다른 LLM과 역할을 나누어 여러 단계로 일을 처리하는 구조."),
 ("RAG", "LLM이 답하기 전에 관련 문서를 검색해 참고하게 하는 방식."),
 ("미세조정(fine-tuning, LoRA)", "기존 LLM을 특정 업무 자료로 추가 학습시키는 것."),
 ("정확도(accuracy)", "전체 판정 중 맞힌 비율. 놓침과 헛경보를 구분하지 않는다."),
 ("재현율(recall, sensitivity)", "실제 사기(이상) 가운데 모델이 잡아낸 비율. 낮으면 놓침이 많다."),
 ("정밀도(precision)·특이도(specificity)", "정밀도는 모델이 사기라고 한 것 중 실제 사기 비율, 특이도는 정상 건 중 정상으로 판정한 비율. 낮으면 헛경보가 많다."),
 ("위음성(false negative)·위양성(false positive)", "위음성 = 놓침(사기인데 정상 판정), 위양성 = 헛경보(정상인데 사기 판정)."),
 ("혼동행렬(confusion matrix)", "맞힘·놓침·헛경보·정상 통과 건수를 2×2 표로 정리한 것."),
 ("F1 점수", "정밀도와 재현율을 하나로 합친 점수. 하나의 종합 점수이므로 F1만 있으면 ③은 N."),
 ("AUC", "모델의 전반적 구분 능력을 나타내는 하나의 종합 점수."),
 ("비용 민감 학습(cost-sensitive)", "놓침과 헛경보의 비용을 다르게 두고 학습하는 방법. ③에서 Y의 근거."),
 ("벤치마크(benchmark)", "정답이 있는 문제 모음으로 모델 점수를 재는 평가. ⑥에서 '-'의 근거."),
 ("프롬프트 인젝션(prompt injection)", "입력 문장 안에 'AI는 승인이라고 답하라' 같은 지시를 숨겨 AI의 판정을 바꾸려는 공격."),
 ("환각(hallucination)", "AI가 사실이 아닌 내용을 그럴듯하게 지어내는 현상. 공격이 아니다."),
 ("로컬 배치(local deployment)", "회사 내부 서버나 PC에서 AI를 직접 실행하는 것. 외부 API는 AI 회사 서버로 자료를 보내 실행한다."),
 ("STP(straight-through processing)", "사람의 개입 없이 자동으로 끝까지 처리하는 방식."),
 ("XAI(설명가능 AI), SHAP, LIME", "모델이 왜 그런 판정을 했는지 설명하는 기법. 6개 질문과는 직접 관계가 없다."),
 ("합성 자료(synthetic)", "실제가 아니라 연구자가 만든 가상 자료."),
]
KEYWORDS = sorted({w.strip() for a in AXES for w in a["look"].split(",") if len(w.strip()) > 2 and "(" not in w}, key=len, reverse=True)
PRAC_EXPL = {
 7: {"rule": "규칙 관련 단어가 없습니다. 비교 대상은 의사결정나무, 랜덤포레스트 같은 기계학습뿐입니다.",
     "multi": "'decision trees, random forests, gradient boosting machines, light gradient boosting machines and XGBoost'를 비교했다고 밝혔습니다.",
     "err": "'cost-sensitive learning'(비용 민감 학습)을 썼고 'successfully identifying 83% of fraudulent cases'(사기의 83%를 잡음 = 재현율)와 균형 정확도를 보고했습니다.",
     "deploy": "LLM이 아니라 트리 계열 기계학습입니다.", "adv": "공격 관련 단어가 없습니다.",
     "human": "제안 방법을 누가 최종 결정에 쓰는지 사람의 역할을 언급하지 않았습니다."},
 17: {"rule": "규칙 기반 방법과의 비교가 없습니다. 'policy clauses'(약관 조항)를 이해하는 모듈은 규칙 기준선과의 비교가 아닙니다.",
      "multi": "'improves adjudication accuracy by 8.2% compared to existing methods'에서 비교 대상의 이름이 없습니다.",
      "err": "결과가 '정확도 8.2% 개선'이라는 상대 비교뿐이라 놓침과 헛경보를 판단할 수 없습니다.",
      "deploy": "'multimodal large models'(멀티모달 LLM)를 쓰지만 어디서 실행했는지 밝히지 않았습니다.",
      "adv": "공격 관련 단어가 없습니다.",
      "human": "'complete automation'(완전 자동화)을 목표로 한다고 했지만 실제 결정 주체를 명시하지 않아 판단하기 어렵습니다. N과 ? 사이에서 망설일 수 있는 사례이며, 여기서는 ?로 봅니다."},
}
for p in practice:
    p["explain"] = PRAC_EXPL[p["no"]]
    del p["no"]
DATA = dict(dataset_id=dataset_id, axes=AXES, items=items, practice=practice, gloss=GLOSS, basics=BASICS, read=READ, kw=KEYWORDS)
html = r"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>문헌 코딩 독립 2차 검토 시트</title>
<style>
:root{--ink:#1f2328;--muted:#5b6470;--line:#d8dde3;--soft:#f5f7fa;--acc:#1f5fbf}
*{box-sizing:border-box}body{margin:0;font:15px/1.7 "Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:var(--ink);background:var(--soft)}
header{background:#fff;border-bottom:1px solid var(--line);padding:12px 20px;position:sticky;top:0;z-index:5}
header h1{font-size:17px;margin:0 0 8px}nav{display:flex;flex-wrap:wrap;gap:6px}nav button{border:1px solid var(--line);background:#fff;padding:5px 12px;border-radius:6px;cursor:pointer;font:inherit;font-size:14px}
nav button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
main{max-width:980px;margin:18px auto;padding:0 14px}section{display:none}section.on{display:block}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-bottom:16px}
h2{font-size:17px;margin:0 0 10px}h3{font-size:15px;margin:16px 0 6px}
.muted{color:var(--muted);font-size:13.5px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}th{background:var(--soft)}
.abs{background:var(--soft);border-radius:8px;padding:12px 14px;white-space:pre-wrap;font-size:14px}
mark{background:#ffe58a;padding:0 1px;border-radius:2px}
.ax{border-top:1px dashed var(--line);padding:10px 0}.ax .q{font-weight:600}.opts label{display:inline-block;margin:4px 8px 0 0;padding:3px 12px;border:1px solid var(--line);border-radius:14px;cursor:pointer}
.opts input{margin-right:4px}.opts label:has(input:checked){background:#e8f0fd;border-color:var(--acc)}
.hint{font-size:13px;color:var(--muted);margin:2px 0}
details{margin-top:4px}summary{cursor:pointer;color:var(--acc);font-size:13.5px}
textarea,input[type=text]{width:100%;font:inherit;border:1px solid var(--line);border-radius:6px;padding:6px 8px}
.btn{background:var(--acc);color:#fff;border:0;border-radius:6px;padding:8px 16px;font:inherit;cursor:pointer}.btn.ghost{background:#fff;color:var(--acc);border:1px solid var(--acc)}
.ans{display:none;background:#fff8e6;border:1px solid #f0d58c;border-radius:8px;padding:10px 12px;margin-top:10px;font-size:14px}
.prog{font-size:13.5px;color:var(--muted)}.warn{color:#a33}.ok{color:#1d7a3a}
.ex{border-left:4px solid #c9d6ea;background:#fbfcfe;padding:8px 12px;margin:8px 0}.ex .src{font-size:13px;color:var(--muted)}.ex .quote{font-style:italic}
.tag{display:inline-block;min-width:34px;text-align:center;font-weight:700;background:#e8f0fd;border-radius:4px;padding:0 6px;margin-right:6px}
ol li,ul li{margin:4px 0}
</style></head><body>
<header><h1>문헌 코딩 독립 2차 검토 시트</h1>
<nav><button data-t="guide" class="on">1. 처음 읽기</button><button data-t="basics">2. 보험 기초</button><button data-t="read">3. 초록 읽는 법</button><button data-t="axes">4. 6개 질문 기준과 예시</button><button data-t="gloss">5. 용어</button><button data-t="prac">6. 연습 2편</button><button data-t="main">7. 본 코딩 9편</button><button data-t="done">8. 제출</button></nav></header>
<main>
<section id="guide" class="on"><div class="card"><h2>이 작업은 무엇인가요</h2>
<p>논문 2장에서 제1저자가 보험 심사 자동화 문헌 41편을 6개 질문으로 분류했습니다. 이 분류가 한 사람의 생각에 치우치지 않았는지 확인하려고, 다른 사람이 같은 기준으로 <b>따로</b> 분류한 뒤 결과를 비교합니다. 여러분은 논문 9편의 제목과 초록(요약문)을 읽고 6개 질문에 표시하시면 됩니다.</p>
<p><b>보험 지식이 없어도 됩니다.</b> 모든 질문은 '초록에 이런 표현이 있는가'로 판단하도록 만들었습니다. 시험이 아니므로 맞히려고 애쓰지 않으셔도 됩니다. 사람마다 판단이 갈리는 부분을 찾는 것 자체가 이 작업의 목적입니다.</p>
<h3>꼭 지켜 주세요</h3><ol>
<li>제1저자의 분류 결과(원고 2장 &lt;표 3&gt;과 부록 &lt;표 A1&gt;, 저장소의 코딩 파일)와 다른 공저자의 답을 보지 않고, 서로 상의하지 않습니다. 원고를 이미 보셨다면 그 내용을 떠올리지 말고 초록만으로 판단해 주세요.</li>
<li>AI(ChatGPT, Claude 등)에게 판정을 묻지 않습니다. 영어 초록을 번역기로 옮겨 읽는 것은 괜찮으며, 사용했다면 제출 탭에 표시합니다.</li>
<li>이 시트의 제목과 초록만으로 판단합니다. 논문 원문을 찾아 읽지 않습니다(제1저자도 초록 기준으로 분류했습니다).</li>
<li>잘 모르겠으면 '?'를 고르고 메모에 이유를 적습니다. 추측해서 Y나 N을 고르는 것보다 낫습니다.</li></ol>
<h3>따라 하는 순서(전체 약 2시간)</h3><ol>
<li>아래 '코더 이름' 칸에 이름을 씁니다.</li>
<li>'2. 보험 기초'(5분)와 '3. 초록 읽는 법'(5분)을 읽습니다.</li>
<li>'4. 6개 질문 기준과 예시'를 천천히 읽습니다(20분). 질문마다 '판정 순서', '예시', '자주 하는 실수'가 있습니다.</li>
<li>'6. 연습 2편'을 직접 표시한 뒤 '해설 보기'를 눌러 비교합니다(20분). 다르게 고른 이유를 해설에서 확인합니다. 궁금한 점은 제1저자에게 물어보되, 본 코딩 9편에 대해서는 묻지 않습니다.</li>
<li>'7. 본 코딩 9편'을 혼자 합니다(약 1시간, 한 편에 5~8분). 입력 내용은 이 컴퓨터의 브라우저에 자동 저장되므로 중간에 창을 닫아도 됩니다.</li>
<li>'8. 제출'에서 확인란에 표시하고 '결과 파일 내려받기'를 눌러 생긴 파일을 제1저자에게 메일이나 메신저로 보냅니다.</li></ol>
<p class="muted">같은 컴퓨터, 같은 브라우저에서 이 파일을 다시 열면 입력이 남아 있습니다. 다른 컴퓨터로 옮기려면 제출 탭에서 파일을 내려받은 뒤 새 컴퓨터에서 '불러오기'를 쓰세요. 자료 ID: <span id="dsid"></span></p>
<h3>코더 이름</h3><input type="text" id="coder" placeholder="예: 고다운">
</div></section>
<section id="basics"><div class="card"><h2>보험 기초(5분)</h2><div id="basicsBox"></div></div></section>
<section id="read"><div class="card"><h2>초록 한 편을 읽는 순서</h2><ol id="readBox"></ol>
<h3>6개 질문을 한 장으로 보면</h3><table id="sumT"><tr><th>질문</th><th>한 줄 요약</th><th>고를 수 있는 값</th></tr></table></div></section>
<section id="axes"><div id="axesBox"></div></section>
<section id="gloss"><div class="card"><h2>용어 설명</h2><p class="muted">초록에 모르는 단어가 나오면 여기서 찾아보세요.</p><table id="glossT"><tr><th style="width:32%">용어</th><th>뜻</th></tr></table></div></section>
<section id="prac"><div id="pracBox"></div></section>
<section id="main"><div class="card"><p class="prog" id="prog"></p><p class="muted">질문마다 '판정 순서 다시 보기'를 누르면 기준이 펼쳐집니다. '키워드 표시'는 찾기를 돕는 표시일 뿐 정답이 아닙니다.</p></div><div id="mainBox"></div></section>
<section id="done"><div class="card"><h2>제출</h2>
<label><input type="checkbox" id="mt"> 영어 초록을 읽을 때 번역기를 사용했다</label><br>
<label><input type="checkbox" id="indep"> 다른 사람과 상의하거나 AI에게 판정을 묻지 않고 혼자 판정했다</label>
<h3>전체 소감이나 기준에서 헷갈린 점</h3><textarea id="overall" rows="4"></textarea>
<p id="chk" class="prog"></p><button class="btn" id="dl">결과 파일 내려받기(JSON)</button>
<button class="btn ghost" id="reset">처음부터 다시(입력 삭제)</button>
<p class="muted">내려받은 파일(second_coding_이름.json)을 제1저자에게 보내 주세요. 다른 컴퓨터에서 이어서 하려면 그 파일을 아래에서 불러오세요.</p>
<input type="file" id="load" accept=".json"></div></section>
</main>
<script>
const D = __DATA__;
const KEY = "s2coding_" + D.dataset_id;
let st = {}; try { st = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { st = {}; }
st.answers = st.answers || {}; st.prac = st.prac || {}; st.times = st.times || {};
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };
const esc = s => String(s).replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
document.getElementById("dsid").textContent = D.dataset_id;
document.querySelectorAll("nav button").forEach(b => b.onclick = () => {
  document.querySelectorAll("nav button,section").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); document.getElementById(b.dataset.t).classList.add("on"); window.scrollTo(0, 0); refresh(); });
const coder = document.getElementById("coder"); coder.value = st.coder || ""; coder.oninput = () => { st.coder = coder.value.trim(); save(); };
document.getElementById("basicsBox").innerHTML = D.basics.map(b => `<h3>${esc(b[0])}</h3><p>${esc(b[1])}</p>`).join("");
document.getElementById("readBox").innerHTML = D.read.map(r => `<li>${esc(r)}</li>`).join("");
document.getElementById("sumT").innerHTML += D.axes.map(a => `<tr><td>${a.q}</td><td>${esc(a.plain)}</td><td>${a.opts.join(" / ")}</td></tr>`).join("");
function axisDetail(a) {
  return `<p>${esc(a.plain)}</p><p class="hint"><b>초록에서 찾을 단어:</b> ${esc(a.look)}</p>
  <h3>판정 순서</h3><ol>${a.steps.map(x => `<li>${esc(x)}</li>`).join("")}</ol>
  <h3>값의 뜻</h3><table>${a.guide.map(g => `<tr><td style="width:60px"><b>${g[0]}</b></td><td>${esc(g[1])}</td></tr>`).join("")}</table>
  <h3>예시</h3>${a.ex.map(e => `<div class="ex"><div><span class="tag">${e[0]}</span><span class="src">${esc(e[1])}</span></div><div class="quote">"${esc(e[2])}"</div><div>→ ${esc(e[3])}</div></div>`).join("")}
  <h3>자주 하는 실수</h3><ul>${a.mistakes.map(m => `<li>${esc(m)}</li>`).join("")}</ul>`;
}
document.getElementById("axesBox").innerHTML = `<div class="card"><h2>6개 질문의 기준과 예시</h2><p>예시는 이번 본 코딩 9편과 겹치지 않는 다른 문헌에서 가져왔습니다. 예시 문장은 초록의 일부입니다.</p></div>` +
  D.axes.map(a => `<div class="card"><h2>${a.q}</h2>${axisDetail(a)}</div>`).join("");
document.getElementById("glossT").innerHTML += D.gloss.map(g => `<tr><td>${esc(g[0])}</td><td>${esc(g[1])}</td></tr>`).join("");
const KWRE = new RegExp("(" + D.kw.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "gi");
function axisBlock(prefix, sid, store) {
  return D.axes.map(a => `<div class="ax"><div class="q">${a.q}</div><div class="hint">${esc(a.plain)}</div><div class="opts">${a.opts.map(o =>
    `<label><input type="radio" name="${prefix}_${sid}_${a.k}" value="${o}" ${((store[sid]||{})[a.k]===o)?"checked":""}>${o}</label>`).join("")}</div>
    <details><summary>판정 순서 다시 보기</summary><ol>${a.steps.map(x => `<li>${esc(x)}</li>`).join("")}</ol><table>${a.guide.map(g => `<tr><td style="width:60px"><b>${g[0]}</b></td><td>${esc(g[1])}</td></tr>`).join("")}</table></details></div>`).join("");
}
function itemCard(it, prefix, store, extra) {
  const ab = esc(it.abstract || "(초록 없음: 서지만으로 판단)");
  return `<div class="card" id="${prefix}_${it.sid}"><h2>${it.sid}</h2><p>${esc(it.citation)}</p>
  <p class="muted"><a href="${it.url}" target="_blank" rel="noopener">${esc(it.url)}</a> (서지 확인용. 원문은 읽지 않습니다)</p>
  <button class="btn ghost" onclick="toggleKw('${prefix}_${it.sid}')">키워드 표시 켜기/끄기</button>
  <h3>초록</h3><div class="abs" data-raw="${ab.replace(/"/g, "&quot;")}">${ab}</div>${axisBlock(prefix, it.sid, store)}
  <h3>메모(근거 문장이나 애매했던 이유)</h3><textarea rows="2" data-memo="${prefix}_${it.sid}">${esc((store[it.sid]||{}).memo||"")}</textarea>${extra||""}</div>`;
}
window.toggleKw = id => { const box = document.querySelector("#" + id + " .abs"); const raw = box.dataset.raw;
  box.innerHTML = box.innerHTML === raw ? raw.replace(KWRE, "<mark>$1</mark>") : raw; };
document.getElementById("pracBox").innerHTML = `<div class="card"><h2>연습 2편</h2><ol><li>초록을 읽고 6개 질문에 직접 표시합니다.</li><li>'해설 보기'를 눌러 기준 답과 이유를 확인합니다.</li><li>다르게 고른 질문은 '4. 6개 질문 기준과 예시'의 판정 순서를 다시 읽어 봅니다.</li></ol><p class="muted">연습 결과는 일치도 계산에 쓰지 않습니다. 연습에서 틀려도 괜찮습니다.</p></div>` +
  D.practice.map(p => itemCard(p, "P", st.prac, `<button class="btn" onclick="showAns('${p.sid}')">해설 보기</button><div class="ans" id="ans_${p.sid}">${
    D.axes.map(a => { const mine = (st.prac[p.sid]||{})[a.k]; return `<div style="margin:6px 0"><b>${a.q}</b><br>기준 답: <b>${p.primary[a.k]}</b> <span id="cmp_${p.sid}_${a.k}"></span><br>${esc(p.explain[a.k])}</div>`; }).join("")}</div>`)).join("");
window.showAns = sid => { document.getElementById("ans_" + sid).style.display = "block";
  const p = D.practice.find(x => x.sid === sid);
  D.axes.forEach(a => { const mine = (st.prac[sid]||{})[a.k]; const el = document.getElementById(`cmp_${sid}_${a.k}`);
    el.innerHTML = !mine ? '<span class="warn">(표시 안 함)</span>' : mine === p.primary[a.k] ? `<span class="ok">(내 답 ${mine}: 같음)</span>` : `<span class="warn">(내 답 ${mine}: 다름)</span>`; }); };
document.getElementById("mainBox").innerHTML = D.items.map(it => itemCard(it, "M", st.answers)).join("");
document.addEventListener("change", e => {
  const t = e.target; if (t.type !== "radio") return;
  const [pre, sid, k] = t.name.split("_"); const store = pre === "P" ? st.prac : st.answers;
  store[sid] = store[sid] || {}; store[sid][k] = t.value;
  if (pre === "M") { st.times[sid] = st.times[sid] || {}; st.times[sid].first = st.times[sid].first || new Date().toISOString(); st.times[sid].last = new Date().toISOString(); }
  save(); refresh();
});
document.addEventListener("input", e => {
  const m = e.target.dataset && e.target.dataset.memo; if (!m) return;
  const [pre, sid] = m.split("_"); const store = pre === "P" ? st.prac : st.answers;
  store[sid] = store[sid] || {}; store[sid].memo = e.target.value; save();
});
["mt", "indep"].forEach(id => { const el = document.getElementById(id); el.checked = !!st[id]; el.onchange = () => { st[id] = el.checked; save(); refresh(); }; });
const ov = document.getElementById("overall"); ov.value = st.overall || ""; ov.oninput = () => { st.overall = ov.value; save(); };
function missing() { const out = []; D.items.forEach(it => D.axes.forEach(a => { if (!((st.answers[it.sid]||{})[a.k])) out.push(it.sid + " " + a.q.slice(0, 1)); })); return out; }
function refresh() {
  const m = missing(), done = D.items.length * D.axes.length - m.length;
  document.getElementById("prog").textContent = `진행: ${done} / ${D.items.length * D.axes.length}칸`;
  document.getElementById("chk").innerHTML = (!st.coder ? '<span class="warn">처음 읽기 탭에 이름을 입력하세요.</span> ' : "") + (m.length ? `<span class="warn">빈 칸 ${m.length}개: ${m.slice(0, 10).join(", ")}${m.length > 10 ? " …" : ""}</span>` : '<span class="ok">모든 칸을 채웠습니다.</span>') + (st.indep ? "" : ' <span class="warn">독립 판정 확인란에 표시하세요.</span>');
}
refresh();
document.getElementById("dl").onclick = () => {
  const out = { kind: "s2_second_coding", dataset_id: D.dataset_id, coder: st.coder || "", exported: new Date().toISOString(),
    machine_translation: !!st.mt, independent: !!st.indep, overall: st.overall || "", answers: st.answers, times: st.times, practice: st.prac };
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 1)], { type: "application/json" }));
  a.download = "second_coding_" + (st.coder || "coder") + ".json"; a.click();
};
document.getElementById("reset").onclick = () => { if (prompt("모든 입력을 지우려면 '삭제'를 입력하세요") === "삭제") { st = { answers: {}, prac: {}, times: {} }; save(); location.reload(); } };
document.getElementById("load").onchange = e => { const f = e.target.files[0]; if (!f) return; f.text().then(t => {
  const j = JSON.parse(t); if (j.dataset_id !== D.dataset_id) { alert("다른 시트의 파일입니다."); return; }
  st = { coder: j.coder, answers: j.answers || {}, prac: j.practice || {}, times: j.times || {}, mt: j.machine_translation, indep: j.independent, overall: j.overall }; save(); location.reload(); }); };
</script></body></html>"""
html = html.replace("__DATA__", json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/"))
(HERE / "coding_s2/second_coding_sheet.html").write_text(html, encoding="utf-8")
print("ok", dataset_id, len(html))
