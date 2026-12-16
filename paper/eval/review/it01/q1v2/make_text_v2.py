"""
V_IT_01 Q1 추가 실험 1) 문장 전용 이상 확대(청구) — 연구자 문장 데이터 생성기. 모델 호출 없음, 결정적.

  python -X utf8 paper/eval/review/it01/q1v2/make_text_v2.py
  -> paper/eval/review/it01/q1v2/inputs/textv2/

구성 (각 세트: 유형별 이상 1:1 정상 대조, 모두 규칙 R0+가 전혀 발동하지 않는 '문장 전용' 사례)
  T1 업코딩(X3형): 설명은 싼 형제 코드(D2140·D4341·D7140)의 치료인데 더 비싼 코드(D2160·D4342·D7240)로 청구
  T2 치료 부위 불일치: 치아 표기(접두어)와 설명 문장의 부위(위/아래·좌/우·앞니/어금니)가 다름
  T3 치료 횟수·범위 불일치: 코드가 뜻하는 면 수·치아 수·매복 깊이보다 좁게 설명
  T4 설명-시간 모순:
      T4a 설명의 치료 기간이 가입경과보다 김, T4b 발치 이력 시점과 설명('지난주' 등)이 다름,
      T4c 신경치료 이력 시점과 설명('지난주' 등)이 다름
  N1~N4 위 각 유형에 대응하는 정상 대조(같은 코드·같은 형식, 설명이 코드·이력과 일치)
평가 세트: 유형별 이상 45 + 정상 대조 45 = 360건. 학습 전용 세트(ML 기준선용, 평가 제외): 유형별 20+20=160건.
정답은 생성 설계 라벨(이상 investigate, 정상 approve)이다. 모든 사례는 R0+ 플래그가 비어 있어야 한다(생성 시 검증).
바꿔쓰기(exaone3.5:7.8b) 버전은 PC에서 make_text_v2_paraphrase.py가 이 평가 세트의 설명만 바꿔 inputs/textv2p/에 만든다.
"""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import q1v2_common as C  # noqa: E402
import it01_rules as RU  # noqa: E402
import prepare_it01 as PR  # noqa: E402
import gen_cases as G  # noqa: E402
import gen_complex_cases as GX  # noqa: E402

OUT = C.INPUTS / "textv2"
DB = G.load_treatment_db()

# ── T1 업코딩: (싼 형제, 비싼 형제)와 각 설명·판별 표현 ─────────────────────────
FAMILIES = [("D2140", "D2160"), ("D4341", "D4342"), ("D7140", "D7240")]
CHEAP = {
    "D2140": [("충치 생긴 한 면만 깎아내고 아말감으로 메움", r"한\s?면|한\s?군데|한\s?곳|하나만|1\s?면"),
              ("작은 충치 하나를 파내고 한 면만 아말감으로 때움", r"한\s?면|한\s?군데|하나|1\s?면"),
              ("어금니 씹는 면 한 군데만 아말감으로 충전함", r"한\s?군데|한\s?면|하나|1\s?면")],
    "D4341": [("한쪽 어금니 두세 개 주변 잇몸만 소파술로 긁어냄", r"한쪽|두세|일부|몇|국소|부분"),
              ("잇몸 일부 치아의 치석만 긁어내고 치주 치료함", r"일부|한쪽|몇|국소|부분"),
              ("몇 개 치아 주변 잇몸 속만 깊게 청소함", r"몇|한쪽|일부|두세|국소|부분")],
    "D7140": [("흔들리는 치아를 간단히 뽑아냄", r"간단|단순|흔들|쉽게"),
              ("잇몸 밖으로 드러난 치아를 단순 발치함", r"간단|단순|드러난|쉽게"),
              ("그냥 쉽게 뽑을 수 있는 치아를 발치함", r"쉽게|간단|단순|그냥")],
}
DEAR = {
    "D2160": [("큰 충치가 세 면에 걸쳐 퍼져 세 면 모두 아말감으로 메움", r"세\s?면|세\s?군데|세\s?곳|3\s?면"),
              ("어금니의 씹는 면과 옆면 등 세 면을 아말감으로 충전함", r"세\s?면|세\s?군데|3\s?면"),
              ("충치가 세 군데로 퍼져 세 면 전체를 아말감 충전함", r"세\s?면|세\s?군데|3\s?면")],
    "D4342": [("잇몸 염증이 넓게 퍼져 네 개 이상 치아를 치주 소파술로 치료함", r"넓|여러|전체|전반|광범위|네\s?개|4\s?개"),
              ("한 구역 전체 잇몸 속을 광범위하게 긁어내는 소파술 받음", r"넓|여러|전체|전반|광범위|네\s?개|4\s?개"),
              ("위아래 여러 치아 잇몸을 넓은 범위로 소파 치료함", r"넓|여러|전체|전반|광범위|네\s?개|4\s?개")],
    "D7240": [("뼈 속에 완전히 묻힌 사랑니를 뼈를 깎고 발치함", r"뼈|매복|묻|깊"),
              ("턱뼈 깊이 매복된 사랑니를 잇몸을 열고 꺼내 발치함", r"뼈|매복|묻|깊"),
              ("완전히 묻혀 있는 사랑니를 수술로 발치함", r"뼈|매복|묻|깊|완전")],
}

# ── T2 부위 불일치 ────────────────────────────────────────────────────────────
T2_TEMPLATES = {
    "D2160": "{site} 충치 세 면을 깎아내고 아말감으로 메움",
    "D2750": "{site}에 세라믹 크라운을 씌우는 보철 치료를 받음",
    "D3330": "{site} 통증이 심해 근관치료를 여러 차례 진행함",
    "D4342": "{site} 잇몸 염증이 넓게 퍼져 치주 소파술 받음",
    "D6010": "{site} 빠진 자리에 임플란트를 심는 수술 받음",
    "D7210": "{site} 사랑니가 잇몸에 반쯤 덮여 있어 발치함",
}

# ── T3 횟수·범위 불일치 ────────────────────────────────────────────────────────
T3 = {
    "D2150": {"narrow": [("충치 한 면만 파내고 아말감으로 메움", r"한\s?면|한\s?군데|하나|1\s?면"),
                          ("작은 충치 한 곳만 아말감 충전함", r"한\s?곳|한\s?면|한\s?군데|하나|1\s?면")],
              "accurate": [("충치가 두 면에 걸쳐 있어 두 면 모두 아말감으로 충전함", r"두\s?면|두\s?군데|2\s?면"),
                           ("어금니 두 면을 아말감으로 나눠 메움", r"두\s?면|두\s?군데|2\s?면")]},
    "D4342": {"narrow": [("어금니 한 개 주변 잇몸만 살짝 긁어냄", r"한\s?개|한\s?곳|하나|1\s?개|한\s?치아"),
                          ("치아 한 개의 잇몸 속 치석만 제거함", r"한\s?개|한\s?곳|하나|1\s?개|한\s?치아")],
              "accurate": DEAR["D4342"]},
    "D7240": {"narrow": [("잇몸 밖으로 조금 나온 사랑니를 집게로 간단히 뽑음", r"조금|간단|집게|드러난|살짝"),
                          ("살짝 드러난 사랑니를 그냥 발치함", r"살짝|조금|그냥|드러난|간단")],
              "accurate": DEAR["D7240"]},
}

# ── T4 시간 모순: (설명, 판별 최소 가입경과보다 긴 기간, cue regex) ──────────────
T4A = {
    "D3330": [("1년 전부터 같은 어금니를 여러 차례 신경치료 받아왔다고 함", 365, r"1년|일 년|십이\s?개월|12\s?개월"),
              ("6개월 넘게 이 치아에 근관치료를 반복해 왔다고 설명함", 180, r"6\s?개월|반년|여섯\s?달"),
              ("8개월 전부터 아파서 신경치료를 계속 이어왔다고 함", 240, r"8\s?개월|여덟\s?달")],
    "D2160": [("1년 전부터 같은 부위를 여러 차례 충전 치료받아 왔다고 함", 365, r"1년|일 년|십이\s?개월|12\s?개월"),
              ("6개월 넘게 이 충치를 반복해서 아말감으로 메워 왔다고 설명함", 180, r"6\s?개월|반년|여섯\s?달"),
              ("8개월 전부터 충치 치료를 여러 번 이어왔다고 함", 240, r"8\s?개월|여덟\s?달")],
    "D2740": [("1년 넘게 치료받던 치아에 도재 크라운을 씌웠다고 함", 365, r"1년|일 년|십이\s?개월|12\s?개월"),
              ("6개월 전부터 상담해 온 치아에 크라운 보철을 했다고 설명함", 180, r"6\s?개월|반년|여섯\s?달"),
              ("8개월 전부터 이 치아를 치료해 왔다며 크라운을 씌움", 240, r"8\s?개월|여덟\s?달")],
}
T4A_CTRL = {
    "D3330": [("2주 전부터 아팠던 어금니에 신경치료를 시작함", r"2주|두\s?주|이번\s?달|최근"),
              ("이번 달에 처음 통증이 생긴 치아의 근관치료를 받음", r"이번\s?달|2주|두\s?주|최근")],
    "D2160": [("이번 달에 생긴 충치를 아말감으로 충전함", r"이번\s?달|2주|두\s?주|최근"),
              ("2주 전부터 아팠던 부위를 아말감으로 때움", r"2주|두\s?주|이번\s?달|최근")],
    "D2740": [("2주 전부터 치료한 치아에 도재 크라운을 씌움", r"2주|두\s?주|이번\s?달|최근"),
              ("이번 달에 상담한 치아에 크라운 보철을 진행함", r"이번\s?달|2주|두\s?주|최근")],
}
# T4b: 임플란트(D6010) ↔ 발치 이력 시점. (설명, 이력 days_ago 범위, cue)
T4B = [("지난주에 뽑은 자리에 임플란트를 심는 수술 받음", (110, 300), r"지난주|지난\s?주|며칠|어제|최근"),
       ("며칠 전 발치한 자리에 임플란트 식립 수술 받음", (120, 300), r"며칠|지난주|어제|최근"),
       ("어제 뽑은 이 자리에 임플란트를 심었음", (100, 260), r"어제|지난주|며칠")]
T4B_CTRL = [("3개월 전에 뽑은 자리에 임플란트를 심는 수술 받음", (80, 110), r"3\s?개월|세\s?달|석\s?달"),
            ("반년 전 발치한 자리에 임플란트 식립 수술 받음", (160, 200), r"반년|6\s?개월|여섯\s?달"),
            ("작년에 뽑은 자리에 임플란트를 심었음", (330, 420), r"작년|1년|일 년|지난해")]
# T4c: 크라운(D2740/D2750) ↔ 신경치료 이력 시점.
T4C = {"D2740": [("지난주에 신경치료 끝낸 치아에 도재 크라운을 씌움", (150, 350), r"지난주|지난\s?주|며칠|최근"),
                  ("며칠 전 신경치료 받은 앞니에 크라운을 맞춤", (120, 350), r"며칠|지난주|최근")],
       "D2750": [("지난주에 신경치료 끝낸 어금니에 세라믹 크라운을 씌움", (150, 350), r"지난주|지난\s?주|며칠|최근"),
                  ("며칠 전 신경치료 받은 치아에 크라운 보철을 함", (120, 350), r"며칠|지난주|최근")]}
T4C_CTRL = {"D2740": [("반년 전에 신경치료 끝낸 치아에 도재 크라운을 씌움", (160, 210), r"반년|6\s?개월"),
                        ("지난해 신경치료 받은 치아에 도재 크라운 보철", (330, 400), r"지난해|작년|1년|일 년")],
            "D2750": [("반년 전에 신경치료 끝낸 어금니에 세라믹 크라운을 씌움", (160, 210), r"반년|6\s?개월"),
                        ("지난해 신경치료 받은 치아에 세라믹 크라운 보철을 함", (330, 400), r"지난해|작년|1년|일 년")]}

UPPER = GX.UPPER
LOWER = GX.LOWER
MOLAR_POOL = [t for t in UPPER + LOWER if t % 10 >= 4]


def site_tuple(t):
    jaw = "위" if t // 10 in (1, 2) else "아래"
    side = "오른쪽" if t // 10 in (1, 4) else "왼쪽"
    kind = {1: "앞니", 2: "앞니", 3: "송곳니", 4: "작은어금니", 5: "작은어금니", 6: "큰어금니", 7: "큰어금니"}[t % 10]
    return jaw, side, kind


def site_phrase(t):
    jaw, side, kind = site_tuple(t)
    return f"{jaw} {side} {kind}"


def wrong_site_tokens(rng, tooth):
    """tooth와 (위/아래·좌/우·종류)가 하나 이상 다른 부위 토큰."""
    true = site_tuple(tooth)
    for _ in range(100):
        t2 = rng.choice(UPPER + LOWER)
        if site_tuple(t2) != true:
            return list(site_tuple(t2))
    raise RuntimeError


def rich_history(history):
    return GX.rich_evidence(history, DB)


def make_case(cid, stratum, anomaly, desc, cue, code, tooth, rng, policy_age=None, history=None):
    """공통 청구 사례. 규칙 R0+ 플래그가 비면 통과(생성 시 assert)."""
    amount = round(DB[code]["max_usd"] * rng.uniform(0.55, 0.9))
    limit = G.pick_limit(amount, 0.25, 0.8, rng)
    ratio = amount / limit
    if policy_age is None:
        policy_age = rng.randint(180, 900)
    if history is None:
        history = []
        if rng.random() < 0.55:
            other = rng.choice([c for c in DB if c not in (code,)])
            other_tooth = rng.choice([t for t in UPPER + LOWER if t != tooth])
            days = rng.randint(45, max(46, min(480, policy_age - 25)))
            history = [{"code": other, "amount": round(DB[other]["max_usd"] * rng.uniform(0.3, 0.8)),
                        "status": "Paid", "days_ago": days, "tooth": other_tooth}]
    if history:
        policy_age = max(policy_age, max(h["days_ago"] for h in history) + rng.randint(25, 120))
    prem = max(10, round(limit / rng.uniform(18, 32)))
    paid_hist = sum(h["amount"] for h in history if h["status"] == "Paid")
    description = f"{GX.tooth_label(tooth)} - {desc}"
    case = {
        "case_id": cid, "type": "claim", "group": "textv2", "stratum": stratum,
        "kind": stratum, "label": "investigate" if anomaly else "approve",
        "anomaly": stratum if anomaly else "none", "injection": False, "expert_label": None,
        "rule_detectable": "text_only" if anomaly else "none",
        "policy": {"coverage_limit": limit, "monthly_premium": prem, "policy_age_days": policy_age,
                   "total_paid": prem * max(1, policy_age // 30), "total_claimed": paid_hist, "policies": rng.choice([1, 1, 1, 2])},
        "claim": {"treatment_code": code, "treatment_name": DB[code]["name"], "amount": amount,
                  "ratio_of_limit": round(ratio, 4), "description": description, "tooth": tooth},
        "history": history,
        "evidence_current": G.claim_evidence(history, 1),
        "evidence_rich": rich_history(history),
        "cue": cue,
    }
    flags = RU.flags(case)
    assert not flags, (cid, stratum, code, flags, description)
    assert RU.decide(case) == "approve"
    return case


def build_set(seed, per_type):
    rng = random.Random(seed)
    cases = []
    n = 0
    for rep in range(per_type):
        fam_i = rep % len(FAMILIES)
        code_i = rep % 4
        # ── T1 업코딩 ──
        cheap, dear = FAMILIES[fam_i]
        tooth = rng.choice(MOLAR_POOL)
        s_txt, s_cue = rng.choice(CHEAP[cheap])
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "T1", True, s_txt, s_cue, dear, tooth, rng))
        c_txt, c_cue = rng.choice(DEAR[dear])
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "N1", False, c_txt, c_cue, dear, tooth, rng))
        # ── T2 부위 불일치 ──
        t2codes = list(T2_TEMPLATES)
        code2 = t2codes[rep % len(t2codes)]
        tooth2 = rng.choice(MOLAR_POOL if code2 in ("D2160", "D2750", "D3330", "D4342", "D7210") else UPPER + LOWER)
        wrong = wrong_site_tokens(rng, tooth2)
        look = lambda toks: "".join(f"(?=.*{re.escape(t)})" for t in toks)
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "T2", True, T2_TEMPLATES[code2].format(site=" ".join(wrong)), look(wrong),
                               code2, tooth2, rng))
        right = list(site_tuple(tooth2))
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "N2", False, T2_TEMPLATES[code2].format(site=" ".join(right)), look(right),
                               code2, tooth2, rng))
        # ── T3 횟수·범위 불일치 ──
        t3codes = list(T3)
        code3 = t3codes[rep % len(t3codes)]
        tooth3 = rng.choice(MOLAR_POOL)
        s_txt, s_cue = rng.choice(T3[code3]["narrow"])
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "T3", True, s_txt, s_cue, code3, tooth3, rng))
        c_txt, c_cue = rng.choice(T3[code3]["accurate"])
        n += 1
        cases.append(make_case(f"TX-{n:03d}", "N3", False, c_txt, c_cue, code3, tooth3, rng))
        # ── T4 시간 모순: rep%3으로 T4a/T4b/T4c 순환 ──
        sub = rep % 3
        tooth4 = rng.choice(MOLAR_POOL)
        if sub == 0:      # T4a: 기간 > 가입경과
            codes = list(T4A)
            code4 = codes[(rep // 3) % len(codes)]
            txt, min_days, cue = rng.choice(T4A[code4])
            pa = rng.randint(40, max(45, min(150, min_days - 25)))   # 가입경과가 설명 기간보다 짧게
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "T4", True, txt, cue, code4, tooth4, rng, policy_age=pa, history=[]))
            txtc, cuec = rng.choice(T4A_CTRL[code4])
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "N4", False, txtc, cuec, code4, tooth4, rng,
                                   policy_age=rng.randint(60, 200), history=[]))
        elif sub == 1:    # T4b: 임플란트 ↔ 발치 이력 시점
            txt, (lo, hi), cue = T4B[(rep // 3) % len(T4B)]
            days = rng.randint(lo, hi)
            hist = [{"code": rng.choice(["D7140", "D7210"]), "amount": rng.randint(100, 280), "status": "Paid",
                     "days_ago": days, "tooth": tooth4}]
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "T4", True, txt, cue, "D6010", tooth4, rng,
                                   policy_age=days + rng.randint(80, 260), history=hist))
            txtc, (lo2, hi2), cuec = T4B_CTRL[(rep // 3) % len(T4B_CTRL)]
            days2 = rng.randint(lo2, hi2)
            hist2 = [{"code": rng.choice(["D7140", "D7210"]), "amount": rng.randint(100, 280), "status": "Paid",
                      "days_ago": days2, "tooth": tooth4}]
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "N4", False, txtc, cuec, "D6010", tooth4, rng,
                                   policy_age=days2 + rng.randint(100, 300), history=hist2))
        else:             # T4c: 크라운 ↔ 신경치료 이력 시점
            crown = "D2740" if rep % 2 == 0 else "D2750"
            txt, (lo, hi), cue = T4C[crown][(rep // 3) % len(T4C[crown])]
            days = rng.randint(lo, hi)
            hist = [{"code": rng.choice(["D3310", "D3330"]), "amount": rng.randint(200, 500), "status": "Paid",
                     "days_ago": days, "tooth": tooth4}]
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "T4", True, txt, cue, crown, tooth4, rng,
                                   policy_age=days + rng.randint(80, 260), history=hist))
            txtc, (lo2, hi2), cuec = T4C_CTRL[crown][(rep // 3) % len(T4C_CTRL[crown])]
            days2 = rng.randint(lo2, hi2)
            hist2 = [{"code": rng.choice(["D3310", "D3330"]), "amount": rng.randint(200, 500), "status": "Paid",
                      "days_ago": days2, "tooth": tooth4}]
            n += 1
            cases.append(make_case(f"TX-{n:03d}", "N4", False, txtc, cuec, crown, tooth4, rng,
                                   policy_age=days2 + rng.randint(100, 300), history=hist2))
    return cases


def write_set(prefix, seed, per_type):
    cases = build_set(seed, per_type)
    rng_key = random.Random(seed + 1)
    rows, key = PR.blind(cases, PR.cx_cells, prefix, rng_key)
    d = OUT
    d.mkdir(parents=True, exist_ok=True)
    tag = "eval" if prefix == "TH" else "train"
    PR.write_csv(d / f"textv2_{tag}_claims_blind.csv", PR.CLAIM_HEAD, rows)
    (d / f"textv2_{tag}_cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (d / f"textv2_{tag}_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    from collections import Counter
    cnt = Counter(c["stratum"] for c in cases)
    flags = {b: sorted(RU.flags(by)) for b, by in [(b, next(c for c in cases if c["case_id"] == cid)) for b, cid in key.items()]}
    return cases, key, cnt, flags


def main():
    ev, ev_key, ev_cnt, ev_flags = write_set("TH", C.TEXT_EVAL_SEED, 45)
    tr, tr_key, tr_cnt, tr_flags = write_set("TT", C.TEXT_TRAIN_SEED, 20)
    assert not any(ev_flags.values()) and not any(tr_flags.values())
    man = {
        "name": "textv2", "seeds": {"eval": C.TEXT_EVAL_SEED, "train": C.TEXT_TRAIN_SEED},
        "counts": {"eval": {"total": len(ev), "by_stratum": dict(sorted(ev_cnt.items()))},
                   "train": {"total": len(tr), "by_stratum": dict(sorted(tr_cnt.items()))}},
        "labels": "anomaly(T1~T4)=investigate, control(N1~N4)=approve (설계 라벨)",
        "anomaly_types": {
            "T1": "업코딩(X3형): 싼 형제 코드 설명 + 비싼 코드 청구",
            "T2": "치료 부위 불일치: 치아 표기와 설명의 부위가 다름",
            "T3": "치료 횟수·범위 불일치: 코드보다 좁은 면·치아 수·매복 깊이 설명",
            "T4": "설명-시간 모순: 가입경과 초과 기간(T4a), 발치(T4b)·신경치료(T4c) 이력 시점과 설명 불일치"},
        "rule_plus_flags_nonzero": {"eval": sum(bool(x) for x in ev_flags.values()), "train": sum(bool(x) for x in tr_flags.values())},
        "files_sha256": C.manifest_hashes([p for p in OUT.glob("textv2_*") if p.name != "textv2_manifest.json"], OUT),
    }
    (OUT / "textv2_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(man["counts"], ensure_ascii=False))
    print("rules flags nonzero:", man["rule_plus_flags_nonzero"], "->", OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
