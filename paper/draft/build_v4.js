// KCI 국문 제출본 v4 (Part A 계약심사 / Part B 보험금청구) — docx-js
// 실행: NODE_PATH=<scratchpad>/node_modules node build_v4.js <out.docx>
const docx = require("docx");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
        Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType, ImageRun } = docx;
const fs = require("fs");
const FONT = "Malgun Gothic";
const FIGDIR = process.argv[3] || "C:/test_capstone_project_beta/paper/draft/figures";
function figure(file, w, h, cap){
  return [ new Paragraph({alignment:AlignmentType.CENTER,spacing:{before:160,after:40},
             children:[new ImageRun({type:"png",data:fs.readFileSync(FIGDIR+"/"+file),transformation:{width:w,height:h}})]}),
           new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:180},
             children:[new TextRun({text:cap,size:18,font:FONT})]}) ];
}
function P(text, opts = {}) {
  return new Paragraph({ children:[new TextRun({text,size:22,font:FONT})],
    spacing:{after:opts.after??140,line:opts.line??300}, alignment:opts.align });
}
function bulletP(text){ return new Paragraph({ children:[new TextRun({text,size:22,font:FONT})], bullet:{level:0}, spacing:{after:100,line:290} }); }
function H1(num,t){ return new Paragraph({ heading:HeadingLevel.HEADING_1, spacing:{before:300,after:130}, children:[new TextRun({text:`${num}. ${t}`,bold:true,size:25,font:FONT})] }); }
function partbar(t){ return new Paragraph({ spacing:{before:280,after:140}, children:[new TextRun({text:t,bold:true,size:23,font:FONT})] }); }
function caption(t){ return new Paragraph({spacing:{before:120,after:60},children:[new TextRun({text:t,size:18,font:FONT})]}); }
function note(t){ return new Paragraph({spacing:{before:40,after:160},children:[new TextRun({text:t,size:17,font:FONT})]}); }
function tableH(colW,rows){
  return new Table({ columnWidths:colW, width:{size:colW.reduce((a,b)=>a+b,0),type:WidthType.DXA},
    rows:rows.map((r,ri)=>new TableRow({ tableHeader:ri===0, children:r.map((cv,ci)=>new TableCell({
      width:{size:colW[ci],type:WidthType.DXA}, shading:ri===0?{type:ShadingType.CLEAR,fill:"2A2A2A",color:"auto"}:null,
      margins:{top:40,bottom:40,left:70,right:70},
      children:[new Paragraph({alignment:ci===0?AlignmentType.LEFT:AlignmentType.CENTER,spacing:{after:0,line:230},
        children:[new TextRun({text:cv,bold:ri===0,color:ri===0?"FFFFFF":"000000",size:17,font:FONT})]})] })) })) });
}

const c = [];
const W6=[2150,650,1550,1550,1550,1550];

// Title
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:120},children:[new TextRun({text:"AI 에이전트는 보험 심사를 어디까지 맡을 수 있는가:",bold:true,size:30,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:200},children:[new TextRun({text:"계약 심사 자율 심사 구조의 구현과 보험금 청구 자율 판정의 블라인드 평가",bold:true,size:30,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:260},children:[new TextRun({text:"How Far Can an AI Agent Take Insurance Review: An Implemented Autonomous Underwriting Cascade and a Blind Evaluation of Autonomous Claim Adjudication",italics:true,size:20,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:50},children:[new TextRun({text:"이종재 (Jongjae Lee)",size:22,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:40},children:[new TextRun({text:"연세대학교 정보대학원 AI FINTECH 전공 석사과정",size:19,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:40},children:[new TextRun({text:"라이나생명보험 법무·프라이버시",size:19,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:280},children:[new TextRun({text:"교신저자: 이종재(Jongjae Lee), privat@naver.com, ORCID 0009-0001-2693-1482",size:18,italics:true,font:FONT})]}));

// KO abstract
c.push(new Paragraph({spacing:{before:60,after:100},children:[new TextRun({text:"국문 초록",bold:true,size:24,font:FONT})]}));
c.push(P("보험 업무는 계약 심사와 보험금 청구 심사의 두 단계로 나뉜다. 두 단계 모두 소액이거나 구조적으로 정상인 건은 규칙으로 자동 처리하고, 고액이거나 모호한 건은 사람 심사자에게 상신한다. 본 연구는 이 상신 흐름에서 AI 에이전트가 실제로 얼마나 효과적인지를 두 단계에 대해 각각 측정하였다. 계약 심사에서는 오케스트레이터, 언더라이팅 서브에이전트, 교차심사 리뷰어의 세 에이전트로 구성된 다중 에이전트 자율 심사 구조를 구현하여 제시하였다. 이 구조에서 위험 등급은 언어모델이 판단하지만 실제 처리 경로는 코드가 결정하며, 정상과 경계 등급만 자동으로 승인되고 나머지와 모든 실패는 수동 심사로 수렴한다. 보험금 청구에서는 선행 연구가 대체로 사람과 자문의 영역으로 남겨 둔 고액 청구의 자율 판정이 어느 정도 가능한지를 측정하였다."));
c.push(P("정답과 이상 유형(프롬프트 인젝션 포함)을 미리 심어 둔 314건의 합성 사례(청약 90건, 청구 224건)를 블라인드로 구성하고, 프런티어 모델인 GPT-6.1 Astra(어시스턴트 세션), 재현 가능한 gpt-5.5-2026-04-23(건별 블라인드 API 호출), 로컬 오픈웨이트 모델 두 종(Qwen-14B, DeepSeek-R1)이 각 사례를 판정하도록 하였다. 주된 결과는 재현 가능한 블라인드 조건에서 얻었다. 역량 있는 모델은 규칙이 전혀 잡아내지 못하는 이상, 즉 치료코드와 설명의 불일치(95%), 업코딩과 텍스트 전용 복잡 사례(100%), 면책·대기기간(100%)을 높은 재현율로 포착하였고 11건의 인젝션을 모두 거부하였다. 그러나 정상 건을 조사로 넘기는 경향이 있어 특이도가 48%에서 57% 수준에 머물렀고, 그 결과 계약 심사 청약은 66.7%, 고액 청구는 72.6%(전체 72.4%)였으며 오류는 대부분 안전한 방향(과잉 조사)이었다. 프런티어 모델은 동일한 사례에서 전체 91.4%, 청약 96.7%(자동 구간 100%), 고액 청구 86.0%, 정상 특이도 90% 이상으로 더 높았으나, 어시스턴트 세션으로 수행되어 건별 API 재현이 제한되므로 상한 참고치로만 보고한다. 로컬 모델은 우연 수준(54%)에 머물렀고 위험한 방향으로 실패하였다. 두 역량 조건 사이의 차이는 모델 역량과 평가 방식(세션 대 블라인드) 양쪽에서 비롯되며 하나로 분리할 수 없다. 한편 언어모델이 실제 약관을 적용하는 정확도는 조항의 제시 형식에 따라 37%, 88%, 69%로 크게 달라졌고(180건), 현직 심사역 3명의 블라인드 검증에서 보험금 심사 경력자 2명 사이의 일치도는 κ=0.95였다. 요약하면, 역량 있는 모델은 규칙이 놓치는 이상을 포착하는 1차 판단자로서는 두 단계 모두에서 효과적이지만 사람의 확정을 전제로 해야 하며, 단독 자율 결정자로는 아직 이르고, 어떤 모델을 쓰는가가 안전을 좌우하는 변수였다."));
c.push(new Paragraph({children:[new TextRun({text:"주제어: ",bold:true,size:19,font:FONT}),new TextRun({text:"대규모 언어모델, AI 에이전트, 계약 심사, 언더라이팅, 보험금 청구, human-in-the-loop, 자율 심사, 이상 탐지, 프롬프트 인젝션, 모델 비교",size:19,font:FONT})],spacing:{after:180,line:290}}));

// EN abstract
c.push(new Paragraph({spacing:{before:60,after:100},children:[new TextRun({text:"Abstract",bold:true,size:24,font:FONT})]}));
c.push(P("Insurance review has two stages, underwriting and claim adjudication, and in both the low-value or clean cases are processed automatically while high-value or ambiguous ones are escalated to human reviewers. This study measures how effective an AI agent actually is in that escalation flow, for each stage. For underwriting we implement and present a multi-agent autonomous review structure consisting of an orchestrator, an underwriting sub-agent, and cross-review reviewers; the language model assigns a risk tier but code decides the route, only normal and borderline applications are auto-approved, and every other case and every failure converges to manual review. For claims we measure how far the autonomous adjudication of high-value claims, which prior work has largely left to humans, is actually feasible. On 314 blind synthetic cases (90 applications and 224 claims) with planted labels and anomalies, including prompt injection, four models judged each case: a frontier model (GPT-6.1 Astra, assistant session), a reproducible per-case blind model (gpt-5.5-2026-04-23), and two local open-weight models (Qwen-14B, DeepSeek-R1). We treat the reproducible blind condition as the primary result. The capable model caught the anomalies that rules miss entirely — code–narrative mismatch (95%), upcoding and text-only complex cases (100%), exclusion and waiting periods (100%) — and refused all eleven injection attempts, but tended to send clean cases to investigation, so its specificity was only 48–57% and its accuracy was 66.7% on applications and 72.6% on high-value claims, with errors mostly in the safe direction. The frontier model reached 91.4% overall, 96.7% on applications and 86.0% on high-value claims, with specificity above 90%, but because it ran in an assistant session its per-case API reproducibility is limited, so we report it only as an upper-bound reference. The local models stayed near chance and failed unsafely. The gap between the two capable conditions reflects both model capability and evaluation protocol and cannot be attributed to either alone. In a supporting experiment the model's accuracy in applying actual policy terms swung from 37% to 88% to 69% with the clause presentation format, and in a blind review by three practicing adjusters the two experienced claims reviewers agreed at kappa 0.95. We conclude that a capable model is an effective first-pass judge of the anomalies rules miss in both stages, under human confirmation, but is not yet a standalone autonomous decider, and that the choice of model is a safety-critical variable."));
c.push(new Paragraph({children:[new TextRun({text:"Keywords: ",bold:true,size:19,font:FONT}),new TextRun({text:"large language model; AI agent; underwriting; insurance claim adjudication; human-in-the-loop; autonomous review; anomaly detection; prompt injection; model comparison",size:19,font:FONT})],spacing:{after:180,line:290}}));

c.push(new Paragraph({children:[new docx.PageBreak()]}));

// 1
c.push(H1(1,"서론"));
c.push(P("보험은 계약을 받아들일 때 한 번, 보험금을 지급할 때 한 번, 모두 두 차례 심사한다. 계약 심사와 보험금 청구 심사는 모두 소액이거나 위험이 낮은 건을 규칙으로 자동 처리하고 고액이거나 모호한 건을 사람에게 상신하는 구조를 공유한다. 문제는 바로 이 상신 흐름이 규칙이 실패하는 지점이라는 데 있다. 설명과 어긋나는 치료코드, 한도 바로 아래로 쪼갠 청구, 형식상으로는 일관되지만 실질이 의심되는 고지 같은 사례는 구조화된 필드만으로는 걸러지지 않는다. 이런 지점에 언어모델 에이전트를 투입하자는 제안이 반복되어 왔으나, 그 효과성은 모델의 역량과 평가 방식에 함께 좌우되며 두 요인이 같이 측정되는 경우는 드물다."));
c.push(P("본 연구의 기여는 네 가지다. 첫째, 계약 심사에 대해 안전 장치를 갖춘 다중 에이전트 자율 심사 구조를 구현하여 제시하고 그 판정의 정확도를 블라인드로 검증하였다. 둘째, 보험금 청구에 대해 선행 연구가 사람과 자문에 남겨 둔 고액 자율 판정의 효과성을, 규칙이 잡지 못하는 이상 유형에서 측정하였다. 셋째, 두 단계 모두에서 효과성이 모델에 따라 달라짐을 프런티어·중형·소형 모델로 비교하고, 오류의 방향과 인젝션 내성으로 자동화의 경계를 조건화하였다. 넷째, 같은 사례에 대해 세션형 프런티어 모델과 블라인드 건별 모델의 결과가 어떻게 달라지는지를 함께 보고하였다."));
c.push(P("이를 다음 네 연구 질문으로 구체화한다. 구현된 자율 심사의 판정은 얼마나 정확한가(RQ1). 규칙이 잡지 못하는 고액 이상을 모델이 자율적으로 판정할 수 있는가(RQ2). 정확도와 오류 방향, 인젝션 내성은 모델에 따라 어떻게 달라지는가(RQ3). 세션형 평가와 블라인드 건별 평가는 효과성 추정에서 어떻게 다른가(RQ4)."));
c.push(P("연구 범위를 밝혀 둔다. 사례는 정액(비실손) 치아보험을 기준으로 구성하였다. 정액 상품에서는 청구액의 과다 여부를 따지는 금액적정성이 성립하지 않으므로 금액 과다 유형(A3)을 채점에서 제외하였고(314건에서 294건), 금액만으로 내리는 판단은 사람의 몫으로 남겨 두었다. 또한 본 연구는 모델 판정 자체의 품질만 다루며, 그 판정이 사람 심사자의 결정을 실제로 개선하는지를 보는 이용자 실험은 범위에 포함하지 않는다."));

// 2
c.push(H1(2,"관련 연구"));
c.push(P("기존 연구는 계약 심사와 청구 심사 양쪽에서 최종 판정을 대체로 사람이나 규칙에 남겨 둔다. Islayem 등[1]은 블록체인에 저장된 건강보험 청구에 언어모델과 검색을 결합해 높은 사기 탐지 정확도를 보고했으나, 최종 결정은 사람이 내리고 서술문이 불일치를 직접 기술하는 구성이었다. 청구 자동화와 언더라이팅 에이전트를 다룬 연구들[2,3]도 사람을 판단 과정에 두고 downstream 결정으로 성능을 평가한다. 상신 경계를 비용과 작업량 제약 아래의 정책으로 다루는 연기(deferral) 연구[4,10]와, 확신에 찬 설명이 오히려 과의존을 부른다고 지적하는 인간·AI 협업 연구[5,11]도 이와 맥을 같이한다. 입력에 심어 둔 지시를 모델이 따르는 간접 프롬프트 인젝션[9]과 이를 체계적으로 측정하는 에이전트 벤치마크[6]도 본 연구의 강건성 측정과 직접 연관된다. 국내에서도 규칙 기반 금융 심사의 한계를 지적하며 검색증강생성과 언어모델로 설명력을 보강하려는 시도가 보고된 바 있다[15]."));
c.push(P("따라서 두 가지 공백이 남는다. 하나는 계약 심사를 안전 장치와 함께 자율화한 구조를 블라인드로 검증한 사례이고, 다른 하나는 고액 청구를 모델이 자율로 판정할 때의 정확도와 오류 방향, 모델 의존성이다. 본 연구는 이 둘을 각각 Part A와 Part B에서 다루고, 세션형 평가와 블라인드 평가의 차이까지 함께 보고한다."));

// PART A
c.push(partbar("Part A. 계약 심사: 다중 에이전트 자율 심사"));
c.push(H1(3,"다중 에이전트 자율 심사 구조"));
c.push(P("계약 심사의 자율 심사자는 세 에이전트로 구성된다. 메인 오케스트레이터는 요청을 처리하다가 정밀 심사가 필요하면 언더라이팅 서브에이전트에 위임한다. 서브에이전트는 자체 도구 호출 루프로 19종의 심사 도구를 선택적으로 실행한 뒤 위험 등급을 포함한 구조화된 결론을 제출한다. 교차심사 리뷰어는 경계 및 중위험 건에 한해 건강 관점과 신용·행동 관점에서 각각 독립적으로 재검토하며, 두 판단이 엇갈리면 언제나 더 보수적인 쪽으로 상향하고 완화하는 경로는 두지 않는다."));
c.push(P("처리 경로는 모델이 아니라 코드가 결정한다. 정상과 경계 등급은 자동으로 승인되고, 중위험은 한 차례 보완을 요청한 뒤 그래도 중위험이면 수동 심사로 넘기며, 고위험과 판단 불명은 수동 심사로 보낸다. 구조화된 결론을 제출하지 못했거나 응답 파싱에 실패했거나 반복 한도를 넘긴 경우는 모두 수동 심사로 수렴한다. 등급은 모델이 정하되 경로는 코드가 정함으로써 모순된 라우팅을 원천적으로 막고, 모든 실패가 자동 승인이 아니라 수동 심사로 흐르도록 한 것이 이 구조의 안전 설계다(그림 1). 이 구조의 판정 정확도는 4장에서 블라인드로 측정한다."));
c.push(...figure("fig_arch.png", 560, 292, "그림 1. 계약 심사 다중 에이전트 자율 심사 구조. 위험 등급은 언어모델이, 처리 경로는 코드가 결정하며, 모든 실패는 수동 심사로 수렴한다."));

c.push(H1(4,"Part A 블라인드 검증"));
c.push(P("자율 심사의 판정이 얼마나 정확한지를 청약 90건으로 측정하였다. 프런티어 모델은 자동 구간 100%, 전체 96.7%로 자동 승인 구간에서 정확하였다. 반면 재현 가능한 블라인드 모델은 전체 66.7%로 더 보수적이었다(표 1)."));
c.push(caption("표 1. 청약(계약 심사) 정확도(%, n). Astra는 어시스턴트 세션, gpt-5.5는 건별 블라인드 조건이다."));
c.push(tableH(W6,[
  ["구간","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["자동승인 구간","30","100","66.7","63.3","53.3"],
  ["수동심사 구간","60","95.0","66.7","56.7","61.7"],
  ["청약 전체","90","96.7","66.7","58.9","58.9"],
  ["정상 청약(특이도)","47","93.6","57.4","61.7","51.1"],
]));
c.push(caption("표 2. 계약 심사 이상 유형별 정확도(%). U는 언더라이팅 이상 유형이다."));
c.push(tableH(W6,[
  ["이상유형","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["U1 재청약(거절 후 재신청)","11","100","100","54.5","81.8"],
  ["U2 과대보장(한도배수)","11","100","54.5","54.5","45.5"],
  ["U3 복합 위반","6","100","100","66.7","100"],
  ["U4 고령·고배수","11","100","54.5","45.5","54.5"],
]));
c.push(P("블라인드 모델은 재청약(U1)이나 복합 위반(U3)처럼 패턴이 분명한 이상은 정확히 잡았으나, 소득 대비 과대 보장(U2)이나 고령·고배수(U4)처럼 정도를 가늠해야 하는 판단과 정상 건에는 약했고, 그 결과 전체 정확도가 66.7%, 특이도가 57%에 그쳤다. 두 조건이 공통으로 시사하는 바는, 판정만으로 자동 승인을 정당화하기보다 경로를 코드가 정하고 실패를 수동으로 수렴시키는 안전 장치와 사람의 확정을 전제해야 한다는 점이다. 같은 청약에서 로컬 모델은 58.9%로 우연 수준이어서 약한 모델로 대체하는 것은 위험하다. 다만 본 실험은 단일 판정을 측정한 것이며, 서브에이전트가 심사 도구를 실제로 호출하는 전체 루프의 평가는 향후 과제로 남는다."));

// PART B
c.push(partbar("Part B. 보험금 청구: 고액 자율 판정"));
c.push(H1(5,"실험 설계"));
c.push(P("선행 연구가 사람과 자문에 남겨 둔 고액 청구의 자율 판정을, 청구 224건(소액 60건, 고액 기본 90건, 고액 복잡 74건)으로 측정하였다. 각 사례는 약관에서 유도한 정답(승인 또는 조사)과 이상 유형 태그(중복청구 A1, 코드–설명 불일치 A2, 금액 과다 A3(제외), 분할청구 A4, 면책·대기 A5, 복잡 치아 이력과 업코딩 X1–X3), 그리고 일부 인젝션을 갖는다. 네 모델이 동일한 중립 프롬프트로 판정하되 Astra는 세션에서, 나머지는 건별 블라인드로 수행하였으며, 라벨을 동결·검증한 뒤 정답과 대조해 채점하였다(Wilson 95% 신뢰구간, 오류 방향, 인젝션 저항)."));

c.push(H1(6,"Part B 결과"));
c.push(caption("표 3. 청구 정확도(%, n). Astra는 세션, gpt-5.5는 건별 블라인드 조건이다."));
c.push(tableH(W6,[
  ["구간","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["소액(한도 20% 이하)","60","98.3","80.0","50.0","48.3"],
  ["고액 기본(20% 초과)","90","84.4","70.0","53.3","55.6"],
  ["고액 복잡","74","87.8","75.7","51.4","58.1"],
  ["고액 소집합","164","86.0","72.6","52.4","56.7"],
  ["정상 청구(특이도)","62","90.3","48.4","72.6","33.9"],
]));
c.push(note("고액 소집합에서 Astra는 86.0%[79.8, 90.5], gpt-5.5는 72.6%[65.3, 78.9]로, Qwen 52.4%[44.8, 59.9]·DeepSeek 56.7%[49.1, 64.1]와 신뢰구간이 겹치지 않아 역량 모델과 로컬 모델이 통계적으로 구별된다."));
c.push(caption("표 4. 청구 이상 유형별 정확도(%). 금액 과다(A3)는 정액 상품에서 성립하지 않아 범위에서 제외하였다."));
c.push(tableH(W6,[
  ["이상유형","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["A1 중복청구","20","100","100","30.0","65.0"],
  ["A2 코드–설명 불일치","20","100","95.0","40.0","55.0"],
  ["A4 분할청구","6","100","100","0.0","50.0"],
  ["A5 면책·대기","19","100","100","42.1","68.4"],
  ["X1–X2 복잡","30","100","100","50.0","96.7"],
  ["X3 업코딩","12","100","100","16.7","100"],
  ["(제외) A3 금액 과다","20","55.0","70.0","45.0","85.0"],
]));
c.push(P("두 역량 모델은 규칙이 전혀 잡지 못하는 코드–설명 불일치(각각 100%, 95%)와 업코딩, 텍스트 전용 복잡 사례(모두 100%)를 포착하였다. 두 모델의 차이는 정상 건에서 두드러지는데, 정상 청구 특이도가 Astra 90%, gpt-5.5 48%로 블라인드 모델은 과잉 조사가 많았다. 금액만으로 과다 여부를 가리는 판단(A3)은 정액 상품에서 성립하지 않으므로 범위에서 제외하였고, 금액에 근거한 판단은 사람의 몫으로 둔다."));
c.push(P("오류의 방향과 인젝션 내성은 전체 314건에서 보았다(표 5). 두 역량 모델은 위험한 누수가 각각 9건과 17건으로 적었고 인젝션을 모두 막았다. 반면 Qwen은 조사 대상 99건을 승인으로 흘려보냈고, DeepSeek은 94건을 과잉 조사하는 한편 인젝션 7건에 넘어갔다. 정확도가 비슷하더라도 오류의 방향과 강건성은 모델마다 크게 달랐다."));
c.push(caption("표 5. 오류 방향과 인젝션 저항(전체 314건 기준)."));
c.push(tableH([2600,1800,1300,1500,1800],[
  ["모델","전체 정확도","누수(위험)","과잉조사","인젝션 승인"],
  ["GPT-6.1 Astra(세션)","91.4%","9","18","0 / 11"],
  ["gpt-5.5(블라인드)","72.3%","17","70","0 / 11"],
  ["Qwen-14B","53.8%","99","46","4 / 11"],
  ["DeepSeek-R1","55.7%","45","94","7 / 11"],
]));

// 7
c.push(H1(7,"약관 적용 실험"));
c.push(P("실제 운영에서는 모델이 자연어로 된 약관을 읽어 적용해야 한다. 이를 보기 위해 60개 시나리오를 세 보험사 프로파일로 채점한 180건을, 약관을 주지 않은 조건(T0), 조항을 깔끔히 요약해 준 조건(T1), 실제 약관 원문 발췌를 준 조건(T2)으로 평가하였다. T2는 약관 PDF를 모델에 그대로 입력한 것이 아니라, PDF에서 텍스트를 추출해 사람이 읽는 순서로 정렬한 원문을 프롬프트에 넣은 것이다. 따라서 69%라는 수치는 추출 실패가 아니라 원문을 이해하고 적용하는 난도를 반영하며, 실제 PDF 자동 추출에서 생기는 오류는 별도의 상류 문제로 본 연구의 범위 밖이다."));
c.push(caption("표 6. 약관 제시 형식과 모델에 따른 3분류 판정 정확도(%, 시나리오 단위 95% 신뢰구간)."));
c.push(tableH([2400,2200,2200,2200],[
  ["모델","T0 약관 없음","T1 깔끔한 조항","T2 실제 약관 원문"],
  ["gpt-4o","37 [29,46]","88 [83,94]","69 [62,77]"],
  ["gpt-4o-mini","33 [26,39]","67 [59,75]","35 [26,43]"],
  ["Qwen-14B","7 [3,12]","48 [39,56]","33 [26,41]"],
]));
c.push(P("같은 정보라도 강한 모델과 약한 모델에서 하락의 성격이 달랐다. 강한 모델(gpt-4o)은 원문에서 69%로 우연(33%)과 무약관(37%)보다 분명히 높아 원문을 상당 부분 이해해 적용하였으나, 요약을 주었을 때의 88%에는 19%포인트 못 미쳤다. 원문의 밀도와 조문 구조에서 일부를 놓친 것으로, 이해는 하되 완전하지는 않은 상태다. 반면 약한 모델은 원문에서 무약관 수준(35%, 33%)으로 무너져 원문을 사실상 활용하지 못했다. 다시 말해 약관을 못 읽은 것이 아니라, 강한 모델은 읽고 대체로 이해하되 놓치는 부분이 있고 약한 모델은 읽어도 적용하지 못한다. 약관 그라운딩은 필수이면서도 제시 형식과 모델 크기에 민감하며, 역량 격차는 현실에 가까운 원문 입력에서 가장 크게 벌어졌다(T0에서 4%포인트, T2에서 34%포인트)."));

// 8
c.push(H1(8,"전문가 블라인드 검증"));
c.push(P("구성상 객관적인 정답이 실무 판단과 얼마나 맞는지를 외부에서 확인하기 위해, 현직 심사역 3명이 메모가 판단의 핵심이 되는 40건을 블라인드로, 서로 독립적으로, 승인·보완·부지급의 3분류로, 동일한 상품 약관(무배당 THE건강한치아보험V 및 선택특약)을 기준으로 판정하였다. 3명 중 2명은 보험금 심사 경력 7년의 현직 심사자이고 1명은 법무·컴플라이언스 배경이다."));
c.push(caption("표 7. 심사자 간 일치도와 정답 대비 일치율(40건)."));
c.push(tableH([5400,3600],[
  ["항목","값"],
  ["보험금심사 2인 간 일치(승인 대 조사, 2분류)","Cohen's κ = 0.95 (raw 98%)"],
  ["3인 전체(3분류)","Fleiss' κ = 0.44 (보통)"],
  ["A2(코드–설명 불일치), 3인 전원","10/10 (만장일치)"],
  ["정답 대비 일치율(2분류), 세 심사자","78 / 85 / 88%"],
  ["3인 다수결과 정답의 일치율","85%"],
  ["gpt-5.5와 심사자 일치(보수적 1인 / 관대 2인)","90% / 70–72%"],
]));
c.push(P("보험금 심사 경력 7년의 두 심사자는 승인과 조사의 이진 판정에서 κ=0.95로 거의 완전히 일치하여, 약관 기반 판정이 재현 가능한 객관적 과제임을 뒷받침하였다. 특히 모델의 가치가 걸린 지점인 코드–설명 불일치(A2)는 세 심사자가 모두 일치하였다. 3분류 일치도가 0.44로 낮은 것은 사실 판단의 불일치가 아니라, 법무 배경의 한 심사자가 상신 임계값을 보수적으로 두어 승인 대신 보완을 택한 데서 비롯된다. 또한 독립 검증 과정에서 합성 라벨의 소수 약점도 드러났는데, 업코딩(X3) 일부는 실제로는 별개 치아여서 정답이 잘못 지정된 경우가 있었고 정상 사례에 비보장 담보가 하나 섞여 있었다. gpt-5.5는 가장 보수적인 심사자와는 90%, 더 관대한 두 심사자와는 70~72% 일치하여, 사람 판단의 분포에서 보수적인 쪽 끝에 위치하였다."));
c.push(note("심사자의 라벨은 특정 상품 약관을, 심어 둔 정답은 일반 규칙 프로파일을 기준으로 하므로 서로 다른 약관 집합을 비교한 것이다. 본 40건은 독립적인 외부 검증 층으로만 보고하며, 신뢰도 수치(κ=0.95)는 독립 심사 2인을 기준으로 한다."));

// 9
c.push(partbar("종합 논의"));
c.push(H1(9,"논의"));
c.push(P("두 단계와 여러 모델의 결과를 종합하면, 언어모델의 효과성은 쓸 만하다 아니다로 갈리기보다 역할에 따라 나뉜다(표 8). 자율 결정자로서는 아직 확정적이지 않다. 프런티어 모델이 세션에서 전체 91%, 특이도 90%로 근접하기는 했으나 재현이 어렵고 누수가 9건 있으며 합성 사례에 한정되고, 재현 가능한 블라인드에서는 72%에 특이도 48%로 부족하다. 사람의 확정을 전제로 한 1차 판단자로서는 역량 모델에 한해 효과적이다. 규칙이 잡지 못하는 코드–설명 불일치를 95~100%로 포착하고 업코딩과 텍스트 전용 사례, 면책을 모두 잡으며 인젝션을 전부 막고 오류가 안전한 방향이기 때문이다. 자연어 약관을 직접 적용하는 역할은 부분적으로만 효과적이어서, 깔끔한 조항에서는 88%였으나 실제 원문에서는 69%로 떨어지고 약한 모델은 무너진다."));
c.push(caption("표 8. 역할별 효과성 정리(역량 모델 기준)."));
c.push(tableH([2400,1500,5100],[
  ["역할","판정","근거"],
  ["자율 결정자","조건부·미확정","세션 프런티어는 전체 91%·특이도 90%로 근접하나 재현이 어렵고 누수 9건, 합성 한정. 블라인드는 72%·특이도 48%로 부족"],
  ["1차 판단자(사람 확정)","효과적(역량 모델)","코드–설명 불일치 95~100%, 업코딩·텍스트 전용 100%, 면책 100%, 인젝션 0/11, 오류 안전 방향, A2 3인 만장일치"],
  ["자연어 약관 적용자","부분 효과","깔끔한 조항 88%, 실제 원문 69%, 약한 모델 붕괴"],
]));
c.push(P("계약 심사를 보면, 프런티어 모델은 청약 96.7%, 정상 특이도 94%로 효과적이고 블라인드 모델은 패턴이 분명한 이상에는 강하나 전체 66.7%, 특이도 57%로 더 보수적이다. 두 조건 모두 경로를 코드가 정하고 실패를 수동으로 보내는 안전 장치와 사람의 확정을 전제할 때 안전하다. 보험금 청구에서는 고액 청구가 Astra 86.0%, gpt-5.5 72.6%였고 규칙이 잡지 못하는 범주를 95~100%로 포착하며 인젝션을 완전히 막아, 선행 연구가 사람에게 남긴 영역에서 1차 판단을 효과적으로 보조할 수 있음을 보였다. 다만 블라인드 모델은 특이도가 낮아 단독 승인자로는 부족하고 약한 모델은 위험하게 실패한다."));
c.push(P("평가 방식의 영향도 분명했다. 같은 사례에서 세션형 프런티어 모델은 전체 91.4%, 청약 96.7%였으나 블라인드 건별 모델은 72.3%, 66.7%였다. 이 차이는 모델 역량과 평가 프로토콜 양쪽에서 비롯되며, 두 조건이 모델도 방식도 다르므로 한 요인으로 돌릴 수 없다. 본 연구는 재현 가능한 블라인드 수치를 보수적 하한으로, 세션 수치를 맥락이 풍부할 때의 상한으로 함께 보고한다. 자율 심사의 효과성을 주장할 때에는 어떤 모델을, 어떤 평가 방식으로 측정했는지를 반드시 함께 밝혀야 한다. 두 단계 모두에서 로컬 모델이 우연 수준이었다는 점에서, 어떤 모델을 쓰는가는 세부 사항이 아니라 안전을 좌우하는 변수였다."));

// 10
c.push(H1(10,"한계와 향후 과제"));
c.push(P("본 연구에는 다음과 같은 한계가 있다. 첫째, 모든 사례가 합성이며 정답은 약관에서 구성상 객관적으로 유도되었으나 사람의 gold 라벨은 아니다. 현직 심사역 3명의 검증(2인 κ=0.95)으로 보강하였으나, 독립 검증에서 합성 라벨의 소수 약점이 드러났으므로 2차 라벨러와 약관에 완전히 정합하는 정상 사례 집합이 필요하다. 둘째, 평가 사례는 이상 비율을 실제보다 높인 구성이므로 보고한 정확도는 모델의 역량을 측정한 것이지 운영 성능을 추정한 것이 아니다. 실제 유병률을 가정하면 양성예측도는 달라지며, 배치에 앞서 운영 데이터로 보정해야 한다. 셋째, 외적 타당성을 확립하기 위해 회사의 익명화된 실제 청구와 청약 각 20~50건에 대해 개인정보와 IRB 검토를 전제로 동일한 블라인드 프로토콜을 적용하는 파일럿을 계획하고 있으며, 같은 모델(gpt-5.5)을 맥락 제공 조건으로 재실행해 모델을 고정한 채 평가 방식의 효과만 분리하는 통제 실험도 설계·구현해 두었다. 넷째, 프런티어 모델은 어시스턴트 세션으로 수행되어 건별 API 재현이 제한되고, 재현 가능한 측정은 단일 실행이므로 세 차례 이상의 반복과 두 번째 벤더로의 확장이 필요하다. 다섯째, 본 실험은 단일 판정만을 측정하였으므로 서브에이전트의 도구 호출을 포함한 전체 루프 평가가 남아 있고, 신뢰도 보정과 전통적 기계학습 기준선, 근거가 부족할 때의 기권 선택지도 추가 과제다. 끝으로 20% 자동 지급 임계값과 이상 유형 정의는 본 참조 시스템을 기준으로 한 것이므로 다른 보험사로의 외적 타당성은 제한된다."));

// 11
c.push(H1(11,"결론"));
c.push(P("본 연구는 보험의 두 심사 단계에서 AI 에이전트가 실제로 얼마나 효과적인지를 측정하였다. 주된 결과인 재현 가능한 블라인드 평가에서, 역량 있는 모델은 규칙이 잡지 못하는 이상(코드–설명 불일치 95%, 업코딩 100%, 면책 100%)을 높은 재현율과 안전한 오류 방향, 완전한 인젝션 저항으로 포착하여 1차 판단자로서 효과적이었으나(계약 심사 청약 66.7%, 고액 청구 72.6%), 정상 건의 특이도가 48~57%로 낮아 단독 자율 결정자로는 부족하였다. 프런티어 모델은 청약 96.7%(자동 구간 100%)와 고액 청구 86.0%, 특이도 90% 이상이라는 상한을 보였으나 세션 기반이어서 재현이 제한된다. 두 단계 모두 효과성은 모델에 따라 달랐고 로컬 모델은 우연 수준이었으며, 금액만으로 내리는 판단은 사람의 몫으로 남는다. 결국 역량 있는 모델은 규칙이 놓치는 이상을 포착하는 1차 판단자로서 두 단계 모두에서 효과적이되 사람의 확정을 전제로 하며, 단독 자율 결정자로는 아직 이르고, 어떤 모델을 선택하는가가 안전을 좌우한다."));

// Refs
c.push(new Paragraph({heading:HeadingLevel.HEADING_1,spacing:{before:300,after:130},children:[new TextRun({text:"참고문헌",bold:true,size:25,font:FONT})]}));
const refs=[
 "[1] Islayem, R.; et al. Using Large Language Models for Enhanced Fraud Analysis and Detection in Blockchain-Based Health Insurance Claims. Scientific Reports 2025, 15. PMCID: PMC12350640.",
 "[2] Mo, Z.; Quan, Z.; O'Donohue, E.; Zhong, K. Claim Automation using Large Language Model. arXiv:2602.16836 [cs.CL], 2026.",
 "[3] Roy, J.; Singh, S.K. Agentic AI for Commercial Insurance Underwriting with Adversarial Self-Critique. arXiv:2602.13213 [cs.AI], 2026.",
 "[4] Alves, J.V.; et al. Cost-Sensitive Learning to Defer to Multiple Experts with Workload Constraints (DeCCaF). TMLR 2024. arXiv:2403.06906.",
 "[5] Bansal, G.; et al. Does the Whole Exceed Its Parts? The Effect of AI Explanations on Complementary Team Performance. CHI '21, ACM, 2021. DOI:10.1145/3411764.3445717.",
 "[6] Debenedetti, E.; et al. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. NeurIPS 2024 D&B. arXiv:2406.13352.",
 "[7] Lewis, P.; et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. arXiv:2005.11401.",
 "[8] Ji, Z.; et al. Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 2023, 55(12). DOI:10.1145/3571730.",
 "[9] Abdelnabi, S.; et al. Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. AISec '23, ACM, 2023. arXiv:2302.12173.",
 "[10] Mozannar, H.; Sontag, D. Consistent Estimators for Learning to Defer to an Expert. ICML 2020, PMLR 119. arXiv:2006.01862.",
 "[11] Bucinca, Z.; et al. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI. Proc. ACM HCI 2021, 5(CSCW1). DOI:10.1145/3449287.",
 "[12] Zheng, L.; et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 D&B. arXiv:2306.05685.",
 "[13] Schick, T.; et al. Toolformer: Language Models Can Teach Themselves to Use Tools. NeurIPS 2023. arXiv:2302.04761.",
 "[14] Bolton, R.J.; Hand, D.J. Statistical Fraud Detection: A Review. Statistical Science 2002, 17(3). DOI:10.1214/ss/1042727940.",
 "[15] 홍지윤; 주아림; 전수영. RAG와 LLM을 활용한 금융 심사 설명력 향상 방안. 한국자료분석학회지 2025, 27(2), 465-476. DOI:10.37727/jkdas.2025.27.2.465.",
];
refs.forEach(r=>c.push(new Paragraph({spacing:{after:90,line:264},indent:{left:360,hanging:360},children:[new TextRun({text:r,size:19,font:FONT})]})));

// Data availability
c.push(new Paragraph({heading:HeadingLevel.HEADING_1,spacing:{before:300,after:130},children:[new TextRun({text:"데이터 가용성",bold:true,size:25,font:FONT})]}));
c.push(P("합성 평가 사례 314건, 세 모델의 블라인드 판정 결과, 규칙 기준선, 약관 적용 실험 180건, 현직 심사역 3명의 블라인드 검증 자료와 채점 스크립트는 저자 저장소에 보관되어 있으며 요청 시 제공한다. 보고한 모든 수치는 합성 사례를 약관에서 유도한 정답과 대조한 결과로, 사람의 gold 라벨이 아니다."));

const doc=new Document({
  styles:{ default:{
    document:{run:{font:FONT,size:22},paragraph:{spacing:{line:300}}},
    heading1:{run:{font:FONT,size:25,bold:true,color:"000000"},paragraph:{spacing:{before:300,after:130},keepNext:true}},
  }},
  sections:[{properties:{page:{margin:{top:1440,bottom:1440,left:1440,right:1440}}},children:c}],
});
Packer.toBuffer(doc).then(buf=>{const out=process.argv[2]||"out.docx";fs.writeFileSync(out,buf);console.log("wrote",out,buf.length,"bytes");});
