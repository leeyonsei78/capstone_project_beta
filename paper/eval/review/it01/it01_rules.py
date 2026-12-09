"""V_IT_01 규칙 기준선과 공통 로더. 모델 호출 없음, 표준 라이브러리만 사용.

규칙 (판정에 정답 라벨을 쓰지 않는다):
  R0  = 코드 수준 탐지 R1(코드 상한 초과·미등록) R2(14일 내 같은 코드) R3(7일 내 같은 코드 합산 > 한도 20%)
        R4(가입 14일 이내 고액) + 청약 계약 라우팅(18~75세, 담보 7개 미만, 담보 2개만 자동승인)
  R0+ = R0에서 치아번호가 있으면 R2를 치아 수준 중복(R2t)으로 바꾸고, R5(발치 후 같은 치아 보철·충전·근관,
        같은 치아 임플란트 반복)와 R6(치료코드와 설명 문장의 키워드 불일치)을 더한 강화 규칙.
  R6의 키워드 사전은 dev 세트 문장을 본 상태에서 치료명 기준으로 만든 것이며, 보류 세트에는 수정 없이 적용한다.
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
CASES = REVIEW / "cases"
ROOT = REVIEW.parent.parent.parent
PROVIDER = ROOT / "blockchain-dental" / "scripts" / "hospital-provider" / "mock-provider.js"


def _ld(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


DB = {k: int(v) for k, _, v in re.findall(r'(D\d{4}):\s*\{\s*name:\s*"([^"]+)",\s*maxUsd:\s*(\d+)',
                                            PROVIDER.read_text(encoding="utf-8"))}

KW = {
    'D0120': '검진|검사|상담|확인', 'D0150': '검진|검사|상담', 'D0210': 'X선|엑스레이|촬영|방사선', 'D0330': 'X선|엑스레이|촬영|파노라마',
    'D1110': '스케일링|치석', 'D2140': '충전|아말감|메움|때움|충치', 'D2150': '충전|아말감|메움|때움|충치', 'D2160': '충전|아말감|메움|때움|충치',
    'D2330': '충전|레진|메움|때움|충치', 'D2740': '크라운|씌우|보철', 'D2750': '크라운|씌우|보철', 'D3310': '근관|신경', 'D3330': '근관|신경',
    'D4341': '잇몸|치주|소파|치석', 'D4342': '잇몸|치주|소파|치석', 'D6010': '임플란트|식립', 'D7140': '발치|뽑', 'D7210': '발치|뽑|사랑니|매복',
    'D7240': '발치|뽑|사랑니|매복', 'D8080': '교정', 'D9110': '응급|통증|진통|처치', 'D9930': '교합|조정', 'D9940': '교합장치|나이트가드|이갈이|마우스가드'}
EXTRACT = ('D7140', 'D7210', 'D7240')

FLAG_TEXT = {
    'R1': '청구액이 해당 치료코드의 상한을 넘거나 코드가 목록에 없음',
    'R2': '14일 이내 같은 치료코드 청구 이력',
    'R2t': '14일 이내 같은 치아·같은 치료코드 청구 이력',
    'R3': '7일 이내 같은 코드 청구 합계가 보장한도의 20% 초과(분할 의심)',
    'R4': '가입 14일 이내의 고액 청구',
    'R5_after_extraction': '같은 치아를 이전에 발치한 이력이 있는데 보철·충전·근관 청구',
    'R5_repeat_implant': '같은 치아에 임플란트 반복 청구',
    'R6_narrative': '치료코드와 치료설명 문장의 키워드가 맞지 않음',
    'C_age': '청약자 나이가 18~75세 범위 밖',
    'C_count7': '담보 7개 이상',
    'C_manual': '담보 2개가 아니어서 계약 규칙상 수동심사 대상',
}


def det(c):
    cl, p, h = c['claim'], c['policy'], c['history']
    code, amt, lim = cl['treatment_code'], cl['amount'], p['coverage_limit']
    f = set()
    if code not in DB or amt > DB[code]:
        f.add('R1')
    if any(x['code'] == code and x['days_ago'] <= 14 for x in h):
        f.add('R2')
    sib = [x for x in h if x['code'] == code and x['days_ago'] <= 7]
    if sib and amt + sum(x['amount'] for x in sib) > 0.20 * lim:
        f.add('R3')
    if p['policy_age_days'] <= 14 and amt >= 0.5 * DB.get(code, 1e9):
        f.add('R4')
    return f


def det_plus(c):
    f = set(det(c))
    cl, h = c['claim'], c['history']
    code, tooth = cl['treatment_code'], cl.get('tooth')
    if tooth is not None:
        f.discard('R2')
        if any(x['code'] == code and x.get('tooth') == tooth and x['days_ago'] <= 14 for x in h):
            f.add('R2t')
        prior = [x for x in h if x.get('tooth') == tooth]
        if code[:3] in ('D27', 'D33', 'D21', 'D23') and any(x['code'] in EXTRACT for x in prior):
            f.add('R5_after_extraction')
        if code == 'D6010' and any(x['code'] == 'D6010' for x in prior):
            f.add('R5_repeat_implant')
    kw = KW.get(code)
    if kw and not re.search(kw, cl.get('description', '')):
        f.add('R6_narrative')
    return f


def app_flags(c):
    a = c['applicant']
    n = a['coverage_count']
    f = set()
    if not 18 <= a['age'] <= 75:
        f.add('C_age')
    if n >= 7:
        f.add('C_count7')
    if n != 2:
        f.add('C_manual')
    return f


def flags(c, strengthened=True):
    if c['type'] == 'claim':
        return det_plus(c) if strengthened else det(c)
    return app_flags(c)


def decide(c, strengthened=True, drop=()):
    return 'investigate' if (flags(c, strengthened) - set(drop)) else 'approve'


def load_dev_cases():
    return _ld(CASES / 'cases_claims.json') + _ld(CASES / 'cases_apps.json') + _ld(CASES / 'cases_claims_complex.json')


def load_dev_keys():
    return {**_ld(CASES / 'blind_key.json'), **_ld(CASES / 'blind_key_complex.json')}


def load_dev_blind_rows():
    out = []
    for name in ("review_claims_blind.csv", "review_apps_blind.csv", "review_claims_complex_blind.csv"):
        with open(CASES / name, encoding="utf-8-sig", newline="") as f:
            out += [r for r in csv.DictReader(f) if (r.get("blind_id") or "").strip()]
    return out
