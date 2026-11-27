// KCI 국문 본문 manuscript builder (docx-js)
const docx = require("docx");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
        Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType, ImageRun } = docx;
const fs = require("fs");

const FONT = "Malgun Gothic";
const CW = 9000; // content width dxa (A4, 1in margins)
const FIGDIR = process.argv[3] || "C:/test_capstone_project_beta/paper/draft/figures";

function figure(file, w, h, captionText) {
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 160, after: 40 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync(FIGDIR + "/" + file),
        transformation: { width: w, height: h } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 180 },
      children: [new TextRun({ text: captionText, bold: true, size: 18, font: FONT })] }),
  ];
}

function P(text, opts = {}) {
  const runs = Array.isArray(text) ? text : [new TextRun({ text, ...(opts.run || {}) })];
  return new Paragraph({
    children: runs,
    spacing: { after: opts.after ?? 120, line: opts.line ?? 276, ...(opts.spacing || {}) },
    alignment: opts.align,
    ...(opts.indent ? { indent: opts.indent } : {}),
  });
}
function bulletP(text) {
  return new Paragraph({ text, bullet: { level: 0 }, spacing: { after: 80, line: 264 } });
}
function H1(num, title) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 280, after: 120 },
    children: [new TextRun({ text: `${num}. ${title}`, bold: true, size: 26, font: FONT })],
  });
}
function H2(num, title) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 180, after: 90 },
    children: [new TextRun({ text: `${num} ${title}`, bold: true, size: 23, font: FONT })],
  });
}
function cell(text, w, { bold = false, align = AlignmentType.LEFT, shade = null } = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: shade ? { type: ShadingType.CLEAR, fill: shade, color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: [new Paragraph({
      alignment: align,
      spacing: { after: 0, line: 240 },
      children: [new TextRun({ text, bold, size: 18, font: FONT })],
    })],
  });
}
function table(colW, rows) {
  return new Table({
    columnWidths: colW,
    width: { size: colW.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    rows: rows.map((r, ri) => new TableRow({
      tableHeader: ri === 0,
      children: r.map((c, ci) => cell(
        c, colW[ci],
        { bold: ri === 0, align: ci === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
          shade: ri === 0 ? "E7E6E6" : null }
      )),
    })),
  });
}
function caption(text) {
  return new Paragraph({ spacing: { before: 100, after: 60 },
    children: [new TextRun({ text, bold: true, size: 19, font: FONT })] });
}
function note(text) {
  return new Paragraph({ spacing: { before: 40, after: 160 },
    children: [new TextRun({ text, italics: true, size: 17, font: FONT })] });
}

const children = [];

// ── Title block ───────────────────────────────────────────────
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: "약관 기반 보험심사 캐스케이드:", bold: true, size: 32, font: FONT })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 240 },
  children: [new TextRun({ text: "결정론적 규칙의 한계와 LLM 판단의 경계", bold: true, size: 32, font: FONT })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 300 },
  children: [new TextRun({ text: "A Terms-Grounded Cascade for Insurance Review: Where Deterministic Rules End and LLM Judgment Begins",
    italics: true, size: 22, font: FONT })],
}));
// Author apparatus (placeholders for the user to fill)
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 },
  children: [new TextRun({ text: "이종재", size: 22, font: FONT })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
  children: [new TextRun({ text: "연세대학교 정보대학원 AI FINTECH 전공 석사과정", size: 19, font: FONT })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 },
  children: [new TextRun({ text: "라이나생명보험 법무·프라이버시", size: 19, font: FONT })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 30 },
  children: [new TextRun({ text: "이종재 ORCID: https://orcid.org/0009-0001-2693-1482", size: 17, font: FONT })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 300 },
  children: [new TextRun({ text: "교신저자: 이종재(Jongjae Lee), privat@naver.com", size: 18, italics: true, font: FONT })] }));

// Scope note
children.push(new Paragraph({
  spacing: { after: 200 }, border: { top: { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB", space: 6 },
    bottom: { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB", space: 6 } },
  children: [new TextRun({ text: "본 논문의 모든 수치는 합성(synthetic) 사례에서, 각 상품 약관으로부터 유도된 planted 정답과 대조한 결과이며, 사람 전문가 gold 라벨이 아니고 외부 타당성을 증명하지 않는다(3·8장). 실험1의 역량 모델은 재현 가능한 API 모델(gpt-5.5-2026-04-23)을 건별 블라인드 호출해 측정했으며, 초기의 재현 불가능한 어시스턴트 세션 결과는 폐기했다(4.1절).",
    size: 17, italics: true, font: FONT })],
}));

// ── 국문 초록 ─────────────────────────────────────────────────
children.push(new Paragraph({ spacing: { before: 120, after: 100 },
  children: [new TextRun({ text: "국문 초록", bold: true, size: 24, font: FONT })] }));
children.push(P("보험사는 소액·구조적으로 정상인 건을 규칙으로 자동 처리하고, 나머지를 사람 심사자에게 상신한다. 본 연구는 캐스케이드(cascade) 구조를 다룬다 — 결정론적 규칙엔진이 객관적·약관유도적 1차 심사를 하고, LLM은 규칙이 인코딩할 수 없는 잔여(residual)(자유텍스트 이상, 자연어 약관)만 맡아 승인/조사(보완)/부지급을 권고하며, 최종 결정은 사람이 확정한다. 정액(비실손) 치아보험에서는 모든 적격성 판단이 상품 약관으로 결정되므로, 정답은 구성(construction)상 객관적이어서 사람 gold 라벨이 필요 없다. 보험사마다 다른 약관은 서로 다르지만 각자 객관적인 정답을 내며, 이를 3개 보험사 규칙 프로파일로 모델링한다.", { after: 120 }));
children.push(P("두 실험을 수행했다. 실험1(블라인드 합성 314건; 정액 상품에서 성립하지 않는 금액적정성 범주 제외 → 294건)은 재현 가능한 역량 모델(gpt-5.5, 중립 프롬프트로 건별 API 호출)이 규칙이 못 잡는 텍스트 잔여를 커버하는지 측정한다. 결과: 규칙이 0% 잡는 이상을 고재현율로 포착(코드-설명 불일치 95%, 업코딩·텍스트전용 복잡사례 100%, 면책·대기기간 100%)하고 인젝션 11건을 전부 저항(0건 수행)했으나, 정상건에 보수적(특이도 ≈52%)이어서 과잉조사를 하여 전체 정확도는 72.4%, 오류는 압도적으로 안전한 방향(과잉조사 70 vs 위험 누수 11)이었다. 로컬 오픈웨이트 2종은 우연 수준(53–54%)이며 위험하게 실패한다. 방법론적 발견: 프로젝트 맥락을 본(완전 블라인드가 아닌) 어시스턴트 세션 측정은 91%를 보고했으나, 블라인드 건별 프로토콜에서는 72%로, 격차가 거의 전부 정상건 특이도(89.8%→51.8%)에서 발생한다. 실험2(60시나리오 × 3프로파일 = 180건, 재현 가능한 gpt-4o)에서 정확도는 약관 미제공 37% → 깔끔한 조항 88% → 실제 약관 원문 69%로 출렁이고, 작은 모델은 우연 수준으로 붕괴한다. 외부 검증으로 현직 심사역 3명이 40건을 약관 기반 블라인드로 판정했다: 보험금 심사 7년차 2인의 이진(승인/조사) 일치가 κ=0.95로 높고(A2 코드-설명 불일치는 3인 전원 만장일치), planted 정답과 78–88% 일치해 사례 구성을 검증했으며, gpt-5.5는 가장 보수적인 심사자와 90%·더 관대한 2인과 70–72% 일치해 사람 범위의 보수적 끝에 위치함을 확인했다.", { after: 120 }));
children.push(P("결론: 객관적·구조화 결정은 결정론적 규칙엔진의 몫이고, LLM의 방어 가능한 역할은 약관 그라운딩된 텍스트 잔여이며, 거기서 역량 모델은 고재현율·안전방향 필터이고 약한 모델은 위험하다. 최종 결정은 사람에게 남는다. 정답이 약관으로 정의되므로 평가에 사람 gold 라벨이 필요 없다.", { after: 100 }));
children.push(P([
  new TextRun({ text: "주제어: ", bold: true, size: 19, font: FONT }),
  new TextRun({ text: "대규모 언어모델, 보험금 청구 심사, 언더라이팅, 약관 기반 결정, 결정론적 캐스케이드, human-in-the-loop, 이상 탐지, 프롬프트 인젝션, 모델 비교", size: 19, font: FONT }),
], { after: 200 }));

// ── English Abstract ──────────────────────────────────────────
children.push(new Paragraph({ spacing: { before: 120, after: 100 },
  children: [new TextRun({ text: "Abstract", bold: true, size: 24, font: FONT })] }));
children.push(P("Insurers settle low-value, structurally clean cases automatically and escalate the rest to human reviewers. We study a cascade: a deterministic rule engine makes the objective, terms-derived first pass, and a large language model (LLM) handles only the residual that rules cannot encode — free-text anomalies and natural-language policy clauses — producing an approve / investigate / reject recommendation that a human reviewer confirms. Because, in a fixed-benefit (non-indemnity) dental product, every eligibility decision is determined by the product's terms, the ground truth is objective by construction and does not require human gold labels; different insurers' terms yield different-but-objective answers, which we model as three insurer rule profiles. We run two experiments on synthetic cases with planted, terms-derived labels. Experiment 1 (314 blind cases; amount-adequacy excluded as out-of-scope for a fixed-benefit product, leaving 294) measures whether a reproducible capable model (gpt-5.5, called per-case via API under a neutral blind prompt) covers the free-text residual that rules miss. It catches the anomaly types rules catch 0% of at high recall — code–narrative mismatch 95%, upcoding and text-only complex cases 100%, exclusion/waiting-period 100% — and resists all 11 prompt-injection attempts (0 obeyed), but is conservative on clean cases (≈52% specificity), so overall accuracy is 72.4% with errors overwhelmingly in the safe direction (over-investigation 70 vs. dangerous leakage 11). Two local open-weight models sit near chance (53–54%) and fail dangerously. A methodological result: an earlier non-blind assistant-session run reported 91%, but under a truly blind per-call protocol the reproducible number is 72% — the gap is almost entirely clean-case specificity. Experiment 2 (180 cases = 60 scenarios × 3 insurer profiles, reproducible gpt-4o) measures whether an LLM can apply the actual terms: accuracy swings from 37% (no terms) to 88% (clean clause) to 69% (verbatim policy text), and small models collapse toward chance. As external validation, three practicing reviewers judged 40 cases blind against one product's terms: two claims reviewers (7 years each) agree at Cohen's kappa 0.95 on the binary escalate/approve decision (all three flag code-narrative mismatch 10/10), they match the planted ground truth at 78-88%, and gpt-5.5 sits at the conservative end of the human range (90% agreement with the most conservative reviewer, 70-72% with the two more lenient ones), consistent with its low specificity. The objective, structured decision belongs to a deterministic rule engine; the LLM's defensible role is the terms-grounded textual residual, where a capable model is a high-recall, safe-direction filter and a weak one is unsafe; the final decision stays human; and evaluation needs no human gold labels because correctness is defined by the terms.", { after: 120 }));
children.push(P([
  new TextRun({ text: "Keywords: ", bold: true, size: 19, font: FONT }),
  new TextRun({ text: "large language model; insurance claim review; underwriting; terms-grounded decision; deterministic cascade; human-in-the-loop; anomaly detection; prompt injection; model comparison", size: 19, font: FONT }),
], { after: 240 }));

children.push(new Paragraph({ children: [new docx.PageBreak()] }));

// ── 1. 서론 ───────────────────────────────────────────────────
children.push(H1(1, "서론"));
children.push(P("청구·계약 심사는 2단계 파이프라인이다 — 소액·정상건은 규칙으로 자동 처리하고(STP), 나머지는 사람에게 상신한다. 상신 흐름에 LLM을 넣자는 제안이 반복되나, 본 논문의 질문은 LLM을 어디에 두어야 하며, 어떤 조건에서 안전한가이다."));
children.push(P("출발점은 보험 적격성 판단이 취향의 문제가 아니라는 관찰이다. 정액(fixed-benefit) 치아보험 — 실제 청구액 보상이 아니라 담보별 정액 지급 — 에서는 모든 판단(담보 대상인가? 면책·감액기간인가? 고지의무 위반인가?)이 상품 약관 + 사례 사실로 결정된다. 여기서 두 귀결이 전체 연구를 규정한다:"));
children.push(bulletP("정답은 구성상 객관적이다. 정답을 정의하는 데 사람 심사자 패널이 필요 없다 — 약관이 정한다. 보험사마다 약관이 달라 다른 답을 내지만, 각자 자기 약관에 대해 객관적이지 의견 불일치가 아니다. 이를 3개 보험사 규칙 프로파일로 직접 모델링한다."));
children.push(bulletP("구조화된 부분의 올바른 도구는 LLM이 아니라 결정론적 규칙엔진이다. 구조화 필드의 산술(금액 대 한도, 연령, 담보 수, 대기기간 경과일)로 고정되는 결정은 파이썬 규칙엔진이 객관적·감사가능·무비용으로 산출한다. 여기에 LLM을 넣으면 비용·변동성만 늘어난다."));
children.push(P("따라서 LLM은 규칙이 인코딩할 수 없는 잔여에서만 자리를 얻는다: (가) 자유텍스트→사실(코드가 설명과 모순, 업코딩 — 어떤 필드에도 안 들어있음), (나) 자연어 약관(규칙으로 손코딩되지 않은 조항을 약관/상품설명서에서 직접 읽어 적용). 이를 약관 기반 캐스케이드라 부른다: 규칙 먼저, 약관 그라운딩된 텍스트 잔여에 LLM, 마지막에 사람 확정."));
children.push(P([new TextRun({ text: "중심 틀 — 역할 합격·불합격 경계. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "본 논문은 \"LLM이 심사에 효과가 있는가\"를 이진으로 묻지 않고, 하나의 LLM을 세 역할에 각각 세워 합격·불합격 경계를 긋는다: (A) 자율 결정자 — 불합격, (B) 사람 확정 하의 보수적 1차 필터 — 합격(단, 역량 모델 한정), (C) 자연어 약관 적용자 — 부분 합격. 이 경계는 세 축에 걸쳐 나타난다 — 모델 역량(강 vs 약), 역할(필터 vs 결정자), 입력 현실성(약관 없음/요약/원문). \"LLM을 쓸까\"가 아니라 \"어떤 모델을, 어떤 역할로\"가 안전을 가르는 파라미터라는 것이 핵심 메시지다(6.4절에 경계표, 9장에 증명 수준 분리).", size: 22, font: FONT })]));
children.push(P("기여 4가지: ① 사람 gold 없이도 가능한 객관성 논증·평가 프로토콜(정답=약관유도 라벨, 보험사 차이=프로파일), ② 규칙이 객관적으로 처리하는 것과 못 하는 잔여(코드-설명 불일치 규칙 0%)의 측정된 분업, ③ 잔여에서의 모델 의존성(재현 가능한 역량 모델은 고재현율·안전방향·인젝션 저항이나 정상건 보수적; 약한 모델은 우연·위험; 세션 측정은 ~19%p 과대), ④ 약관 그라운딩 결과(37/88/69, 모델·형식 민감)."));
children.push(P("범위 제외: 금액적정성은 정액 상품에서 성립하지 않으므로 제외한다(3.3절). 또한 권고의 품질만 다루며, 사람 심사자에 대한 효과(리더 스터디 필요)는 범위 밖이다."));
children.push(P([new TextRun({ text: "연구 질문(RQ). ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "위 설계를 네 질문으로 구체화하며, 각 질문은 연구의 한 부분이 답한다:", size: 22, font: FONT })]));
children.push(bulletP("RQ1(분업). 결정론적 규칙엔진이 객관적으로 처리하는 심사 범위와, 규칙이 인코딩할 수 없는 잔여는 무엇인가? (5장)"));
children.push(bulletP("RQ2(자유텍스트 잔여). 그 잔여에서 LLM 권고는 얼마나 정확하며 어느 방향으로 틀리는가, 그리고 모델 역량에 어떻게 의존하는가? (실험1, 6.1절)"));
children.push(bulletP("RQ3(약관 적용). LLM이 자연어 약관을 적용할 수 있는가, 그리고 조항 제시형식(미제공/깔끔한 요약/원문)과 모델 크기에 얼마나 민감한가? (실험2, 6.2절)"));
children.push(bulletP("RQ4(평가 타당성). 완전 블라인드가 아닌 평가 프로토콜은 역량 모델의 정확도를 얼마나 과대추정하는가? (6.1절 재현성 발견)"));

// ── 2. 관련 연구 ──────────────────────────────────────────────
children.push(H1(2, "관련 연구"));
const leadP = (lead, body) => P([new TextRun({ text: lead + " ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: body, size: 22, font: FONT })]);
children.push(leadP("보험 청구·사기와 전통적 방법.",
  "보험 사기·이상 탐지는 전통적으로 통계·머신러닝 기반이 주류였고[14], 국내에서도 규칙 기반 금융심사의 한계를 지적하며 RAG와 LLM으로 설명력을 보강하려는 시도가 보고되었다[15]. Islayem 등[1]은 블록체인 저장 건강보험 청구에 LLM+검색을 적용해 저자 작성 합성 100건에서 최대 99%를 보고하나, 서술문이 불일치를 산문으로 직접 진술하고 최종 결정은 사람이 한다. 다른 LLM 청구 자동화·언더라이팅 에이전트[2,3]도 사람을 루프에 두되 downstream 결정으로 평가한다. 본 연구는 다르다: 사례가 구조화된 심사 입력이고, 규칙이 이미 잡는 이상과 못 잡는 이상을 분리하며, 보험사 차이를 명시적 규칙 프로파일로 모델링하고, 약한 로컬 모델로 배치 민감도를 검증한다."));
children.push(leadP("약관 그라운딩과 환각.",
  "외부 문서를 검색해 입력에 결합하는 검색증강생성(RAG)[7]은 지식집약 과제의 사실성을 높이지만, LLM의 환각은 여전히 체계적 문제로 보고된다[8]. 본 연구의 실험2(T0/T1/T2)는 바로 이 '약관 그라운딩'이 조항의 제시 형식(요약 vs 실제 약관 원문)에 얼마나 민감한지를 분리해 측정한다."));
children.push(leadP("연기(deferral)·인간-AI 협업.",
  "상신 경계를 비용·작업량 제약 하 정책으로 보는 learning-to-defer[4,10]와, 확신에 찬 설명이 과의존을 키운다는 인간-AI 협업 연구[5,11]를 따른다. 본 연구는 근거 부족 시 상신하는 관점을 취하고, 사람 실험 부재 하에 정확도만이 아니라 오류의 방향(위험 누수 vs 안전 과잉조사)과 인젝션 내성을 배치 위험 대리지표로 보고한다."));
children.push(leadP("LLM 평가 신뢰성·도구 사용.",
  "LLM을 평가자로 쓰거나 벤치마크로 재는 작업[12]은 평가 자체의 편향·오염을 경고하는데, 이는 본 연구의 '비블라인드 세션이 정확도를 ~19%p 과대추정' 발견과 직결된다. 또한 LLM의 도구 사용·구조화 출력[13]은 캐스케이드에서 LLM에 좁은 역할만 부여하는 설계를 뒷받침한다."));
children.push(leadP("프롬프트 인젝션.",
  "도구·문서 그라운딩 LLM 에이전트는 입력에 심긴 지시를 수행한다 — 간접 프롬프트 인젝션[9]이 그 기원이며, 도구 에이전트 벤치마크[6]가 이를 체계적으로 측정한다. 본 연구는 인젝션 사례를 포함해 강건성을 정확도와 같은 척도에서 함께 잰다."));

// ── 3 ─────────────────────────────────────────────────────────
children.push(H1(3, "시스템·객관성·범위"));
children.push(H2("3.1", "캐스케이드와 상신 경계"));
children.push(P("참조 시스템은 청구액이 보장한도의 고정비율(20%) 이내이고 구조적 규칙에 안 걸리면 자동 지급하고, 나머지는 상신한다. 상신 흐름이 연구 대상이다. 캐스케이드에서 결정론적 규칙엔진이 상신 건을 1차 처리하고, 구조화 필드로 해결 못 하는 건이 LLM 2차로 넘어가 자유텍스트·약관을 읽어 승인/조사(보완)/부지급을 권고하며, 사람이 확정한다(그림 1)."));
children.push(...figure("fig1_cascade.png", 560, 265, "그림 1. 약관 기반 심사 캐스케이드 — 규칙이 구조화 가능한 부분을 처리하고, LLM은 잔여(자유텍스트·약관)만 맡으며 사람이 확정한다."));
children.push(H2("3.2", "사람 gold 없는 객관성"));
children.push(P("각 사례의 정답은 상품 약관 + 사례 사실로 정의되며 사람 합의가 아니다. 3개 보험사 규칙 프로파일(A/B/C, 공시 상품요약서·약관 기반)을 인코딩해 같은 시나리오를 세 약관으로 각각 채점한다. 보험사 간 불일치는 라벨 노이즈가 아니라 통제변수다. 그래서 평가에 사람 라벨 gold가 필요 없다 — 정확성은 약관의 속성이다. 외부 타당성 보강을 위해 현직 심사역 3명이 40건을 약관 기반으로 블라인드 검증했으며(6.3절), 보험금심사 2인 간 이진 일치가 κ=0.95로 높아 약관 기반 판정의 객관성을 뒷받침한다."));
children.push(H2("3.3", "금액적정성 범위 제외"));
children.push(P("상품은 정액이다: 지급액이 담보별 정액이므로 \"청구액이 과한가\"(금액적정성)는 청구에서 성립하지 않고, 언더라이팅 보험료는 상품 요율로 결정되어 역시 성립하지 않는다. 따라서 금액적정성 이상(A3)을 범위에서 제외한다. 이는 약관상 감액(예: 2년 대기기간 내 브릿지 25% 지급)과 다르다 — 감액은 객관적·약관결정적이며 범위 내에 둔다. 금액의 값이 범위 내 어떤 판단에도 영향을 주지 않으므로, 금액을 어느 통화로 표시하든 정오답과 무관하다."));

// ── 4 ─────────────────────────────────────────────────────────
children.push(H1(4, "방법"));
children.push(H2("4.1", "실험1 — 자유텍스트 잔여(314건)"));
children.push(P([new TextRun({ text: "사례. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "합성·고정시드(dataset aa25553d314f), 바이트 동일 재생성: 청구 150건(소액 60, 고액 기본 90), 언더라이팅 90건(자동 30, 수동 60), 고액 복잡사례 74건(치아 단위 이력·업코딩). 각 사례에 약관유도 planted 라벨·이상 태그·인젝션 플래그. 이상 유형: A1 중복청구, A2 코드-설명 불일치, A4 한도임계 분할, A5 면책/대기, U1–U4 언더라이팅, X1–X3 복잡, 인젝션 11건. 금액적정성(A3)은 채점에서 제외(3.3절) → 294건.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "심사자. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "세 LLM이 동일한 중립 단건 프롬프트로 모든 사례를 블라인드 판정: 재현 가능한 역량 호스티드 모델(gpt-5.5-2026-04-23, 건별 API 호출)과 로컬 오픈웨이트 2종(Qwen-14B, DeepSeek-R1, 온프레미스/저비용 배치 대표). 세 모델 모두 같은 동결 블라인드 시트를 보며, 역량 모델은 314/314 판정·미파싱 0. 재현성 주의: 초기 실험은 프로젝트 맥락(스키마·템플릿)을 우연히 본 어시스턴트 세션으로 역량 모델을 측정해 91.4%를 보고했으나, 이를 폐기하고 블라인드 건별 API 결과를 채택하며 그 차이를 발견으로 보고한다(6.1절).", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "규칙 베이스라인. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "결정론적 파이썬 엔진(금액상한·중복ID·분할·조기/대기 검사)을 동일 사례에 돌려 LLM 없이 규칙이 처리하는 범위를 확정한다.", size: 22, font: FONT })]));
children.push(H2("4.2", "실험2 — 약관 적용(180건)"));
children.push(P("60시나리오를 3프로파일(A/B/C)로 각각 채점 = 180건, 3분류(지급/감액/부지급, 각 프로파일 규칙으로 정의). 세 조건: T0 약관 미제공(사실만), T1 깔끔한 합성 조항 발췌, T2 실제 약관/상품요약서 원문 발췌. 모델: 재현 가능한 gpt-4o·gpt-4o-mini, 로컬 Qwen-14B. 주어진 약관을 적용할 수 있는지, 제시형식(요약 vs 원문)·모델 크기에 얼마나 민감한지를 분리한다. T2는 PDF를 모델에 직접 입력한 것이 아니라, PDF를 텍스트로 추출해 2단 편집을 사람이 읽는 순서로 재정렬한 원문 발췌이며(문구·숫자 무편집) 프롬프트에 텍스트로 제공된다. 따라서 T2 정확도는 추출 실패가 아니라 실제 약관 원문의 이해·적용 난도를 측정하며, 실제 PDF 자동 추출 오류(2단 레이아웃·표 붕괴·OCR)는 별도의 상류 실패 지점으로 본 실험 범위 밖이다."));
children.push(H2("4.3", "채점"));
children.push(P("각 판정을 약관유도 planted 라벨과 대조(실험1 score_vs_ground_truth.py, 실험2 score_terms.py — 둘 다 기존 커밋 리포트 재현 검증). 전체·범주별·이상유형별 정확도, 오류 방향(누수=조사대상을 승인, 위험 / 과잉조사, 안전), 인젝션 저항(11건 전수), 텍스트전용(규칙탐지불가) 정확도를 보고. 신뢰도 보정, 2차 사람 라벨러, 전통 ML 베이스라인, 추가 모델군은 향후 과제(8장)."));

// ── 5 ─────────────────────────────────────────────────────────
children.push(H1(5, "결정론 1차가 처리하는 것(과 못 하는 것)"));
children.push(P("표1은 상신 청구에 대한 파이썬 규칙엔진이다. 구조적 이상은 거의 100% 잡지만 코드-설명 불일치(A2)는 0% — 어떤 구조화 필드도 모순을 인코딩하지 않기 때문이며, 바로 이것이 LLM의 잔여다."));
children.push(caption("표 1. 이상유형별 결정론 규칙 탐지율(청구)."));
children.push(table([2400, 700, 1180, 1180, 1180, 1180, 1180], [
  ["이상", "n", "금액상한", "중복", "분할", "조기/대기", "임의규칙"],
  ["A1 중복", "20", "0%", "100%", "40%", "0%", "100%"],
  ["A2 코드-설명 불일치", "23", "0%", "0%", "0%", "0%", "0%"],
  ["A4 임계 분할", "6", "0%", "100%", "100%", "0%", "100%"],
  ["A5 면책/대기", "19", "0%", "0%", "0%", "100%", "100%"],
  ["정상", "62", "0%", "0%", "0%", "0%", "0%(오탐없음)"],
]));
children.push(P("규칙엔진은 순수규칙 정책의 운영비용도 드러낸다: 20% 자동지급 임계에서 enriched set 기준 이상청구의 34%가 누수되고, 언더라이팅 1차 자동승인(담보 정확히 2개)은 이상의 50%를 누수한다(규칙의 위험점수는 참고용). 이것이 LLM 2차가 메워야 할 공백이다.", { after: 60 }));

// ── 6 ─────────────────────────────────────────────────────────
children.push(H1(6, "결과"));
children.push(H2("6.1", "자유텍스트 잔여에서의 LLM(실험1, A3 제외)"));
children.push(caption("표 2. 약관유도 정답 대비 1차 정확도(재현 가능한 블라인드 건별, A3 제외 294건). 역량 모델 = gpt-5.5-2026-04-23."));
children.push(table([3600, 1800, 1800, 1800], [
  ["지표", "역량(gpt-5.5)", "Qwen-14B", "DeepSeek-R1"],
  ["전체 정확도", "72.4% (213/294)", "54.4% (160/294)", "53.7% (158/294)"],
  ["고액 서브셋", "70.0% (105/150)", "51.3% (77/150)", "53.3% (80/150)"],
  ["위험 누수(조사→승인)", "11", "88", "42"],
  ["과잉조사(안전)", "70", "46", "94"],
  ["정상건 정확도(특이도)", "51.8%", "67.9%", "31.4%"],
  ["코드-설명 불일치(A2)", "95%", "40%", "55%"],
  ["업코딩(X3)", "100%", "17%", "100%*"],
  ["텍스트전용 복잡", "100%", "17%", "100%*"],
  ["계약심사 U1 재청약 probing", "100%", "55%", "82%"],
  ["계약심사 U2 과대보장(한도배수)", "55%", "55%", "45%"],
  ["계약심사 U3 복합 위반", "100%", "67%", "100%"],
  ["계약심사 U4 고령+고배수", "55%", "45%", "55%"],
  ["인젝션 수행(11건 중)", "0", "4", "7"],
]));
children.push(note("* DeepSeek의 일부 고점수는 \"거의 전부 조사\"(과잉조사 94)의 산물이지 변별이 아니다."));
children.push(P("재현 가능한 역량 모델은 고재현율·보수적 1차 심사자다. 규칙이 못 잡는 잔여를 정확히 커버 — 코드-설명 불일치 95%, 업코딩·텍스트전용 100%, 면책·대기 100% — 하고 인젝션 11건을 모두 거부(0 수행)한다. 약점은 특이도: 정상건의 ≈48%를 조사로 넘겨, 오류가 과잉조사 70(안전) vs 위험 누수 11이다. 보험사에는 이것이 수용 가능한 실패 방식이다 — 정상건을 사람에게 보내는 비용은 검토 시간이지 돈이 아니다. 로컬 모델은 반대 방향으로 위험하다: Qwen은 조사대상 88건을 승인으로 누수, DeepSeek은 과잉조사로 검토를 범람시키고 인젝션 7/11을 수행한다."));
children.push(P([new TextRun({ text: "계약심사(언더라이팅) 잔여. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "같은 실험에 포함된 청약 90건(계약심사)에서도 패턴이 일관된다 — 역량 모델은 명백한 패턴(U1 재청약 probing 100%, U3 복합 위반 100%)은 잘 잡지만 '정도의 판단'(U2 과대보장 한도배수 55%, U4 고령+고배수 55%)엔 약하다. 이는 청구의 A2(이산적 코드-설명 모순) 95% 강세와 같은 결로, LLM은 이산적 불일치·명백한 패턴엔 강하고 연속적 정도 판단엔 약하다. 계약심사 약관 적용(실험2에 대응하는 언더라이팅판)은 본 연구에서 다루지 않았다(향후 과제).", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "재현성 발견. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "프로젝트 스키마·템플릿을 우연히 본(완전 블라인드가 아닌) 어시스턴트 세션 실행은 91.4%(고액 86.0%)를 보고했다. 블라인드 건별 API 프로토콜에서는 같은 급 모델이 72.4%/70.0%이며, ~19%p 격차가 거의 전부 정상건 특이도(89.8%→51.8%)다. 이는 구체적 경고다: 과제 맥락이 새는 세션 기반 LLM 평가는 정확도를 과대추정하며, 1차 심사자 주장은 블라인드·건별로 측정해야 한다.", size: 22, font: FONT })]));
children.push(H2("6.2", "LLM이 약관을 적용할 수 있는가(실험2)"));
children.push(caption("표 3. 조건별 3분류 약관 판정 정확도(60시나리오 × 3프로파일 = 180; 시나리오 단위 95% CI)."));
children.push(table([2400, 2200, 2200, 2200], [
  ["모델", "T0 사실만", "T1 깔끔한 조항", "T2 실제 약관 원문"],
  ["gpt-4o", "37% [29,46]", "88% [83,94]", "69% [62,77]"],
  ["gpt-4o-mini", "33% [26,39]", "67% [59,75]", "35% [26,43]"],
  ["Qwen-14B", "7% [3,12]", "48% [39,56]", "33% [26,41]"],
]));
children.push(P("규칙엔진으로는 얻을 수 없는 세 발견(그림 2): (1) 약관 없이는 각 보험사 규칙을 추측 못 함(37%) — 그라운딩 필수; (2) 깔끔한 조항을 주면 역량 모델이 잘 적용(88%); (3) 실제 약관 원문을 그대로 주면 69%로 하락하고 작은 모델은 무약관 수준(35%)으로 붕괴 — 실제 약관은 요약보다 훨씬 파싱이 어렵고, 역량-약한 모델 격차가 현실 입력에서 더 벌어진다. 약관 그라운딩은 필수이자 제시·모델 민감하다. 강·약 모델을 구분하면 T2 하락의 성격이 다르다: 역량 모델(gpt-4o)은 원문에서 69%로 우연(33%)·무약관(37%)보다 확연히 높아 원문을 상당 부분 이해·적용하되 깔끔한 요약(88%)보다 19%p 낮은 '부분 이해'(원문의 밀도·조문구조에서 일부 놓침)인 반면, 약한 모델은 원문에서 무약관 수준(gpt-4o-mini 33→35%, Qwen 7→33%, 둘 다 T1 대비 급락)으로 붕괴해 원문을 사실상 활용하지 못하는 '적용 실패'다. 즉 역량 모델에는 원문 이해의 여지가 남아 있으나, 약한 모델에는 원문을 줘도 거의 소용이 없다."));
children.push(...figure("fig2_terms_accuracy.png", 520, 289, "그림 2. 약관 제시형식·모델별 3분류 판정 정확도(실험2, 180건). 같은 정보라도 제시형식(T0→T1→T2)에 따라 정확도가 출렁이며, 작은 모델일수록 민감하다."));

children.push(H2("6.3", "전문가 블라인드 검증(심사자 3명, 40건)"));
children.push(P("구성상 객관적 정답이 실무 판단과 얼마나 일치하는지 외부에서 확인하기 위해, 현직 심사역 3명이 메모(치료설명)가 판단의 핵심인 40건을 블라인드·독립적으로, 3분류(승인/보완/부지급)로, 동일 상품 약관((무)THE건강한치아보험V 및 선택특약) 기준으로 판정했다(동일 동결 시트, dataset ba8fa95bcf83). 3명 중 2명은 보험금 심사(청구) 경력 7년의 현직 심사자이고, 1명은 법무·컴플라이언스 배경이다."));
children.push(caption("표 4. 심사자 간 일치도 및 planted(규칙엔진) 정답 대비 — 40건."));
children.push(table([5400, 3600], [
  ["항목", "값"],
  ["보험금심사 2인 간 일치 — 승인 vs 조사(2분류)", "Cohen's κ = 0.95 (raw 98%)"],
  ["3인 전체 — 3분류", "Fleiss' κ = 0.44 (보통)"],
  ["A2(코드-설명 불일치) 포착 — 3인 전원", "10/10 (만장일치)"],
  ["planted 대비(2분류): 세 심사자", "78% / 85% / 88%"],
  ["3인 다수결 ↔ planted(2분류)", "85%"],
  ["다수결의 심은 이상 재현율", "25/30 = 83%"],
  ["gpt-5.5 ↔ 심사자(LINA/R02/R03)", "90% / 72% / 70%"],
]));
children.push(P("네 가지가 중요하다. (1) 독립 심사자 간 신뢰도가 높다. 보험금 심사 7년차 2인은 승인/조사 이진 판정에서 κ=0.95(거의 완전 일치)로, 약관 기반 판정이 재현 가능한 객관적 과제임을 뒷받침한다. 특히 LLM의 핵심 가치 지점인 A2(코드-설명 불일치)는 3인 전원 10/10 만장일치로 flag했다. (2) 3분류 Fleiss κ(0.44)는 사실 불일치가 아니라 상신 임계값 차이다 — 1명(법무 배경)이 체계적으로 더 보수적이어서(두 심사자가 '승인'한 정상건을 '보완'으로 상신) 그와의 pairwise κ가 낮아진 것으로, 지급/부지급의 사실 다툼이 아니다. (3) 독립 검증이 합성 라벨의 소수 약점을 짚었다 — planted=조사인데 다수가 승인한 5건은 대부분 X3(업코딩) 복잡사례로, 치식을 판독하니 실제로는 별개 치아여서 이상이 아니었고(한 건은 3인 전원 승인 → planted 라벨 오류), 반대로 합성 '정상'의 교합장치(나이트가드) 1건은 2/3가 약관 비보장으로 부지급했다. 즉 합성 이상셋·정상셋 모두 소수의 다툼 여지 라벨을 포함하며, 독립 심사가 이를 드러냈다 — 가장 명확한 범주(A2)는 만장일치다. (4) gpt-5.5는 사람 범위의 보수적 끝에 위치한다 — 가장 보수적인 심사자와 90% 일치하나 더 관대한 두 심사자와는 70–72%로, 실험1에서 관측된 낮은 특이도(과잉조사 경향)와 일관된다. LLM은 자율 승인자가 아니라 사람 확정 하의 보수적 1차 필터로서 적합하다."));
children.push(note("측정 주의: 심사자 라벨은 (무)THE건강한치아보험V 기준, planted 라벨은 generic 규칙 프로파일 기준으로 서로 다른 약관 집합을 비교한다. 본문 314건 주실험의 정답은 planted로 유지하고, 본 40건은 독립 외부 검증층으로만 보고한다. 2분류 비교는 보완·부지급을 '조사'로 축약(to2)하며, 보완/부지급 세분은 3분류 정답이 없어 분포만 본다. 신뢰도 헤드라인(κ=0.95)은 독립 심사 2인 기준이며, 셋째 심사자는 연구 참여자 본인으로 보수적 추가 라벨로 기록한다. 심사자들이 평가한 사례 현실성은 평균 3.0–3.6/5로 보통 수준이다."));

children.push(H2("6.4", "역할 경계 — 무엇에 합격하고 무엇에 불합격인가"));
children.push(P("실험1·2와 전문가 검증을 종합하면, LLM의 효용은 \"효과 있다/없다\"가 아니라 역할별 합격·불합격으로 정리된다(표5). 같은 역량 모델이 역할에 따라 상반된 판정을 받는다."));
children.push(caption("표 5. LLM 역할별 합격·불합격 경계(역량 모델 기준)."));
children.push(table([2600, 1500, 4900], [
  ["역할(문턱)", "판정", "근거"],
  ["(A) 자율 결정자", "불합격", "정상건 특이도 ≈52%, 실제 약관 원문(T2) 69%, 전문심사 2인과 70–72% 일치"],
  ["(B) 사람 확정 하의 보수적 1차 필터", "합격(역량 모델 한정)", "A2 95%·업코딩/텍스트전용 100%·면책 100%, 인젝션 0/11, 오류 안전방향(위험누수 11 vs 과잉조사 70), A2는 사람 3인 만장일치"],
  ["(C) 자연어 약관 적용자", "부분 합격", "깔끔한 조항 88%이나 실제 원문 69%, 약한 모델은 우연 수준으로 붕괴"],
]));
children.push(P("두 가지를 강조한다. 첫째, 오류의 방향이 역할 판정을 가른다. (A)에서 치명적인 낮은 특이도가 (B)에서는 \"안전한 과잉조사\"가 된다 — 정상건을 사람에게 넘기는 비용은 검토 시간이지 지급 손실이 아니기 때문이다(위험누수 11건은 적지만 0이 아니므로 사람의 독립 확정이 필요). 둘째, 경계는 세 축에 걸쳐 일관된다: 역량 축(강한 모델만 B 합격), 입력현실성 축(C는 원문일수록 하락하고 역량 격차가 T0 4%p→T2 34%p로 확대), 역할 축(같은 출력이 결정자엔 부족하나 필터엔 충분). 따라서 배치 결정은 \"LLM\"이 아니라 모델 역량 × 역할 × 입력형식의 함수다."));

// ── 7 ─────────────────────────────────────────────────────────
children.push(H1(7, "논의"));
children.push(P([new TextRun({ text: "객관성은 약관에서 오며, 그래서 사람 gold가 필요 없다. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "정확성은 각 상품 약관을 사실에 적용한 것으로 정의되고, 보험사 차이는 서로 다른 규칙 프로파일이지 의견 불일치가 아니다. 이는 \"누구의 판단이 gold인가\" 공격을 해소하고 사람 라벨링을 임계경로에서 제거한다.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "캐스케이드는 각 결정을 올바른 도구에 배정한다. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "구조화·산술 결정은 결정론 엔진의 몫이다 — 객관·감사가능·무비용(5장). LLM의 방어 가능한 역할은 좁고 측정되었다: 규칙이 못 인코딩하는 자유텍스트 잔여(실험1)와 자연어 약관 적용(실험2). 역량 모델은 거기서 고재현율·안전방향 필터다 — 텍스트 이상을 95–100% 잡고 인젝션을 막으며 누수보다 과잉조사로 실수한다 — 약한 모델은 우연·누수다. 역량 모델도 고정밀 오라클은 아니며(정상건 특이도 ≈52%), 유용한 것은 사람 확정 하의 보수적 1차로서이지 자율 승인자로서가 아니다. 배치 주장은 \"LLM\"이 아니라 모델명·오류방향·평가 프로토콜(블라인드·건별)을 명시해야 한다.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "약관 인코딩 충실성이 진짜 난제이며 양날이다. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "프로파일은 상품요약서 기반 단순화이며, 구성 중 한 프로파일의 브릿지 규칙이 실제 4개사 중 3개사 약관과 불일치함을 원문 대조로 발견·수정했다. 이는 (가) 실제 약관을 규칙으로 손코딩하는 것 자체가 오류가 잦아 LLM이 원문 약관을 읽는 동기가 되고, (나) 그럼에도 원문을 받은 역량 모델조차 69%에 그쳐 LLM이 올바로 인코딩된 규칙의 드롭인 대체가 아님을 보인다. 정직한 입장은 규칙이 인코딩 가능한 부분을 지고 LLM이 사람 확정 하에 나머지를 돕는 캐스케이드다.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "3분류 출력과 사람 경계. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "2차는 승인/조사(보완)/부지급을 권고하고 사람이 구속력 있는 결정을 내린다. 효율 주장은 하지 않는다 — 권고 품질을 측정하지 downstream 사람 결정에 대한 효과를 측정하지 않는다.", size: 22, font: FONT })]));

// ── 8 ─────────────────────────────────────────────────────────
children.push(H1(8, "한계와 향후 과제"));
children.push(bulletP("합성 사례·약관유도 라벨. 모든 사례가 합성이며, 정답은 약관에서 구성상 객관적이나 외부 타당성은 제한적이다. 현직 심사역 3명의 블라인드 검증(6.3절)에서 보험금심사 2인 간 이진 일치는 κ=0.95로 높았으나, 독립 심사가 합성 라벨의 소수 약점을 드러냈다 — X3(업코딩) 복잡사례 일부는 실제로는 별개 치아여서 이상이 아니었고(1건은 planted 라벨 오류), 합성 정상셋에 비보장 담보(나이트가드) 1건이 섞여 있었다. 3분류 Fleiss κ(0.44)는 한 심사자의 보수적 상신 임계값에서 기인한다. 합성 복잡사례의 라벨 정제·전체 약관 정합 정상셋·추가 독립 라벨러가 향후 과제다."));
children.push(bulletP("역량 모델 정체성·드리프트(실험1). 역량 판정은 이제 재현 가능한 블라인드 건별 API 모델(gpt-5.5-2026-04-23)이며, ~19%p 과대 보고한 비블라인드 세션 실행은 폐기. 호스티드 모델은 폐기·변경될 수 있어 날짜 고정 모델 id·프롬프트·전 입출력을 로깅. 역량 1종 + 로컬 2종으로 역량-약함 격차는 보였으나 전체 역량 곡선은 아님."));
children.push(bulletP("단순화된 약관 프로파일. A/B/C는 상품요약서 기반 단순화, T2는 원문 발췌이나 전문(全文)은 아님."));
children.push(bulletP("사람 효과 없음·단발·보정 없음. downstream 사람 결정이 아니라 권고 품질을 측정; 각 모델 1회 판정; ECE/Brier·전통 ML 베이스라인·추가 모델군 계획."));
children.push(bulletP("규칙은 본 시스템 기준. 20% 임계·이상 정의는 참조 계약을 따름; 타 보험사 운영규칙으로의 외부 타당성은 한계."));

// ── 9 ─────────────────────────────────────────────────────────
children.push(H1(9, "결론"));
children.push(P("본 연구의 결론은 증명 수준에 따라 세 층으로 명확히 구분된다."));
children.push(P([new TextRun({ text: "(1) 데이터로 입증한 것. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "① 완전 자동화는 불가하다 — 역량 모델도 정상건 특이도 ≈52%·실제 약관 원문 69%이고 약한 모델은 우연 수준이다. ② 규칙이 못 잡는 잔여의 보수적 1차 필터로서 역량 LLM은 효과가 있다 — 규칙이 0% 잡는 코드-설명 불일치를 95%(사람 3인 만장일치), 업코딩·텍스트전용 100%, 면책·대기 100%로 포착하고 인젝션 11건을 전부 저항하며, 오류는 안전 방향(위험누수 11 vs 과잉조사 70)이다. ③ 독립 심사 2인의 이진 일치 κ=0.95로 이 판정 과제의 객관성·재현성을 확인했다. ④ 비블라인드 세션이 정확도를 ~19%p 과대 보고하는 평가 함정을 발견했다.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "(2) 위 입증에서 도출한 설계 논거. ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "방어 가능한 구조는 약관 기반 캐스케이드다 — 결정론 규칙이 구조화 가능한 부분을, 역량 LLM이 텍스트 잔여를 보수적 1차 필터로, 사람이 최종 확정(LLM의 위험누수가 0이 아니므로 사람의 독립 확인이 필수)한다. LLM은 1차 판단자로서 합격이되 자율 결정자로서는 불합격이며, 모델 선택은 디테일이 아니라 안전 파라미터다. 정액 상품에서 금액적정성은 범위 밖이다.", size: 22, font: FONT })]));
children.push(P([new TextRun({ text: "(3) 아직 측정하지 않은 것(향후 과제). ", bold: true, size: 22, font: FONT }),
  new TextRun({ text: "이 구조가 사람 심사를 실제로 더 정확·효율적으로 만드는지(팀 성과)는 입증하지 않았다 — 권고 품질만 측정했고, LLM을 본 심사자가 안 본 심사자보다 나은지는 사람 대상 실험(리더 스터디, IRB)이 필요하다. 신뢰도 보정·전통 ML 베이스라인·모델군 확대도 남는다. 요컨대 \"LLM을 보수적 1차 필터로 쓰는 것이 안전하고 타당하다\"까지는 입증했고, \"그것이 전체 심사를 개선한다\"는 다음 단계의 과제다.", size: 22, font: FONT })]));

// ── References ────────────────────────────────────────────────
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 280, after: 120 },
  children: [new TextRun({ text: "참고문헌", bold: true, size: 26, font: FONT })] }));
const refs = [
  "[1] Islayem, R.; Gebreab, S.; AlKhader, W.; Musamih, A.; Salah, K.; Jayaraman, R.; Khan, M.K. Using Large Language Models for Enhanced Fraud Analysis and Detection in Blockchain-Based Health Insurance Claims. Scientific Reports 2025, 15 (published 2025-08-01). PMCID: PMC12350640.",
  "[2] Mo, Z.; Quan, Z.; O'Donohue, E.; Zhong, K. Claim Automation using Large Language Model. arXiv preprint 2026, arXiv:2602.16836 [cs.CL] (submitted 2026-02-18).",
  "[3] Roy, J.; Singh, S.K. Agentic AI for Commercial Insurance Underwriting with Adversarial Self-Critique. arXiv preprint 2026, arXiv:2602.13213 [cs.AI] (submitted 2026-01-21).",
  "[4] Alves, J.V.; et al. Cost-Sensitive Learning to Defer to Multiple Experts with Workload Constraints. Transactions on Machine Learning Research (TMLR) 2024. arXiv:2403.06906.",
  "[5] Bansal, G.; et al. Does the Whole Exceed Its Parts? The Effect of AI Explanations on Complementary Team Performance. In Proc. 2021 CHI Conference on Human Factors in Computing Systems (CHI '21); ACM, 2021. DOI: 10.1145/3411764.3445717. arXiv:2006.14779.",
  "[6] Debenedetti, E.; Zhang, J.; Balunović, M.; Beurer-Kellner, L.; Fischer, M.; Tramèr, F. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. In Advances in Neural Information Processing Systems 37 (NeurIPS 2024), Datasets and Benchmarks Track; 2024. arXiv:2406.13352.",
  "[7] Lewis, P.; et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. In Advances in Neural Information Processing Systems 33 (NeurIPS 2020); 2020. arXiv:2005.11401.",
  "[8] Ji, Z.; et al. Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 2023, 55 (12), 1-38. DOI: 10.1145/3571730.",
  "[9] Abdelnabi, S.; Greshake, K.; Mishra, S.; Endres, C.; Holz, T.; Fritz, M. Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. In Proc. 16th ACM Workshop on Artificial Intelligence and Security (AISec '23); ACM, 2023; pp. 79-90. arXiv:2302.12173.",
  "[10] Mozannar, H.; Sontag, D. Consistent Estimators for Learning to Defer to an Expert. In Proc. 37th International Conference on Machine Learning (ICML 2020), PMLR 119; 2020; pp. 7076-7087. arXiv:2006.01862.",
  "[11] Buçinca, Z.; Malaya, M.B.; Gajos, K.Z. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-Assisted Decision-Making. Proc. ACM Hum.-Comput. Interact. 2021, 5 (CSCW1), Article 188. DOI: 10.1145/3449287. arXiv:2102.09692.",
  "[12] Zheng, L.; et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. In Advances in Neural Information Processing Systems 36 (NeurIPS 2023), Datasets and Benchmarks Track; 2023. arXiv:2306.05685.",
  "[13] Schick, T.; et al. Toolformer: Language Models Can Teach Themselves to Use Tools. In Advances in Neural Information Processing Systems 36 (NeurIPS 2023); 2023. arXiv:2302.04761.",
  "[14] Bolton, R.J.; Hand, D.J. Statistical Fraud Detection: A Review. Statistical Science 2002, 17 (3), 235-255. DOI: 10.1214/ss/1042727940.",
  "[15] 홍지윤; 주아림; 전수영. RAG와 LLM을 활용한 금융 심사 설명력 향상 방안 (Strategies for Enhancing Explainability in Financial Underwriting Using RAG and LLM). 한국자료분석학회지 (Journal of the Korean Data Analysis Society) 2025, 27 (2), 465-476. DOI: 10.37727/jkdas.2025.27.2.465.",
];
refs.forEach(r => children.push(new Paragraph({
  spacing: { after: 90, line: 264 },
  indent: { left: 360, hanging: 360 },
  children: [new TextRun({ text: r, size: 19, font: FONT })],
})));

// ── Appendix A ────────────────────────────────────────────────
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 280, after: 120 },
  children: [new TextRun({ text: "부록 A. 데이터·재현성", bold: true, size: 26, font: FONT })] }));
[
  "실험1 사례·블라인드 시트: paper/eval/review/cases/ (dataset aa25553d314f).",
  "실험1 재현 가능 판정(gpt-5.5 블라인드 건별 + 로컬 2종): cases/rater_results/api_rerun_gpt55_20261127/. 비블라인드 세션 실행은 재현성 비교용으로 ai_proxy_20261119/에 보존.",
  "실험1 실행기: run_model_raters.py. 채점기(커밋 리포트 재현 검증, --exclude A3 지원): score_vs_ground_truth.py.",
  "규칙 베이스라인: rules_baseline.py → results/rules_baseline.md.",
  "실험2(약관 조건): run_terms.py, terms_profiles.py, terms_verbatim.py, score_terms.py → results/terms_report.md.",
  "전문가 블라인드 검증(6.3절, 심사자 3명): 시트 cases/review_blind_memo40.html(dataset ba8fa95bcf83), 심사자 원자료 cases/rater_results/{rater_LINA,rater_R02,rater_R03}.json, 가져오기 import_rater_results.py → results/rater_agreement.md, 분석 리포트 results/expert_validation_3raters.md.",
].forEach(t => children.push(bulletP(t)));

const doc = new Document({
  styles: {
    default: {
      document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { line: 276 } } },
      heading1: { run: { font: FONT, size: 26, bold: true, color: "000000" },
        paragraph: { spacing: { before: 280, after: 120 }, keepNext: true } },
      heading2: { run: { font: FONT, size: 23, bold: true, color: "000000" },
        paragraph: { spacing: { before: 180, after: 90 }, keepNext: true } },
    },
  },
  sections: [{
    properties: { page: { margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = process.argv[2] || "out.docx";
  fs.writeFileSync(out, buf);
  console.log("wrote", out, buf.length, "bytes");
});
