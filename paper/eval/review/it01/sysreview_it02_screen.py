"""V_IT_02 체계적 문헌고찰 선별 기록 생성기 (모델 호출 없음, 네트워크 없음).

입력: ../results/systematic_review_search_20261206.md (1차 검색, 2026-12-06 동결)
      results/sysreview_it02_search.json            (2차 검색, 2026-12-13)
      results/sysreview_it02_meta.json              (포함 후보 서지·초록 확인 기록, Crossref/arXiv/OpenAlex/S2)
출력: results/sysreview_it02_screening.{md,json}
선별자: 1인(연구자). 선별 판정은 아래 DECISIONS에 명시하며, 목록에 없는 레코드는 제목 확인 후 '범위 외'로 둔다.
"""
import json, re, collections, pathlib
HERE = pathlib.Path(__file__).parent
W1 = HERE.parent / 'results' / 'systematic_review_search_20261206.md'
W2 = HERE / 'results' / 'sysreview_it02_search.json'
W3 = HERE / 'results' / 'sysreview_it02_search_kr.json'   # 국내 보충(3차)

def norm(x):
    x = (x or '').strip().lower()
    m = re.search(r'arxiv\.org/abs/(\d{4}\.\d{4,5})', x)
    if m: return 'arxiv:' + m.group(1)
    return 'doi:' + x if x else ''

# 질의 역할: core = 보험 심사 문헌, aux = 방법 근거(포함 집합과 분리)
AUX_QUERIES = {'human-in-the-loop deferral expert decision support', 'multi-agent LLM system failure taxonomy',
               'on-premise local large language model financial services privacy',
               'prompt injection large language model integrated application',
               'large language model compared with rule-based baseline classification',
               'prompt injection defense LLM agents', 'local open-weight LLM deployment privacy enterprise'}

def load():
    recs = []
    t = W1.read_text(encoding='utf-8')
    for sec in re.split(r'\n## ', t)[1:]:
        head = sec.split('\n')[0]
        src = 'crossref' if head.startswith('Crossref') else 'arxiv'
        q = head.split('`')[1]
        for m in re.finditer(r'^\s*(\d+)\. \[(\w+)\] (.*) — (\S+)\s*$', sec, re.M):
            recs.append(dict(wave=1, src=src, query=q, rank=int(m.group(1)), year=m.group(2), title=m.group(3).split(' — ')[0], id=norm(m.group(4))))
    r = json.loads(W2.read_text(encoding='utf-8'))
    for src in ('crossref', 'arxiv'):
        for q, items in r[src].items():
            for n, it in enumerate(items, 1):
                recs.append(dict(wave=2, src=src, query=q, rank=n, year=str(it.get('year')), title=it['title'], id=norm(it.get('doi') or it.get('url'))))
    r3 = json.loads(W3.read_text(encoding='utf-8'))
    for src, key in (('crossref_ko', 'crossref_ko'), ('openalex_kr', 'openalex_kr')):
        for q, items in r3[key].items():
            for n, it in enumerate(items, 1):
                recs.append(dict(wave=3, src=src, query=q, rank=n, year=str(it.get('year')), title=it.get('title') or '', id=norm(it.get('doi'))))
    for x in recs:
        x['role'] = 'aux' if x['query'] in AUX_QUERIES else 'core'
    return recs

# ── 포함 연구(35편): id → (군, 짧은 이름, 유입) ──────────────────────
INCLUDED = {
 'doi:10.1002/int.4550070709': ('A', 'Major & Riedinger 1992'),
 'doi:10.1109/ccis48116.2019.9073700': ('A', 'Rayan 2019'),
 'doi:10.66573/001c.136853': ('A', 'Baruah 등 2025'),
 'doi:10.1016/j.insmatheco.2024.11.006': ('B', 'Ding 등 2025'),
 'doi:10.1111/jori.70046': ('B', 'Yankol-Schalck 2026'),
 'doi:10.3390/risks11090160': ('B', 'Nabrawi & Alanazi 2023'),
 'doi:10.5220/0013513900003967': ('B', 'Suda 등 2025'),
 'doi:10.4114/intartif.vol28iss75pp140-169': ('B', 'Olivia 등 2026'),
 'doi:10.1111/rmir.70053': ('B', 'Quang 2026'),
 'doi:10.1057/s41599-026-07629-7': ('C', 'Choudhari & Jain 2026'),
 'doi:10.3390/risks14110253': ('C', 'Shahzad & Altaf 2026'),
 'arxiv:2602.16836': ('D', 'Mo 등 2026'),
 'doi:10.1038/s41598-025-15676-4': ('D', 'Islayem 등 2025'),
 'web:winder2025': ('D', 'Winder 등 2025'),
 'arxiv:2610.09671': ('D', 'Zhang 등 2026'),
 'doi:10.18653/v1/2026.acl-long.1035': ('D', 'Liu 등 2026'),
 'doi:10.1145/3797161.3797170': ('D', 'Miao 등 2025'),
 'doi:10.1109/access.2025.3584927': ('D', 'Anand Kumar & Sountharrajan 2025'),
 'doi:10.1109/ubmk67458.2025.11206911': ('D', 'Karadağ 등 2025'),
 'doi:10.2139/ssrn.6324800': ('D', 'Huang & Shamim 2026'),
 'doi:10.1109/mcna69896.2026.11574363': ('E', 'Roy & Singh 2026'),
 'doi:10.3390/fi18090465': ('E', 'Hoang & Shunmugam 2026'),
 'arxiv:2602.00456': ('E', 'Dsouza 등 2026'),
 'arxiv:2607.07858': ('E', 'Richardson 등 2026'),
 'doi:10.4236/ojapps.2025.154055': ('E', 'Sajid 2025'),
 'doi:10.4236/ojapps.2026.166122': ('E', 'Sajid 2026'),
 'doi:10.1016/j.iswa.2024.200340': ('F', 'Schrijver 등 2024'),
 'doi:10.1186/s40537-025-01295-3': ('F', 'Curtis 등 2025'),
 'doi:10.3390/risks10120230': ('F', 'Owens 등 2022'),
 'doi:10.37349/edht.2025.101145': ('F', 'Alkhelb & Alshagrawi 2025'),
 'doi:10.31848/jesii.v2i1.3420': ('F', 'Santoso & Ghaniy 2024'),
 'doi:10.5937/ekonsig2502051m': ('F', 'Medan & Kresović 2025'),
 'doi:10.1016/j.engappai.2026.116847': ('F', 'Custers 등 2027'),
 'doi:10.15396/eres2025_75': ('G', 'Stein 등 2025'),
 'doi:10.37727/jkdas.2025.27.2.465': ('G', '홍지윤 등 2025'),
 'doi:10.22798/kdfs.2021.15.3.114': ('A', '김태호·임종인 2021'),
 'doi:10.14400/jdc.2022.20.2.241': ('B', 'Kim 등 2022'),
 'doi:10.17342/kij.2022.130.1': ('B', 'Hur & Lee 2022'),
 'doi:10.21480/tjrm.37.2.202606.003': ('B', 'Yun 등 2026'),
 'doi:10.17342/kij.2020.124.1': ('C', 'Hwang 2020'),
 'doi:10.33388/kais.2026.16.2.235': ('G', 'Yoo 등 2026'),
}
# 같은 연구의 다른 버전(검색 유입을 포함 연구로 연결)
VERSIONS = {'arxiv:2602.13213': 'doi:10.1109/mcna69896.2026.11574363', 'doi:10.2139/ssrn.6463647': 'arxiv:2602.16836', 'doi:10.2139/ssrn.4088029': 'doi:10.3390/risks10120230'}

# ── 관련 후보·미편입(사유 코드) ─────────────────────────────────────
# P = 전통적 기계학습 연구의 프리프린트·학위논문(동료심사본 기준 적용), I = 서지·초록으로 과제·데이터·평가를 확인할 수 없음,
# G = 평가 없는 개관·설문·개념틀, X = 집계 예측(가격·손해액·리스크 측정)만 다룸
CAND = {
 'doi:10.2139/ssrn.7591798': 'G', 'doi:10.2139/ssrn.7438024': 'I', 'doi:10.21275/sr24829151116': 'I',
 'doi:10.70593/978-93-7185-066-7_3': 'I', 'doi:10.47941/jar.1756': 'G', 'doi:10.1109/iceitsa54226.2021.00097': 'I',
 'doi:10.2139/ssrn.5263004': 'G', 'doi:10.51219/jaimld/manoj-kumar/372': 'I', 'doi:10.4236/ojs.2024.145027': 'I',
 'doi:10.51483/ijaiml.6.12s.2026.1052-1058': 'I', 'doi:10.1109/icec.1994.349974': 'I', 'doi:10.1109/raai64504.2024.10949528': 'X',
 'doi:10.37082/ijirmps.v13.i4.232717': 'I', 'doi:10.62225/2583049x.2024.4.6.5876': 'G', 'doi:10.51219/jaimld/chandra-shekhar-pareek/377': 'I',
 'doi:10.2139/ssrn.4993732': 'G', 'doi:10.47576/2949-1886.2025.9.9.019': 'G',
 'doi:10.21203/rs.3.rs-4109015/v1': 'P', 'doi:10.21511/ins.16(2).2025.07': 'G', 'doi:10.56472/iccsaiml25-109': 'I',
 'doi:10.62792/ut.icfra.y2026.i1.pp64': 'I', 'doi:10.47750/pnr.2022.13.s03.053': 'I', 'doi:10.2139/ssrn.4552815': 'P',
 'doi:10.70675/539531e4za6a6z4a53za634z00fcd670513f': 'P', 'doi:10.63028/10067/2082950151162165141': 'P', 'doi:10.2139/ssrn.5741982': 'P',
 'doi:10.36948/ijfmr.2024.v06i05.27381': 'I', 'doi:10.2139/ssrn.5359789': 'P', 'doi:10.14445/22312803/ijctt-v74i3p102': 'G',
 'doi:10.1109/icaic67076.2026.11395854': 'I', 'doi:10.53555/ks.v10i2.4024': 'I', 'doi:10.53555/jaz.v44is8.3496': 'I',
 'doi:10.1038/sj.bdj.4804422': 'G', 'doi:10.22541/au.172202020.06707762/v1': 'I', 'doi:10.5220/0013530000004619': 'X',
 'doi:10.21203/rs.3.rs-11357995/v1': 'P', 'doi:10.3390/risks12110169': 'X', 'doi:10.20944/preprints202410.0113.v1': 'X',
 'doi:10.2139/ssrn.6057014': 'G', 'doi:10.35629/3795-05016574': 'X', 'doi:10.1111/rmir.12155': 'X',
 'doi:10.2139/ssrn.7479719': 'G', 'doi:10.36948/ijfmr.2024.v06i06.30854': 'G', 'doi:10.1109/iisec69317.2026.11418497': 'I',
 'doi:10.1109/icaiihi67124.2025.11403401': 'I', 'doi:10.32604/jai.2023.040213': 'X', 'doi:10.2139/ssrn.5574207': 'X',
 'doi:10.2139/ssrn.5789023': 'I', 'doi:10.2139/ssrn.5755202': 'I', 'doi:10.21203/rs.3.rs-3577750/v1': 'P',
 'doi:10.21203/rs.3.rs-5012877/v1': 'P', 'doi:10.1201/9781042001446-13': 'I',
 'doi:10.14711/thesis-b1514655': 'P', 'doi:10.2139/ssrn.2459343': 'P', 'doi:10.2139/ssrn.377740': 'P', 'doi:10.1201/b12747-10': 'G',
 'doi:10.22156/cs4smb.2021.11.06.270': 'G', 'doi:10.3745/ktccs.2020.9.4.89': 'G', 'doi:10.13088/jiis.2020.26.3.071': 'G',
 'doi:10.22875/jiti.2020.21.1.005': 'G', 'doi:10.33778/kcsa.2023.23.1.089': 'X', 'doi:10.53051/ksfs.2021.22.2.9': 'G',
 'doi:10.26845/kjfs.2019.08.48.4.417': 'G', 'doi:10.9728/dcs.2025.26.5.1407': 'I', 'doi:10.14400/jdc.2020.18.10.175': 'G',
 'arxiv:1806.06169': 'I', 'arxiv:2511.07818': 'I', 'arxiv:2008.04713': 'G',
}
REASON = {'P': '전통적 기계학습 연구의 프리프린트·학위논문', 'I': '서지·초록으로 과제·데이터·평가 확인 불가', 'G': '평가 없는 개관·설문·개념틀', 'X': '심사 판정이 아닌 예측(가격·손해액·리스크·치료기간)만 다룸'}

# 검색 밖에서 들어온 포함 연구(이전 판 참고문헌·인용 추적, 국내 문헌 보충)
OTHER_SOURCE_NOTE = {
 'doi:10.1002/int.4550070709': 'V8 참고문헌', 'doi:10.1109/ccis48116.2019.9073700': 'V8 참고문헌', 'doi:10.1016/j.iswa.2024.200340': 'V8 참고문헌',
 'doi:10.1186/s40537-025-01295-3': 'V8 참고문헌', 'doi:10.3390/fi18090465': 'V8 참고문헌', 'doi:10.18653/v1/2026.acl-long.1035': 'V8 참고문헌',
 'web:winder2025': 'V8 참고문헌(워킹페이퍼)',
 'doi:10.37349/edht.2025.101145': 'V7 참고문헌', 'doi:10.31848/jesii.v2i1.3420': 'V7 참고문헌', 'doi:10.5937/ekonsig2502051m': 'V7 참고문헌',
 'arxiv:2607.07858': 'V_IT_01 참고문헌', 'doi:10.4236/ojapps.2025.154055': 'V_IT_01 참고문헌', 'doi:10.37727/jkdas.2025.27.2.465': '국내 문헌 보충(V7)',
}

def main():
    recs = load()
    for x in recs:
        k = VERSIONS.get(x['id'], x['id'])
        if k in INCLUDED: x['decision'] = '포함' if x['id'] == k else '포함(다른 버전)'; x['group'] = INCLUDED[k][0]
        elif x['role'] == 'aux': x['decision'] = '보조 질의(방법 근거)'
        elif x['id'] in CAND: x['decision'] = '관련 후보·미편입'; x['reason'] = REASON[CAND[x['id']]]
        else: x['decision'] = '범위 외'
    hits = collections.Counter((x['wave'], x['role']) for x in recs)
    uniq = {}
    for x in recs: uniq.setdefault(x['id'] or ('t:' + x['title'].lower()), []).append(x)
    def first(dec): return dec
    udec = {}
    order = ['포함', '포함(다른 버전)', '관련 후보·미편입', '범위 외', '보조 질의(방법 근거)']
    for k, xs in uniq.items():
        ds = [x['decision'] for x in xs]
        udec[k] = min(ds, key=order.index)
    cnt = collections.Counter(udec.values())
    cand_reason = collections.Counter(REASON[CAND[k]] for k, d in udec.items() if d == '관련 후보·미편입')
    found = {VERSIONS.get(k, k) for k, d in udec.items() if d.startswith('포함')}
    other = [k for k in INCLUDED if k not in found]
    core_unique = sum(1 for k, xs in uniq.items() if any(x['role'] == 'core' for x in xs))
    aux_only = sum(1 for k, xs in uniq.items() if all(x['role'] == 'aux' for x in xs))
    out = dict(hits={f'wave{w}_{r}': n for (w, r), n in sorted(hits.items())}, unique_records=len(uniq), core_unique=core_unique, aux_only_unique=aux_only,
               unique_decisions=dict(cnt), candidate_reasons=dict(cand_reason), included_total=len(INCLUDED),
               included_from_search=len(found), included_other_sources=len(other), other_sources={k: OTHER_SOURCE_NOTE.get(k, '') for k in other},
               included=[dict(id=k, group=g, name=n, via=('검색' if k in found else '기타: ' + OTHER_SOURCE_NOTE.get(k, ''))) for k, (g, n) in INCLUDED.items()],
               records=recs)
    (HERE / 'results' / 'sysreview_it02_screening.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    L = ['# V_IT_02 체계적 문헌고찰 선별 기록 (자동 생성: sysreview_it02_screen.py)', '',
         '선별자 1인, 제목·초록·서지 수준 판정. 목록에 명시하지 않은 레코드는 제목 확인 후 범위 외로 두었다.', '',
         '## PRISMA 흐름 수치', '',
         f"- 검색 히트: 1차(2026-12-06) 핵심 {hits[(1,'core')]} + 보조 {hits[(1,'aux')]}, 2차(2026-12-13) 핵심 {hits[(2,'core')]} + 보조 {hits[(2,'aux')]}, 3차 국내 보충(2026-12-13) {hits[(3,'core')]} = {len(recs)}",
         f"- 식별자 기준 중복 제거 후 고유 레코드 {len(uniq)} (핵심 질의에 나온 레코드 {core_unique}, 보조 질의에만 나온 레코드 {aux_only})",
         f"- 보조 질의 레코드는 방법 근거로만 쓰고 포함 집합에서 제외: {cnt.get('보조 질의(방법 근거)',0)}",
         f"- 핵심 레코드 중 제목·초록 선별에서 범위 외: {cnt.get('범위 외',0)}",
         f"- 적격성 평가 대상(포함+관련 후보): {cnt.get('포함',0)+cnt.get('포함(다른 버전)',0)+cnt.get('관련 후보·미편입',0)}",
         f"- 관련 후보·미편입 {cnt.get('관련 후보·미편입',0)}: " + ', '.join(f'{k} {v}' for k, v in cand_reason.items()),
         f"- 검색 유입 포함 {len(found)} + 기타 경로(이전 판 참고문헌·국내 문헌 보충) {len(other)} = 최종 포함 {len(INCLUDED)}", '',
         '## 포함 연구', '', '| 군 | 연구 | 유입 |', '|---|---|---|']
    for d in out['included']: L.append(f"| {d['group']} | {d['name']} | {d['via']} |")
    L += ['', '## 레코드별 판정(질의·순위)', '', '| 차수 | 질의 | 순위 | 연도 | 제목 | 판정 |', '|---|---|---:|---|---|---|']
    for x in recs:
        dd = x['decision'] + (f" ({x.get('group')})" if x.get('group') else '') + (f": {x['reason']}" if x.get('reason') else '')
        L.append(f"| {x['wave']} | {x['query']} | {x['rank']} | {x['year']} | {x['title'][:90].replace('|','/')} | {dd} |")
    (HERE / 'results' / 'sysreview_it02_screening.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('records', 'included')}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
