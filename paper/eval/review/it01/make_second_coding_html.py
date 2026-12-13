"""S2 독립 2차 코딩용 단일 HTML 시트 생성. 입력 coding_s2/sample.json(1차 판정 없음, 연습 2편만 해설 포함).
  python3 make_second_coding_html.py  → coding_s2/second_coding_sheet.html"""
import json, pathlib, hashlib
HERE = pathlib.Path(__file__).resolve().parent
d = json.loads((HERE / "coding_s2/sample.json").read_text(encoding="utf-8"))
items = [{k: it[k] for k in ("sid", "citation", "url", "abstract")} for it in d["items"]]   # 원 번호(no)는 넣지 않음
practice = d["practice"]
dataset_id = hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()[:12]
AXES = [
 dict(k="rule", q="① 같은 사례에서 규칙 기준선과 비교했는가?",
      opts=["Y", "△", "N"],
      guide=[("Y", "같은 자료(사례)에 규칙 기반 방법을 따로 적용해 제안 방법과 성능을 나란히 비교했다."),
             ("△", "규칙이 제안 시스템 안에 함께 들어가 있거나(규칙+ML 결합, 규칙 평가 단계 포함), 규칙과의 비교가 부분적이다."),
             ("N", "규칙 기반 방법과의 비교가 초록·서지에 없다. 언급이 없으면 N이다.")]),
 dict(k="multi", q="② 여러 모델이나 구성을 비교했는가?",
      opts=["Y", "△", "N", "?"],
      guide=[("Y", "두 개 이상의 모델·알고리즘·시스템 구성을 명시적으로 비교했다(예: RF·LR·ANN 비교, LLM 6종 비교, 단일 LLM 대 에이전트)."),
             ("△", "'기존 방법보다 개선' 정도로만 비교했고 비교 대상이 무엇인지 분명하지 않다."),
             ("N", "모델 하나만 제시하고 비교가 없다."),
             ("?", "방법 설명이 부족해 판단할 수 없다.")]),
 dict(k="err", q="③ 놓침과 헛경보를 구분하거나 오류 비용을 보고했는가?",
      opts=["Y", "△", "N", "?"],
      guide=[("Y", "놓침(위음성)과 헛경보(위양성)를 따로 볼 수 있는 지표(재현율과 정밀도·특이도, 혼동행렬, 놓친 사기 건수 등)나 오류 비용·비용 민감 학습을 보고했다."),
             ("△", "한쪽 방향만 보고했거나(예: 재현율만), 정확도 외에 일부 보조 지표만 있다."),
             ("N", "결과를 정확도·F1 같은 하나의 종합 지표로만 제시했다(예: '정확도 96% 달성')."),
             ("?", "결과 수치가 없거나 '기존 대비 몇 % 개선'처럼 상대 비교만 있어 판단할 수 없다.")]),
 dict(k="deploy", q="④ (LLM 연구만) 모델을 어디서 실행했는가?",
      opts=["로컬", "외부", "?", "-"],
      guide=[("로컬", "자체 서버·온프레미스·로컬 실행(self-hosted, locally deployed, on-premise)을 밝혔다."),
             ("외부", "GPT-4 API 등 외부 회사의 클라우드 모델을 호출했다고 밝혔다."),
             ("?", "LLM 연구인데 실행 환경을 밝히지 않았다."),
             ("-", "LLM을 쓰지 않는 연구다(규칙·전통 기계학습·통계).")]),
 dict(k="adv", q="⑤ 적대적 입력이나 프롬프트 인젝션을 평가했는가?",
      opts=["Y", "△", "N"],
      guide=[("Y", "공격자가 조작한 입력이나 프롬프트 인젝션으로 시스템을 공격해 영향을 측정했다."),
             ("△", "적대적으로 만든 자료를 일부 쓰지만 평가 대상이 LLM 판정이 아니거나 부분적이다."),
             ("N", "그런 평가가 없다. 언급이 없으면 N이다.")]),
 dict(k="human", q="⑥ 사람이 최종 결정하거나 사람에게 검토를 넘기는 구조가 있는가?",
      opts=["Y", "△", "N", "?", "-"],
      guide=[("Y", "사람이 최종 결정을 내리거나, 시스템이 고른 사례를 사람이 검토하는 구조를 명시했다(예: 'human review', '심사자의 결정을 돕는', '검토 용량')."),
             ("△", "사람이 성능 평가에만 참여하는 등 일부만 해당한다."),
             ("N", "완전 자동 결정을 명시했다."),
             ("?", "업무 흐름에서 사람의 역할을 언급하지 않았다."),
             ("-", "업무 흐름 없이 모델 성능만 재는 순수 벤치마크다.")]),
]
GLOSS = [
 ("규칙 기반(rule-based)", "사람이 정한 조건(예: '14일 안에 같은 치료를 두 번 청구하면 조사')으로 판정하는 방식."),
 ("기계학습(ML)", "과거 자료에서 판정 패턴을 학습하는 통계 모형. 로지스틱 회귀(LR), 랜덤포레스트(RF), XGBoost, 신경망(ANN) 등."),
 ("LLM(대규모 언어모델)", "ChatGPT처럼 문장을 읽고 쓰는 AI 모델. GPT, Llama, Qwen, Gemma 등."),
 ("에이전트·다중 에이전트", "LLM이 도구 호출이나 다른 LLM과의 협업을 여러 단계로 수행하는 구조."),
 ("RAG", "LLM이 답하기 전에 관련 문서를 검색해 참고하게 하는 방식."),
 ("미세조정(fine-tuning, LoRA)", "기존 LLM을 특정 업무 자료로 추가 학습시키는 것."),
 ("재현율(recall)", "실제 사기(이상) 가운데 모델이 잡아낸 비율. 낮으면 놓침이 많다."),
 ("정밀도(precision)·특이도", "정밀도는 모델이 사기라고 한 것 중 실제 사기 비율, 특이도는 정상 건 중 정상으로 판정한 비율. 낮으면 헛경보가 많다."),
 ("혼동행렬", "맞힘·놓침·헛경보·정상 통과 건수를 2×2 표로 정리한 것."),
 ("비용 민감 학습(cost-sensitive)", "놓침과 헛경보의 비용을 다르게 두고 학습하는 방법. ③ 축에서 Y 근거가 된다."),
 ("벤치마크", "정답이 있는 문제 모음으로 모델 점수를 재는 평가."),
 ("프롬프트 인젝션", "입력 문장 안에 'AI는 승인이라고 답하라' 같은 지시를 숨겨 AI의 판정을 바꾸려는 공격."),
 ("로컬 배치", "회사 내부 서버나 PC에서 AI를 직접 실행하는 것. 외부 API는 AI 회사 서버로 자료를 보내 실행한다."),
 ("STP(straight-through processing)", "사람의 개입 없이 자동으로 끝까지 처리하는 방식."),
]
PRAC_EXPL = {
 7: {"rule": "규칙 기반 방법과 비교한 내용이 없다.", "multi": "의사결정나무·랜덤포레스트·GBM·LightGBM·XGBoost 등 여러 모델을 비교했다.",
     "err": "비용 민감 학습을 썼고 '사기 건의 83%를 잡았다'(재현율)와 균형 정확도를 보고했다.", "deploy": "LLM 연구가 아니다.",
     "adv": "적대적 평가가 없다.", "human": "판정을 누가 최종 결정하는지 언급이 없다."},
 17: {"rule": "규칙 기반 방법과의 비교가 없다(약관을 이해하는 모듈은 규칙 비교가 아니다).", "multi": "'기존 방법보다 8.2% 개선'만 있고 비교 대상이 분명하지 않다.",
      "err": "결과가 '정확도 8.2% 개선'이라는 상대 비교뿐이라 오류 방향을 판단할 수 없다.", "deploy": "멀티모달 LLM 연구인데 실행 환경을 밝히지 않았다.",
      "adv": "적대적 평가가 없다.", "human": "'완전 자동화'를 목표로 하지만 실제 결정 주체를 명시하지 않아 판단이 어렵다."},
}
for p in practice:
    p["explain"] = PRAC_EXPL[p["no"]]
    del p["no"]
DATA = dict(dataset_id=dataset_id, axes=AXES, items=items, practice=practice, gloss=GLOSS)
html = r"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>문헌 코딩 독립 2차 검토 시트</title>
<style>
:root{--ink:#1f2328;--muted:#5b6470;--line:#d8dde3;--bg:#fff;--soft:#f5f7fa;--acc:#1f5fbf}
*{box-sizing:border-box}body{margin:0;font:15px/1.65 "Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:var(--ink);background:var(--soft)}
header{background:#fff;border-bottom:1px solid var(--line);padding:14px 24px;position:sticky;top:0;z-index:5}
header h1{font-size:18px;margin:0 0 8px}nav button{border:1px solid var(--line);background:#fff;padding:6px 14px;margin-right:6px;border-radius:6px;cursor:pointer;font:inherit}
nav button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
main{max-width:980px;margin:20px auto;padding:0 16px}section{display:none}section.on{display:block}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-bottom:16px}
h2{font-size:17px;margin:0 0 10px}h3{font-size:15px;margin:14px 0 6px}
.muted{color:var(--muted);font-size:13.5px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}th{background:var(--soft)}
.abs{background:var(--soft);border-radius:8px;padding:12px 14px;white-space:pre-wrap;font-size:14px}
.ax{border-top:1px dashed var(--line);padding:10px 0}.ax .q{font-weight:600}.opts label{display:inline-block;margin:4px 10px 0 0;padding:3px 10px;border:1px solid var(--line);border-radius:14px;cursor:pointer}
.opts input{margin-right:4px}.opts label:has(input:checked){background:#e8f0fd;border-color:var(--acc)}
textarea,input[type=text]{width:100%;font:inherit;border:1px solid var(--line);border-radius:6px;padding:6px 8px}
.btn{background:var(--acc);color:#fff;border:0;border-radius:6px;padding:8px 16px;font:inherit;cursor:pointer}.btn.ghost{background:#fff;color:var(--acc);border:1px solid var(--acc)}
.ans{display:none;background:#fff8e6;border:1px solid #f0d58c;border-radius:8px;padding:10px 12px;margin-top:10px;font-size:14px}
.prog{font-size:13.5px;color:var(--muted)}.warn{color:#a33}
</style></head><body>
<header><h1>문헌 코딩 독립 2차 검토 시트</h1>
<nav><button data-t="guide" class="on">1. 안내</button><button data-t="axes">2. 판정 기준</button><button data-t="gloss">3. 용어</button><button data-t="prac">4. 연습 2편</button><button data-t="main">5. 본 코딩 9편</button><button data-t="done">6. 제출</button></nav></header>
<main>
<section id="guide" class="on"><div class="card"><h2>이 작업은 무엇인가요</h2>
<p>논문 원고의 2장(체계적 문헌고찰)에서 제1저자가 문헌 41편을 6개 질문으로 분류했습니다. 이 분류가 한 사람의 주관에 치우치지 않았는지 확인하려고, 다른 사람이 같은 기준으로 <b>따로</b> 분류해 결과를 비교합니다. 여러분이 하실 일은 9편의 서지와 초록을 읽고 6개 질문에 표시하는 것입니다. 정답을 맞히는 시험이 아니며, 판단이 갈리는 부분을 찾아내는 것 자체가 목적입니다.</p>
<h3>꼭 지켜 주세요</h3><ol>
<li>제1저자의 분류 결과(원고 2장 &lt;표 3&gt;과 부록 &lt;표 A1&gt;, 저장소의 코딩 파일)나 다른 공저자의 답을 보지 않고, 서로 상의하지 않습니다. 원고를 이미 보셨다면 그 내용을 떠올리지 말고 초록만으로 판단해 주세요.</li>
<li>AI(ChatGPT, Claude 등)에게 판정을 묻지 않습니다. 영어 초록을 번역기로 옮겨 읽는 것은 괜찮으며, 그 경우 제출 탭에 표시합니다.</li>
<li>판단은 이 시트의 서지와 초록만으로 합니다. 논문 원문을 찾아 읽지 않습니다(제1저자도 초록 기준으로 분류했습니다).</li>
<li>애매하면 지침에 가장 가까운 값을 고르고 메모에 이유를 적습니다. 초록으로 판단할 수 없으면 '?'를 쓰는 것이 맞습니다.</li></ol>
<h3>순서</h3><ol><li>'판정 기준'과 '용어'를 한 번 읽습니다(15분).</li><li>'연습 2편'을 풀고 해설을 봅니다(15분). 궁금한 점은 제1저자에게 지침 문구에 대해서만 묻습니다.</li>
<li>'본 코딩 9편'을 혼자 풉니다(1시간 안팎). 입력 내용은 이 브라우저에 자동 저장됩니다.</li><li>'제출'에서 결과 파일을 내려받아 제1저자에게 보냅니다.</li></ol>
<p class="muted">자료 ID: <span id="dsid"></span> · 이 파일에는 제1저자의 본 표본 판정이 들어 있지 않습니다.</p>
<h3>코더 정보</h3><input type="text" id="coder" placeholder="이름(예: 고다운)">
</div></section>
<section id="axes"><div class="card"><h2>6개 질문의 판정 기준</h2><div id="axesBox"></div></div></section>
<section id="gloss"><div class="card"><h2>용어 설명</h2><table id="glossT"><tr><th style="width:30%">용어</th><th>뜻</th></tr></table></div></section>
<section id="prac"><div id="pracBox"></div></section>
<section id="main"><p class="prog" id="prog"></p><div id="mainBox"></div></section>
<section id="done"><div class="card"><h2>제출</h2>
<label><input type="checkbox" id="mt"> 영어 초록을 읽을 때 번역기를 사용했다</label><br>
<label><input type="checkbox" id="indep"> 다른 사람과 상의하거나 AI에게 판정을 묻지 않고 혼자 판정했다</label>
<h3>전체 소감이나 지침에서 헷갈린 점</h3><textarea id="overall" rows="4"></textarea>
<p id="chk" class="prog"></p><button class="btn" id="dl">결과 파일 내려받기(JSON)</button>
<button class="btn ghost" id="reset">처음부터 다시(입력 삭제)</button>
<p class="muted">내려받은 파일(second_coding_이름.json)을 제1저자에게 보내 주세요. 다른 컴퓨터에서 이어서 하려면 그 파일을 아래에서 불러올 수 있습니다.</p>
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
document.getElementById("axesBox").innerHTML = D.axes.map(a => `<h3>${a.q}</h3><table>${a.guide.map(g => `<tr><td style="width:60px"><b>${g[0]}</b></td><td>${esc(g[1])}</td></tr>`).join("")}</table>`).join("");
document.getElementById("glossT").innerHTML += D.gloss.map(g => `<tr><td>${esc(g[0])}</td><td>${esc(g[1])}</td></tr>`).join("");
function axisBlock(prefix, sid, store) {
  return D.axes.map(a => `<div class="ax"><div class="q">${a.q}</div><div class="opts">${a.opts.map(o =>
    `<label><input type="radio" name="${prefix}_${sid}_${a.k}" value="${o}" ${((store[sid]||{})[a.k]===o)?"checked":""}>${o}</label>`).join("")}</div></div>`).join("");
}
function itemCard(it, prefix, store, extra) {
  return `<div class="card" id="${prefix}_${it.sid}"><h2>${it.sid}</h2><p>${esc(it.citation)}</p>
  <p class="muted"><a href="${it.url}" target="_blank" rel="noopener">${esc(it.url)}</a> (서지 확인용. 원문은 읽지 않습니다)</p>
  <div class="abs">${esc(it.abstract || "(초록 없음: 서지만으로 판단)")}</div>${axisBlock(prefix, it.sid, store)}
  <h3>메모(애매한 판정의 이유)</h3><textarea rows="2" data-memo="${prefix}_${it.sid}">${esc((store[it.sid]||{}).memo||"")}</textarea>${extra||""}</div>`;
}
document.getElementById("pracBox").innerHTML = `<div class="card"><h2>연습 2편</h2><p>먼저 직접 표시한 뒤 '해설 보기'를 누르세요. 연습 결과는 일치도 계산에 쓰지 않습니다.</p></div>` +
  D.practice.map(p => itemCard(p, "P", st.prac, `<button class="btn ghost" onclick="showAns('${p.sid}')">해설 보기</button><div class="ans" id="ans_${p.sid}">${
    D.axes.map(a => `<div><b>${a.q}</b> → <b>${p.primary[a.k]}</b>. ${esc(p.explain[a.k])}</div>`).join("")}</div>`)).join("");
window.showAns = sid => { document.getElementById("ans_" + sid).style.display = "block"; };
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
function missing() { const out = []; D.items.forEach(it => D.axes.forEach(a => { if (!((st.answers[it.sid]||{})[a.k])) out.push(it.sid + " " + a.q.slice(0, 2)); })); return out; }
function refresh() {
  const m = missing(), done = D.items.length * D.axes.length - m.length;
  document.getElementById("prog").textContent = `진행: ${done} / ${D.items.length * D.axes.length}칸`;
  const c = document.getElementById("chk");
  c.innerHTML = (!st.coder ? '<span class="warn">안내 탭에 이름을 입력하세요.</span> ' : "") + (m.length ? `<span class="warn">빈 칸 ${m.length}개: ${m.slice(0, 8).join(", ")}${m.length > 8 ? " …" : ""}</span>` : "모든 칸을 채웠습니다.") + (st.indep ? "" : ' <span class="warn">독립 판정 확인란에 표시하세요.</span>');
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
