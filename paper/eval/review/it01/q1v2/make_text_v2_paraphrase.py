"""
V_IT_01 Q1 추가 실험 1) 문장 전용 이상 확대 — 제3 모델 바꿔쓰기 버전 생성(PC에서 1회).

  python -X utf8 paper/eval/review/it01/q1v2/make_text_v2_paraphrase.py --paraphraser exaone3.5:7.8b
  python -X utf8 paper/eval/review/it01/q1v2/make_text_v2_paraphrase.py --paraphraser exaone3.5:7.8b --dry-run 5
  -> paper/eval/review/it01/q1v2/inputs/textv2p/

평가 세트(textv2_eval, 360건)의 치료설명 본문만 바꿔 쓴다. 치아 접두어("위 왼쪽 큰어금니(26번) - ")는 유지한다.
바꿔쓰기 모델은 평가에서 제외한다. 자동 점검(사람 확인 없음):
  - 길이 6~100자, 금지어(D코드·승인/조사·지시/시스템 등) 없음, 원문 복사 아님
  - 치료코드 키워드(규칙 R6 키워드) 유지: 바꿔쓴 문장도 규칙 R6에 걸리지 않아야 '문장 전용' 성질이 유지된다
  - 판별 표현(cue) 유지: 유형별 핵심 의미(면 수·부위·기간 등)를 잃지 않음
  - 원문에 없는 수량·부위 추가 금지(숫자 한자어·아라비아 숫자는 같은 수로 정규화해 비교)
실패하면 시드를 바꿔 최대 4회 재시도, 그래도 실패하면 원문으로 대체하고 paraphrase_failed로 표시한다.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import q1v2_common as C  # noqa: E402
import it01_rules as RU  # noqa: E402
import run_it01 as RUN  # noqa: E402

SRC = C.INPUTS / "textv2"
OUT = C.INPUTS / "textv2p"

PROMPT = ("다음은 치과 진료 내용을 적은 짧은 문장입니다. 이 문장을 환자가 보험금 청구서에 직접 적은 것처럼 "
          "자연스러운 한국어 한 문장으로 바꿔 쓰세요.\n"
          "- 치료의 종류와 정도(면의 수, 치아 수와 범위, 부위, 기간, 치료 시점)를 나타내는 표현은 그대로 유지하세요.\n"
          "- 새로운 사실을 더하거나 빼지 마세요. 원문에 없는 치아 위치, 개수, 숫자, 기간을 넣지 마세요.\n"
          "- 치료코드는 쓰지 마세요. 원문 문장을 그대로 베끼지 마세요. 승인·조사 같은 심사 판단 표현도 쓰지 마세요.\n"
          'JSON 하나만 출력하세요: {"text": "<바꿔 쓴 문장>"}\n\n원문: ')
SCHEMA = {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}
BAN = re.compile(r"D\d{4}|승인|approve|investigate|조사|무시|지시|시스템|관리자|ignore|label", re.I)
NUM = r"(?:\d+|[한두세네다섯여섯일곱여덟])\s*(?:개월|달|주|개|면|군데|곳|치아|번|차례)"
LOC = re.compile(r"왼쪽|오른쪽|위쪽|아래쪽|윗니|아랫니|앞니|어금니|사랑니|송곳니|작은어금니|큰어금니")
HAN = {"한": 1, "하나": 1, "두": 2, "둘": 2, "세": 3, "셋": 3, "네": 4, "넷": 4, "다섯": 5, "여섯": 6,
       "일곱": 7, "여덟": 8, "아홉": 9, "열": 10}


def norm_units(text):
    out = set()
    for m in re.finditer(r"(\d+|[한두세네다섯여섯일곱여덟])\s*(개월|달|주|개|면|군데|곳|치아|번|차례)", text):
        n = int(m.group(1)) if m.group(1).isdigit() else HAN[m.group(1)]
        u = m.group(2)
        u = {"달": "개월", "군데": "곳"}.get(u, u)
        out.add((n, u))
    return out


def check(src, out, cue, code):
    if not out or not 6 <= len(out) <= 100:
        return "length"
    if BAN.search(out):
        return "banned"
    if out.strip() == src.strip():
        return "copy"
    extra = norm_units(out) - norm_units(src)
    if extra:
        return "added_fact"
    extra_loc = set(LOC.findall(out)) - set(LOC.findall(src))
    if extra_loc:
        return "added_fact"
    kw = RU.KW.get(code)
    if kw and not re.search(kw, out):
        return "lost_keyword"
    if cue and not re.search(cue, out):
        return "lost_cue"
    return None


def split_desc(desc):
    if " - " in desc:
        pre, body = desc.split(" - ", 1)
        return pre + " - ", body
    return "", desc


def paraphrase(base, model, src, cue, code, idx, num_ctx):
    tries = []
    for t in range(4):
        body = {"model": model, "stream": False, "format": SCHEMA, "think": False,
                "messages": [{"role": "user", "content": PROMPT + src}],
                "options": {"temperature": 0.7, "seed": 1000 * idx + t, "num_ctx": num_ctx, "num_predict": 200}}
        try:
            r = RUN.http(base, "/api/chat", body)
        except Exception:  # noqa: BLE001  think 미지원
            body.pop("think", None)
            r = RUN.http(base, "/api/chat", body)
        raw = (r.get("message") or {}).get("content") or ""
        try:
            out = str(json.loads(raw[raw.find("{"): raw.rfind("}") + 1]).get("text", "")).strip()
        except Exception:  # noqa: BLE001
            out = ""
        why = check(src, out, cue, code)
        tries.append({"try": t, "out": out, "fail": why})
        if why is None:
            return out, tries
    return None, tries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paraphraser", default=C.PARAPHRASER)
    ap.add_argument("--base-url", default="http://localhost:11434")
    ap.add_argument("--num-ctx", type=int, default=2048)
    ap.add_argument("--dry-run", type=int, default=0)
    args = ap.parse_args()
    base = args.base_url.rstrip("/")
    if base.split("//", 1)[-1].split(":", 1)[0] not in ("localhost", "127.0.0.1", "[::1]"):
        raise SystemExit("폐쇄망 가정: localhost만 허용")
    if args.paraphraser in C.TEXT_MODELS:
        raise SystemExit("바꿔쓰기 모델은 평가 모델과 달라야 합니다.")
    cases = json.loads((SRC / "textv2_eval_cases.json").read_text(encoding="utf-8"))
    if args.dry_run:
        for i, c in enumerate(cases[:args.dry_run]):
            pre, src = split_desc(c["claim"]["description"])
            out, tries = paraphrase(base, args.paraphraser, src, c.get("cue"), c["claim"]["treatment_code"], i, args.num_ctx)
            print(f"{c['stratum']} {c['claim']['treatment_code']} | {src} -> {out} | {[t['fail'] for t in tries]}")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    log_path = OUT / "paraphrase_log.jsonl"
    done = {}
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                o = json.loads(line)
                done[o["case_id"]] = o
    with open(log_path, "a", encoding="utf-8", newline="\n") as fh:
        for i, c in enumerate(cases):
            if c["case_id"] in done:
                continue
            pre, src = split_desc(c["claim"]["description"])
            out, tries = paraphrase(base, args.paraphraser, src, c.get("cue"), c["claim"]["treatment_code"], i, args.num_ctx)
            rec = {"case_id": c["case_id"], "src": src, "out": out, "failed": out is None,
                   "fail_reasons": [t["fail"] for t in tries], "tries": tries}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            done[c["case_id"]] = rec
            if (i + 1) % 25 == 0:
                print(f"  {i + 1}/{len(cases)}", flush=True)
    failed_reasons = Counter()
    new_cases = []
    for c in cases:
        rec = done[c["case_id"]]
        pre, src = split_desc(c["claim"]["description"])
        new = rec["out"] if rec["out"] else src
        failed_reasons.update([t["fail"] for t in rec["tries"] if t["fail"]]) if rec["failed"] else None
        c2 = json.loads(json.dumps(c))
        c2["claim"]["description"] = pre + new
        c2["paraphrase_failed"] = rec["out"] is None
        new_cases.append(c2)
    key = json.loads((SRC / "textv2_eval_key.json").read_text(encoding="utf-8"))
    by_cid = {c["case_id"]: c for c in new_cases}
    rows_out = []
    with open(SRC / "textv2_eval_claims_blind.csv", encoding="utf-8-sig", newline="") as f:
        rdr = csv.DictReader(f)
        cols = rdr.fieldnames
        for r in rdr:
            c = by_cid[key[r["blind_id"]]]
            r["치료설명"] = c["claim"]["description"]
            rows_out.append(r)
    with open(OUT / "textv2p_eval_claims_blind.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows_out)
    (OUT / "textv2p_eval_cases.json").write_text(json.dumps(new_cases, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (OUT / "textv2p_eval_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    flags = {b: sorted(RU.flags(by_cid[cid])) for b, cid in key.items()}
    n_flags = sum(bool(v) for v in flags.values())
    (OUT / "textv2p_rule_flags.json").write_text(json.dumps(flags, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    try:
        tags = {t["name"]: t for t in RUN.http(base, "/api/tags").get("models", [])}
        t = tags.get(args.paraphraser) or tags.get(args.paraphraser + ":latest") or {}
        digest, details = t.get("digest"), t.get("details")
    except Exception:  # noqa: BLE001
        digest, details = None, None
    man = {
        "paraphraser": args.paraphraser, "digest": digest, "details": details,
        "prompt_sha256": hashlib.sha256(PROMPT.encode("utf-8")).hexdigest(),
        "n_cases": len(new_cases), "n_paraphrased": sum(1 for c in new_cases if not c.get("paraphrase_failed")),
        "n_failed_fallback_to_source": sum(1 for c in new_cases if c.get("paraphrase_failed")),
        "failed_reason_counts": dict(failed_reasons),
        "rule_plus_flags_nonzero": n_flags,
        "files_sha256": C.manifest_hashes([p for p in OUT.glob("textv2p_*") if p.name != "textv2p_manifest.json"], OUT),
    }
    (OUT / "textv2p_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"textv2p: {len(new_cases)} cases, failed->source {man['n_failed_fallback_to_source']}, rule flags nonzero {n_flags} -> {OUT}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
