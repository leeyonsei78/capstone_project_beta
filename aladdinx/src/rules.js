// 내 보장 점검: 판정 규칙 (교육용 예시 기준, 의학·보험 근거로 검증한 값 아님)
'use strict';

const AREAS = ['cancer', 'cardio', 'lifestyle'];
const MAX = { cancer: 14, cardio: 17, lifestyle: 13 };

// 문항: 선택지별 점수, 점수를 더하는 영역
const QUESTIONS = {
  age:        { label: '나이대',      areas: ['cancer', 'cardio'],              options: { '20대': 0, '30대': 1, '40대': 2, '50대': 3, '60대 이상': 4 } },
  smoking:    { label: '흡연',        areas: ['cancer', 'cardio', 'lifestyle'], options: { '안 함': 0, '끊음': 1, '피움': 3 } },
  drinking:   { label: '음주',        areas: ['cancer', 'lifestyle'],           options: { '거의 안 함': 0, '주 1~2회': 1, '주 3회 이상': 2 } },
  exercise:   { label: '운동',        areas: ['cardio', 'lifestyle'],           options: { '주 3회 이상': 0, '주 1~2회': 1, '거의 안 함': 2 } },
  sleep:      { label: '수면',        areas: ['lifestyle'],                     options: { '7시간 이상': 0, '6시간': 1, '5시간 이하': 2 } },
  body:       { label: '체형',        areas: ['cancer', 'cardio', 'lifestyle'], options: { '보통': 0, '마른 편': 1, '조금 난 편': 1, '많이 난 편': 2 } },
  stress:     { label: '스트레스',    areas: ['cardio', 'lifestyle'],           options: { '적음': 0, '보통': 1, '많음': 2 } },
  famCancer:  { label: '가족력 암',   areas: ['cancer'],                        options: { '아니오': 0, '모름': 0, '예': 3 } },
  famStroke:  { label: '가족력 뇌혈관', areas: ['cardio'],                      options: { '아니오': 0, '모름': 0, '예': 2 } },
  famHeart:   { label: '가족력 심장', areas: ['cardio'],                        options: { '아니오': 0, '모름': 0, '예': 2 } },
};

function level(score) { return score <= 3 ? '낮음' : score <= 6 ? '보통' : '높음'; }

function healthRisk(answers) {
  const totals = { cancer: 0, cardio: 0, lifestyle: 0 };
  const factors = { cancer: [], cardio: [], lifestyle: [] };
  for (const [key, q] of Object.entries(QUESTIONS)) {
    const pts = q.options[answers[key]];
    if (pts === undefined) throw new Error(`답이 없거나 잘못됨: ${key}`);
    for (const a of q.areas) {
      totals[a] += pts;
      if (pts > 0) factors[a].push(`${q.label} +${pts}`);
    }
  }
  const sum = AREAS.reduce((s, a) => s + totals[a], 0);
  const maxSum = AREAS.reduce((s, a) => s + MAX[a], 0); // 44
  return {
    totals,
    levels: Object.fromEntries(AREAS.map(a => [a, level(totals[a])])),
    factors,
    gauge: Math.round((sum / maxSum) * 100),
  };
}

// 월 소득 구간 대표값(만 원)
const INCOME_REP = { '200만 미만': 150, '200~400만': 300, '400~600만': 500, '600만 이상': 700 };

function judge(amount, base) {
  if (amount === null || amount === undefined) return '증권에서 확인 필요';
  const r = amount / base;
  return r < 0.5 ? '부족' : r <= 1.5 ? '적정' : '과잉';
}

// coverage 금액은 만 원, 모르면 null. silson: true/false/null
function coverageCheck(risk, input) {
  const income = INCOME_REP[input.incomeBand];
  if (!income) throw new Error('소득 구간이 잘못됨');
  const hi = (a) => risk.levels[a] === '높음';
  const base = {
    death:  income * 12 * 2,
    cancer: 3000 * (hi('cancer') ? 1.2 : 1),
    stroke: 2000 * (hi('cardio') ? 1.2 : 1),
    heart:  2000 * (hi('cardio') ? 1.2 : 1),
  };
  const c = input.coverage;
  const result = {
    death:  { base: base.death,  amount: c.death,  verdict: judge(c.death, base.death) },
    cancer: { base: base.cancer, amount: c.cancer, verdict: judge(c.cancer, base.cancer) },
    stroke: { base: base.stroke, amount: c.stroke, verdict: judge(c.stroke, base.stroke) },
    heart:  { base: base.heart,  amount: c.heart,  verdict: judge(c.heart, base.heart) },
    silson: { verdict: c.silson === null ? '증권에서 확인 필요' : c.silson ? '적정' : '부족' },
    daily:  { verdict: '선택 사항' },
  };
  const ratio = input.premium / income;
  const premium = { ratio: Math.round(ratio * 1000) / 10,
    verdict: ratio <= 0.08 ? '적정' : ratio <= 0.12 ? '점검 권장' : '부담 큼' };
  return { result, premium };
}

module.exports = { QUESTIONS, healthRisk, coverageCheck, INCOME_REP };
