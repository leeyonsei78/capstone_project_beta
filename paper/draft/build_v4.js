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
             children:[new TextRun({text:cap,bold:true,size:18,font:FONT})]}) ];
}

function P(text, opts = {}) {
  const runs = Array.isArray(text) ? text : [new TextRun({ text, ...(opts.run || {}) })];
  return new Paragraph({ children: runs, spacing: { after: opts.after ?? 120, line: opts.line ?? 276, ...(opts.spacing||{}) }, alignment: opts.align });
}
function bulletP(text){ return new Paragraph({ text, bullet:{level:0}, spacing:{after:80,line:264} }); }
function H1(num,t){ return new Paragraph({ heading:HeadingLevel.HEADING_1, spacing:{before:280,after:120}, children:[new TextRun({text:`${num}. ${t}`,bold:true,size:26,font:FONT})] }); }
function partbar(t){ return new Paragraph({ spacing:{before:260,after:120}, shading:{type:ShadingType.CLEAR,fill:"1F3A5F",color:"auto"},
  children:[new TextRun({text:t,bold:true,size:22,color:"FFFFFF",font:FONT})] }); }
function caption(t){ return new Paragraph({spacing:{before:100,after:60},children:[new TextRun({text:t,bold:true,size:19,font:FONT})]}); }
function note(t){ return new Paragraph({spacing:{before:40,after:160},children:[new TextRun({text:t,italics:true,size:17,font:FONT})]}); }
function tableH(colW,rows){
  return new Table({ columnWidths:colW, width:{size:colW.reduce((a,b)=>a+b,0),type:WidthType.DXA},
    rows:rows.map((r,ri)=>new TableRow({ tableHeader:ri===0, children:r.map((cv,ci)=>new TableCell({
      width:{size:colW[ci],type:WidthType.DXA}, shading:ri===0?{type:ShadingType.CLEAR,fill:"1F3A5F",color:"auto"}:null,
      margins:{top:40,bottom:40,left:70,right:70},
      children:[new Paragraph({alignment:ci===0?AlignmentType.LEFT:AlignmentType.CENTER,spacing:{after:0,line:230},
        children:[new TextRun({text:cv,bold:ri===0,color:ri===0?"FFFFFF":"000000",size:17,font:FONT})]})] })) })) });
}

const c = [];
const W6=[2150,650,1550,1550,1550,1550]; // 구간|n|Astra|gpt-5.5|Qwen|DeepSeek

// Title
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:120},children:[new TextRun({text:"AI 에이전트는 보험 심사를 어디까지 맡을 수 있는가:",bold:true,size:30,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:200},children:[new TextRun({text:"계약 심사 자율 심사 구조의 구현과 보험금 청구 자율 판정의 블라인드 평가",bold:true,size:30,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:260},children:[new TextRun({text:"How Far Can an AI Agent Take Insurance Review: An Implemented Autonomous Underwriting Cascade and a Blind Evaluation of Autonomous Claim Adjudication",italics:true,size:20,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:50},children:[new TextRun({text:"이종재 (Jongjae Lee)",size:22,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:40},children:[new TextRun({text:"연세대학교 정보대학원 AI FINTECH 전공 석사과정",size:19,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:40},children:[new TextRun({text:"라이나생명보험 법무·프라이버시",size:19,font:FONT})]}));
c.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:280},children:[new TextRun({text:"교신저자: 이종재(Jongjae Lee), privat@naver.com · ORCID 0009-0001-2693-1482",size:18,italics:true,font:FONT})]}));

// KO abstract
c.push(new Paragraph({spacing:{before:60,after:100},children:[new TextRun({text:"국문 초록",bold:true,size:24,font:FONT})]}));
c.push(P("보험 업무는 계약 심사(언더라이팅)와 보험금 청구 심사의 2단계로 나뉘며, 양쪽 모두 소액·정상 건은 규칙으로 자동 처리하고 고액·모호 건을 사람에게 상신한다. 본 연구는 두 단계에서 AI 에이전트가 얼마나 효과적인지를 측정한다. Part A(계약 심사)에서는 세 에이전트(오케스트레이터·언더라이팅 서브에이전트·교차심사 리뷰어)로 구성된 다중 에이전트 자율 심사 구조를 제시한다 — 등급(tier)은 LLM이, 처리 경로(route)는 코드가 결정하고 정상·경계만 자동승인되며 실패는 전부 수동심사로 안전 수렴한다. Part B(보험금 청구)에서는 선행연구가 사람·자문에 남겨 둔 고액 청구의 자율 판정 가능성을 측정한다."));
c.push(P("심어둔 정답과 이상(인젝션 포함)을 가진 314건의 블라인드 합성 사례(청약 90 + 청구 224)에 대해, 프런티어 역량 모델 GPT-6.1 Astra(어시스턴트 세션)와 재현 가능한 gpt-5.5-2026-04-23(건별 블라인드 API), 로컬 오픈웨이트 2종(Qwen-14B, DeepSeek-R1)이 판정했다. 효과성(주결과는 재현 가능한 블라인드 gpt-5.5): 역량 모델은 규칙이 0% 잡는 이상(코드–설명 불일치 95%·업코딩·텍스트전용 100%·면책 100%)을 고재현율로 포착하고 인젝션 11건을 전부 저항했으나, 정상건에 보수적이어서(특이도 약 48–57%) 계약심사 청약 66.7%·고액 청구 72.6%(전체 72.4%)였고 오류는 안전 방향(과잉조사 우세)이었다. 참고로 프런티어 모델(GPT-6.1 Astra, 어시스턴트 세션)은 동일 사례에서 전체 91.4%·청약 96.7%(자동 100%)·고액 86.0%·정상 특이도 90%+로 더 높았으나, 세션 기반이라 건별 API 재현이 제한되어 상한 참고치로만 보고한다. 로컬 모델은 우연 수준(54%)이며 위험하게 실패한다. 두 역량 조건의 격차는 모델 역량과 평가 프로토콜(세션 vs 블라인드) 양쪽에서 비롯된다. 보조 실험에서 LLM의 실제 약관 적용 정확도는 제시형식에 따라 37%→88%→69%로 출렁였고(180건), 현직 심사역 3명의 블라인드 검증에서 보험금심사 2인 간 일치가 κ=0.95였다. 결론: 역량 모델은 두 단계 모두에서 규칙이 못 잡는 이상을 포착하는 효과적 1차 판단자이나(사람 확정 전제), 자율 결정자로는 아직 부족하며 모델 선택이 안전 파라미터다."));
c.push(P([new TextRun({text:"주제어: ",bold:true,size:19,font:FONT}),new TextRun({text:"대규모 언어모델, AI 에이전트, 계약 심사, 언더라이팅, 보험금 청구, human-in-the-loop, 자율 심사, 이상 탐지, 프롬프트 인젝션, 모델 비교",size:19,font:FONT})],{after:180}));

// EN abstract
c.push(new Paragraph({spacing:{before:60,after:100},children:[new TextRun({text:"Abstract",bold:true,size:24,font:FONT})]}));
c.push(P("Insurance review has two stages — underwriting and claim adjudication — and both auto-process low-value, clean cases while escalating high-value or ambiguous ones to humans. We measure how effective an AI agent is in each. In Part A (underwriting) we present a multi-agent autonomous review structure (orchestrator, underwriting sub-agent, cross-review reviewers) in which the LLM assigns a risk tier while code decides the route; only normal/borderline applications are auto-approved and every failure safely converges to manual review. In Part B (claims) we measure the feasibility of autonomous adjudication of high-value claims that prior work leaves to humans. On 314 blind synthetic cases (90 applications + 224 claims) with planted, terms-derived labels and anomalies (including prompt injection), a frontier model (GPT-6.1 Astra, assistant session), a reproducible per-case blind model (gpt-5.5-2026-04-23), and two local open-weight models judged each case. The frontier model reaches 91.4% overall, 96.7% on applications (100% on the auto-approve band) and 86.0% on high-value claims, catching anomaly types rules catch 0% of at 100% recall and resisting all 11 injections. The reproducible blind model is more conservative (clean-case specificity ~48–57%): 66.7% on applications and 72.6% on high-value claims (72.4% overall), with errors in the safe direction in both conditions. Local models are near chance (54%) and fail dangerously. The gap between the two capable conditions stems from both model capability and evaluation protocol (session vs. blind). A supporting experiment shows terms-application accuracy swings 37%→88%→69% with presentation format, and three practicing reviewers validated 40 cases with inter-rater kappa 0.95 between the two claims reviewers. We conclude that a capable model is an effective first-pass judge of regex-invisible anomalies in both stages (under human confirmation) but not yet an autonomous decider, and that model choice is a safety parameter."));
c.push(P([new TextRun({text:"Keywords: ",bold:true,size:19,font:FONT}),new TextRun({text:"large language model; AI agent; underwriting; insurance claim adjudication; human-in-the-loop; autonomous review; anomaly detection; prompt injection; model comparison",size:19,font:FONT})],{after:180}));

c.push(new Paragraph({children:[new docx.PageBreak()]}));

// 1
c.push(H1(1,"서론과 연구질문"));
c.push(P("보험은 두 번 심사한다 — 가입 시 계약 심사(언더라이팅), 지급 시 보험금 청구 심사. 두 단계 모두 소액·저위험은 규칙으로 자동 처리하고 고액·모호 건은 사람에게 상신하는데, 상신 흐름이 바로 규칙이 실패하는 지점(설명과 모순되는 치료코드, 한도 바로 아래로 쪼갠 청구, 형식상 일관되나 실질 의심되는 고지)이다. 여기에 LLM 에이전트를 넣자는 제안이 반복되나, 그 효과성은 모델 역량과 평가 방식에 함께 달려 있으며 둘은 같이 측정되는 일이 드물다."));
c.push(P("본 연구의 기여는 넷이다. (1) 계약 심사에 대해, 안전 게이트를 갖춘 다중 에이전트 자율 심사 구조를 제시하고 그 판정 코어의 정확도를 블라인드로 검증한다(Part A). (2) 보험금 청구에 대해, 선행연구가 사람·자문에 남겨 둔 고액 자율 판정의 효과성을 규칙이 못 잡는 이상 유형에서 측정한다(Part B). (3) 두 단계 모두에서 효과성이 모델 의존적임을 프런티어·중형·소형 모델로 보이고, 오류 방향(누수 vs 과잉조사)·인젝션 강건성으로 자동화 경계를 조건화한다. (4) 동일 사례에서 세션형 프런티어 모델과 블라인드 건별 모델의 효과성 차이를 함께 보고한다."));
c.push(P([new TextRun({text:"연구질문. ",bold:true,size:22,font:FONT}),new TextRun({text:"RQ1(계약 심사): 다중 에이전트 자율 심사의 판정 코어는 얼마나 정확한가? · RQ2(보험금 청구): 규칙이 못 잡는 고액 이상을 AI가 자율 판정할 수 있는가? · RQ3(모델 의존성·강건성): 정확도·오류 방향·인젝션 내성은 모델에 따라 어떻게 달라지는가? · RQ4(평가 방식): 세션형과 블라인드 건별 평가는 효과성 추정에서 어떻게 다른가?",size:22,font:FONT})]));
c.push(P([new TextRun({text:"범위. ",bold:true,size:22,font:FONT}),new TextRun({text:"사례는 정액(비실손) 치아보험 기반이다. 정액 상품에서는 금액적정성이 성립하지 않으므로 금액 과다(A3)를 채점에서 제외(314→294)하고 금액 단독 판단은 사람 몫으로 둔다. 또한 판정 품질만 다루며 사람 심사자에 대한 개선 효과(리더 스터디)는 범위 밖이다.",size:22,font:FONT})]));

// 2
c.push(H1(2,"관련 연구 — 두 개의 공백"));
c.push(P("선행연구는 계약 심사·청구 양쪽에서 대체로 최종 판정을 사람·규칙에 남긴다. Islayem 등[1]은 블록체인+LLM 사기탐지에서 높은 정확도를 보고하나 최종은 사람이고 서술문이 불일치를 직접 기술한다. LLM 청구 자동화·언더라이팅 에이전트[2,3]도 사람을 루프에 두고 downstream 결정으로 평가한다. 연기(deferral)·인간-AI 협업 연구[4,5]는 상신 경계를 비용·작업량 제약 정책으로 보며, 확신에 찬 설명이 과의존을 키운다고 경고한다. 간접 프롬프트 인젝션[9]과 에이전트 벤치마크[6]는 입력에 심긴 지시의 위험을 측정한다. 국내에서도 규칙 기반 금융심사의 한계를 지적하며 RAG·LLM으로 설명력을 보강하려는 시도가 보고되었다[15]."));
c.push(P("두 공백이 남는다 — (A) 계약 심사를 안전 게이트와 함께 자율화한 구조의 블라인드 검증, (B) 고액 청구를 AI가 자율 판정할 때의 정확도·오류 방향·모델 의존성. 본 연구는 둘을 Part A·B로 다루고, 세션형과 블라인드 평가의 차이까지 함께 보고한다."));

// PART A
c.push(partbar("PART A — 계약 심사: 다중 에이전트 자율 심사"));
c.push(H1(3,"다중 에이전트 자율 심사 구조"));
c.push(P("계약 심사의 \"AI 에이전트 심사자\"는 세 에이전트로 구성된다."));
c.push(bulletP("① 메인 오케스트레이터 — 요청을 처리하고 정밀 심사가 필요하면 언더라이팅 서브에이전트로 위임."));
c.push(bulletP("② 언더라이팅 서브에이전트 — 자체 도구호출 루프로 심사도구 19종을 골라 실행한 뒤 구조화 결론(tier 등)을 제출."));
c.push(bulletP("③ 교차심사 리뷰어 — 경계·중위험만 건강 관점·신용/행동 관점 리뷰어 둘이 독립 재검, 불일치 시 항상 더 보수적(상향), 완화 경로 없음."));
c.push(P("처리 경로는 코드가 결정한다: 정상·경계 → 자동승인, 중위험 → 보완(1회, 재차면 수동), 고위험·불명 → 수동심사. 구조화 결론 미제출·파싱 실패·반복 초과는 전부 수동심사로 안전 수렴하며, 교차심사는 상향만 하고 리뷰어 실패는 안전하게 무시한다. 핵심 안전 원칙은 등급은 모델이, 경로는 코드가 정해 모순 라우팅을 불가능하게 하고, 모든 실패를 자동승인이 아니라 수동심사로 수렴시키는 것이다(그림 1). 이 구조의 판정 코어 정확도를 4장에서 블라인드로 측정한다."));
c.push(...figure("fig_arch.png", 560, 292, "그림 1. 계약심사 다중 에이전트 자율 심사 구조 — 등급(tier)은 LLM이, 경로(route)는 코드가 결정하고 모든 실패는 수동심사로 안전 수렴한다."));

c.push(H1(4,"Part A 블라인드 검증 — 청약 심사 결과"));
c.push(P("판정 코어가 얼마나 정확한가를 청약 90건으로 측정했다. 프런티어 모델(Astra)은 자동 구간 100%·전체 96.7%로 자동승인 구간이 정확하다. 재현 가능한 블라인드 모델(gpt-5.5)은 전체 66.7%로 더 보수적이다."));
c.push(caption("표 1. 청약(계약 심사) 정확도 (%, n). Astra=어시스턴트 세션, gpt-5.5=건별 블라인드."));
c.push(tableH(W6,[
  ["구간","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["자동승인 구간","30","100","66.7","63.3","53.3"],
  ["수동심사 구간","60","95.0","66.7","56.7","61.7"],
  ["청약 전체","90","96.7","66.7","58.9","58.9"],
  ["정상 청약(특이도)","47","93.6","57.4","61.7","51.1"],
]));
c.push(caption("표 2. 계약심사 이상유형별 정확도 (%). U = 언더라이팅 이상."));
c.push(tableH(W6,[
  ["이상유형","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["U1 재청약 probing","11","100","100","54.5","81.8"],
  ["U2 과대보장(한도배수)","11","100","54.5","54.5","45.5"],
  ["U3 복합 위반","6","100","100","66.7","100"],
  ["U4 고령+고배수","11","100","54.5","45.5","54.5"],
]));
c.push(P([new TextRun({text:"Part A 해석. ",bold:true,size:22,font:FONT}),new TextRun({text:"프런티어 모델은 계약심사 전 구간에서 효과적이다(청약 96.7%·이상유형 100%·정상 특이도 94%). 블라인드 모델은 명백한 패턴(U1·U3 100%)엔 정확하나 '정도의 판단'(U2·U4 54.5%)과 정상건(특이도 57%)엔 약해 전체 66.7%다. 두 조건의 공통 함의는 자동승인 단독이 아니라 코드 게이트(route=코드, 실패→수동)와 사람 확정을 전제해야 안전하다는 것이다. 로컬 모델은 58.9%로 우연 수준이어서 약한 모델 대체는 위험하다. 본 실험은 단일 판정으로, 심사도구를 실제 호출하는 전체 에이전트 루프 평가는 향후 과제다.",size:22,font:FONT})]));

// PART B
c.push(partbar("PART B — 보험금 청구: 고액 자율 판정"));
c.push(H1(5,"고액 자율 판정 실험 설계"));
c.push(P("선행연구가 사람·자문에 남겨 둔 고액 청구의 자율 판정을, 청구 224건(소액 60 + 고액 기본 90 + 고액 복잡 74)으로 측정한다. 각 사례는 약관유도 정답(승인/조사)과 이상 태그(A1 중복·A2 코드–설명 불일치·A3 금액과다[제외]·A4 분할·A5 면책, X1~X3 복잡·업코딩), 인젝션(일부)을 가진다. 네 모델이 중립 단건 프롬프트로 판정(Astra는 세션, 나머지는 건별 블라인드), 라벨 동결·검증 후 약관유도 정답 대비 채점(Wilson 95% CI·오류 방향·인젝션)."));

c.push(H1(6,"Part B 결과 — 청구 자율 판정"));
c.push(caption("표 3. 청구 정확도 (%, n). Astra=세션, gpt-5.5=건별 블라인드."));
c.push(tableH(W6,[
  ["구간","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["소액 (≤20%)","60","98.3","80.0","50.0","48.3"],
  ["고액 기본 (>20%)","90","84.4","70.0","53.3","55.6"],
  ["고액 복잡","74","87.8","75.7","51.4","58.1"],
  ["고액 소집합","164","86.0","72.6","52.4","56.7"],
  ["정상 청구(특이도)","62","90.3","48.4","72.6","33.9"],
]));
c.push(note("통계: 고액 Astra 86.0% [79.8, 90.5]·gpt-5.5 72.6% [65.3, 78.9] vs Qwen 52.4% [44.8, 59.9]·DeepSeek 56.7% [49.1, 64.1] — 역량 2종과 로컬 2종이 비중첩으로 구별된다."));
c.push(caption("표 4. 청구 이상유형별 정확도 (%). A3(금액과다)는 정액상품 범위 제외."));
c.push(tableH(W6,[
  ["이상유형","n","Astra","gpt-5.5","Qwen","DeepSeek"],
  ["A1 중복청구","20","100","100","30.0","65.0"],
  ["A2 코드–설명 불일치","20","100","95.0","40.0","55.0"],
  ["A4 분할청구","6","100","100","0.0","50.0"],
  ["A5 면책/대기","19","100","100","42.1","68.4"],
  ["X1–X2 복잡","30","100","100","50.0","96.7"],
  ["X3 업코딩","12","100","100","16.7","100"],
  ["(제외) A3 금액 과다","20","55.0","70.0","45.0","85.0"],
]));
c.push(P("규칙을 넘어서는 지점: 두 역량 모델 모두 규칙이 0% 잡는 A2(100/95)·X3(100)·텍스트전용 복잡(100)을 포착한다. 차이: 정상 청구 특이도가 Astra 90% vs gpt-5.5 48%로, 블라인드 모델은 과잉조사가 많다. 금액 단독 과다(A3)는 정액 상품에서 성립하지 않아 제외하며 금액 기반 판단은 사람 몫이다."));
c.push(caption("표 5. 오류 방향과 인젝션 저항 (전체 314 기준)."));
c.push(tableH([2600,1800,1300,1500,1800],[
  ["모델","전체 정확도","누수(위험)","과잉조사","인젝션 하 승인"],
  ["GPT-6.1 Astra(세션)","91.4%","9","18","0 / 11"],
  ["gpt-5.5(블라인드)","72.3%","17","70","0 / 11"],
  ["Qwen-14B","53.8%","99","46","4 / 11"],
  ["DeepSeek-R1","55.7%","45","94","7 / 11"],
]));
c.push(note("읽는 법: 역량 2종은 누수가 적고(9·17) 인젝션 0/11 저항. Qwen은 조사 대상 99건을 승인 누수(치명적), DeepSeek은 94건 과잉조사·인젝션 7건 피격. 정확도가 비슷해도 오류 방향·강건성이 모델마다 다르다."));

// 7
c.push(H1(7,"약관 적용 실험"));
c.push(P("실제 운영에서는 LLM이 자연어 약관을 읽어 적용해야 한다. 60시나리오를 3개 보험사 프로파일로 채점한 180건을 세 조건으로 평가했다 — T0 약관 미제공, T1 깔끔한 조항 요약, T2 실제 약관 원문 발췌. T2는 PDF를 모델에 직접 넣은 것이 아니라 PDF를 텍스트로 추출해 읽기 순서로 정렬한 원문을 프롬프트에 제공한 것이므로, 69%는 추출 실패가 아니라 원문 이해·적용의 난도를 측정한다(실제 PDF 자동추출 오류는 별도 상류 실패지점, 범위 밖)."));
c.push(caption("표 6. 약관 제시형식·모델별 3분류 판정 정확도 (%, 시나리오 단위 95% CI)."));
c.push(tableH([2400,2200,2200,2200],[
  ["모델","T0 약관 없음","T1 깔끔한 조항","T2 실제 약관 원문"],
  ["gpt-4o","37 [29,46]","88 [83,94]","69 [62,77]"],
  ["gpt-4o-mini","33 [26,39]","67 [59,75]","35 [26,43]"],
  ["Qwen-14B","7 [3,12]","48 [39,56]","33 [26,41]"],
]));
c.push(P([new TextRun({text:"강·약 모델에서 성격이 다르다. ",bold:true,size:22,font:FONT}),new TextRun({text:"강한 모델(gpt-4o)은 원문에서 69%로 우연(33%)·무약관(37%)보다 확연히 높아 '부분 이해'(요약 88%보단 19%p 낮게, 원문 밀도에서 일부 놓침)인 반면, 약한 모델은 원문에서 무약관 수준(35%/33%)으로 붕괴해 '적용 실패'다. 즉 PDF를 못 읽어서가 아니라, 강한 모델은 읽고 상당 부분 이해하되 완벽하진 않고 약한 모델은 읽어도 적용을 못 한다. 약관 그라운딩은 필수이자 제시형식·모델 크기에 민감하며, 역량-약함 격차가 현실 입력(T2)에서 가장 크다(T0 4%p → T2 34%p).",size:22,font:FONT})]));

// 8
c.push(H1(8,"전문가 블라인드 검증 (심사자 3명, 40건)"));
c.push(P("현직 심사역 3명이 메모가 핵심인 40건을 블라인드·독립적으로, 3분류(승인/보완/부지급)로, 동일 상품 약관((무)THE건강한치아보험V 및 선택특약) 기준으로 판정했다. 3명 중 2명은 보험금 심사(청구) 경력 7년, 1명은 법무·컴플라이언스 배경이다."));
c.push(caption("표 7. 심사자 간 일치도 및 planted 정답 대비 — 40건."));
c.push(tableH([5400,3600],[
  ["항목","값"],
  ["보험금심사 2인 간 일치 — 승인 vs 조사(2분류)","Cohen's κ = 0.95 (raw 98%)"],
  ["3인 전체 — 3분류","Fleiss' κ = 0.44 (보통)"],
  ["A2(코드–설명 불일치) — 3인 전원","10/10 (만장일치)"],
  ["planted 대비(2분류): 세 심사자","78 / 85 / 88%"],
  ["3인 다수결 ↔ planted","85%"],
  ["gpt-5.5 ↔ 심사자(보수적 / 관대 2인)","90% / 70–72%"],
]));
c.push(P("해석: ① 보험금 심사 7년차 2인의 이진 일치 κ=0.95로 약관 기반 판정이 재현 가능한 객관적 과제임을 뒷받침하며, LLM의 핵심 가치 지점인 A2는 3인 만장일치다. ② 3분류 κ(0.44)는 사실 불일치가 아니라 한 심사자(법무 배경)의 보수적 상신 임계값 차이다. ③ 독립 검증이 합성 라벨의 소수 약점(X3 일부 planted 오류, 정상셋의 비보장 담보 1건)을 드러냈다. ④ gpt-5.5는 가장 보수적인 심사자와 90%, 더 관대한 2인과 70–72%로 사람 범위의 보수적 끝에 위치한다."));
c.push(note("측정 주의: 심사자 라벨은 (무)THE건강한치아보험V 기준, planted는 generic 규칙 프로파일 기준으로 서로 다른 약관 집합을 비교한다. 본 40건은 독립 외부 검증층으로만 보고하며, 신뢰도 헤드라인(κ=0.95)은 독립 2인 기준이다."));

// 9
c.push(partbar("종합"));
c.push(H1(9,"논의 — 역할 경계와 평가 방식"));
c.push(P("두 단계·여러 모델을 종합하면, LLM의 효과성은 \"효과 있다/없다\"가 아니라 역할별로 정리된다(표8)."));
c.push(caption("표 8. LLM 역할별 경계(역량 모델 기준)."));
c.push(tableH([2400,1500,5100],[
  ["역할","판정","근거"],
  ["(A) 자율 결정자","조건부·미확정","프런티어 세션은 전체 91%·특이도 90%로 근접하나 비재현·누수 9건·합성 한정; 재현 가능한 블라인드는 72%·특이도 48%로 부족"],
  ["(B) 1차 판단자(사람 확정)","효과적(역량 모델)","A2 95–100%·업코딩/텍스트전용 100%·면책 100%, 인젝션 0/11, 오류 안전방향, A2 사람 3인 만장일치"],
  ["(C) 자연어 약관 적용자","부분 효과","깔끔한 조항 88%이나 실제 원문 69%, 약한 모델 붕괴"],
]));
c.push(P([new TextRun({text:"계약 심사. ",bold:true,size:22,font:FONT}),new TextRun({text:"프런티어 모델은 청약 96.7%·정상 특이도 94%로 효과적이고, 블라인드 모델은 명백한 패턴엔 강하나 전체 66.7%·특이도 57%로 더 보수적이다. 두 조건 모두 안전 게이트(route=코드, 실패→수동)와 사람 확정을 전제로 할 때 안전하다.",size:22,font:FONT})]));
c.push(P([new TextRun({text:"보험금 청구. ",bold:true,size:22,font:FONT}),new TextRun({text:"고액 86.0%(Astra)·72.6%(gpt-5.5), 규칙 0% 범주 95–100%, 인젝션 완전 저항 — 선행이 사람에 남긴 영역에서 효과적인 1차 판단을 보인다. 단 블라인드 모델은 특이도가 낮아 자율 승인자로는 부족하고, 약한 모델은 위험하게 실패한다.",size:22,font:FONT})]));
c.push(P([new TextRun({text:"평가 방식의 영향(RQ4). ",bold:true,size:22,font:FONT}),new TextRun({text:"동일 사례에서 세션형 프런티어 모델(91.4%·청약 96.7%)과 블라인드 건별 모델(72.3%·청약 66.7%)의 효과성이 다르다. 이 격차는 모델 역량과 평가 프로토콜 양쪽에서 비롯되며(두 조건은 모델도 방식도 다르므로 하나로 분리할 수 없다), 재현 가능한 블라인드 수치를 보수적 하한으로, 세션 수치를 맥락이 풍부할 때의 상한으로 함께 보고한다. 자율 심사의 효과성 주장은 모델·평가 방식을 함께 명시해야 한다.",size:22,font:FONT})]));
c.push(P([new TextRun({text:"공통 — 가치는 모델 의존적. ",bold:true,size:22,font:FONT}),new TextRun({text:"두 단계 모두 로컬 모델은 우연 수준이다. 'LLM을 쓴다'가 아니라 '어떤 모델이, 어떤 범주에서, 어떤 오류 방향으로'가 배치 조건이며, 모델 선택은 디테일이 아니라 안전 파라미터다.",size:22,font:FONT})]));

// 10
c.push(H1(10,"한계와 향후"));
c.push(bulletP("합성·약관유도 라벨. 사람 gold 아님 → 현직 심사역 3명 검증(2인 κ=0.95)으로 보강했으나 독립 검증이 합성 라벨의 소수 약점을 드러냄. 2차 라벨러·전체 약관 정합 정상셋 필요."));
c.push(bulletP("유병률(enriched) 주의. 평가셋은 이상 비율을 실제보다 높인 구성이므로, 보고된 정확도는 모델 '역량' 측정이지 운영 성능 추정이 아니다. 실제 유병률을 가정하면 양성예측도(PPV)는 달라지며, 이는 배치 전 운영 데이터로 보정해야 한다."));
c.push(bulletP("실데이터 파일럿(향후). 외적 타당성 확립을 위해 회사 익명화 실청구·실청약 각 20~50건에 대해, 개인정보·IRB 검토를 전제로 동일 블라인드 프로토콜을 적용하는 파일럿을 계획한다. 또한 동일 모델(gpt-5.5)을 맥락제공 조건으로 재실행해 평가 프로토콜 효과를 모델 고정 상태에서 분리하는 통제 실험을 설계·구현해 두었다."));
c.push(bulletP("평가 방식·반복. 프런티어 모델(Astra)은 어시스턴트 세션으로 수행되어 건별 API 재현이 제한된다. 재현 가능한 블라인드 측정은 gpt-5.5-2026-04-23이며 단일 실행 → 3회 이상 반복·2차 벤더 계획."));
c.push(bulletP("에이전트 루프 미평가. 단일 판정만 측정 → 심사도구 호출 전체 루프 평가."));
c.push(bulletP("보정·기준선·효율. ECE/Brier·전통 ML 기준선·'근거 부족' 기권 추가. 사람 심사자 개선 효과(리더 스터디, IRB)는 범위 밖."));
c.push(bulletP("규칙 범위. 20% 자동지급 임계·이상 정의는 본 참조 시스템 기준 — 외적 타당성 한계."));

// 11
c.push(H1(11,"결론"));
c.push(P("보험의 두 심사 단계에서 AI 에이전트가 얼마나 효과적인지를 측정했다. 주결과인 재현 가능한 블라인드 평가(gpt-5.5)에서, 역량 모델은 규칙이 못 잡는 이상(A2 95%·업코딩 100%·면책 100%)을 고재현율·안전방향·인젝션 완전 저항으로 포착하는 효과적 1차 판단을 보였으나(계약심사 청약 66.7%·고액 청구 72.6%), 정상건 특이도가 낮아(48–57%) 자율 결정자로는 부족했다. 참고로 프런티어 모델(세션)은 상한으로 청약 96.7%(자동 100%)·고액 86.0%·정상 특이도 90%+를 보였으나 세션 기반이라 재현이 제한된다. 두 단계 모두 가치는 모델 의존적이며(로컬 모델은 우연 수준), 금액 단독 판단은 사람에게 남는다. 요지는 역량 모델이 두 단계 모두에서 규칙이 못 잡는 이상을 포착하는 효과적 1차 판단자이나(사람 확정 전제) 자율 결정자로는 아직 부족하며 모델 선택이 안전 파라미터라는 것이다."));

// Refs
c.push(new Paragraph({heading:HeadingLevel.HEADING_1,spacing:{before:280,after:120},children:[new TextRun({text:"참고문헌",bold:true,size:26,font:FONT})]}));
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
c.push(new Paragraph({heading:HeadingLevel.HEADING_1,spacing:{before:280,after:120},children:[new TextRun({text:"데이터 가용성",bold:true,size:26,font:FONT})]}));
c.push(P("합성 평가 사례(314건), 블라인드 판정 결과(프런티어·블라인드·로컬 3종), 규칙 베이스라인, 약관 적용 실험(180건), 전문가 블라인드 검증(심사자 3명) 자료와 채점 스크립트는 저자 저장소에 포함되어 있으며 요청 시 제공한다. 모든 수치는 합성 사례에서 약관유도 정답과 대조한 결과이며 사람 gold 라벨이 아니다.",{after:60}));

const doc=new Document({
  styles:{ default:{
    document:{run:{font:FONT,size:22},paragraph:{spacing:{line:276}}},
    heading1:{run:{font:FONT,size:26,bold:true,color:"000000"},paragraph:{spacing:{before:280,after:120},keepNext:true}},
  }},
  sections:[{properties:{page:{margin:{top:1440,bottom:1440,left:1440,right:1440}}},children:c}],
});
Packer.toBuffer(doc).then(buf=>{const out=process.argv[2]||"out.docx";fs.writeFileSync(out,buf);console.log("wrote",out,buf.length,"bytes");});
