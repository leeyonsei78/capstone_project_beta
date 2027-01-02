'use strict';
const assert = require('assert');
const path = require('path');
const { healthRisk, coverageCheck } = require(path.join(__dirname, '..', 'src', 'rules.js'));
const profiles = require(path.join(__dirname, '..', 'data', 'profiles.json'));

for (const p of profiles) {
  const risk = healthRisk(p.answers);
  assert.strictEqual(risk.gauge, p.expected.gauge, `${p.name} gauge`);
  assert.deepStrictEqual(risk.levels, p.expected.levels, `${p.name} levels`);
  const { result, premium } = coverageCheck(risk, p.input);
  for (const [k, v] of Object.entries(p.expected.verdicts)) assert.strictEqual(result[k].verdict, v, `${p.name} ${k}`);
  assert.strictEqual(premium.verdict, p.expected.premium, `${p.name} premium`);
  console.log(`ok ${p.name}: gauge ${risk.gauge}, totals ${JSON.stringify(risk.totals)}, premium ${premium.ratio}%`);
}
console.log('all profiles match');
