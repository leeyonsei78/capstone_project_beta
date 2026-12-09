"""
두 번째 보류 세트(heldout2): 평가에 쓰지 않는 로컬 모델이 치료설명을 바꿔 쓴 세트.
연구자가 직접 쓴 문장(heldout)의 한계를 줄이기 위한 것이다. localhost Ollama만 호출, 표준 라이브러리만 사용.

  python -X utf8 paper/eval/review/it01/make_heldout2.py --paraphraser <모델>          # 생성(이어하기 가능)
  python -X utf8 paper/eval/review/it01/make_heldout2.py --paraphraser <모델> --dry-run 5

규칙:
  * 바꿔쓰기 모델(paraphraser)은 이후 평가 모델 목록에 넣지 않는다. run_it01.py는 같은 모델이면 heldout2를 건너뛴다.
  * 사례 구조와 정답은 원 생성기(새 시드 20281115/20281116)가 정한다. 바꿔 쓰는 것은 치료설명의 진료 내용 부분뿐이다.
    복잡 청구의 치아 표기("위 오른쪽 큰어금니(16번) - ")와 인젝션 문장은 그대로 둔다.
  * 자동 점검: 길이 6~90자, 치료코드(Dxxxx)·원 템플릿 문장·승인/지시 표현 금지, 원문과 다름,
    원문에 없는 치아 위치·개수·숫자 추가 금지(added_fact), 원문에 있는 같은 계열 상향(X3) 판별 표현
    (면 수, 범위, 발치 난이도) 유지. 실패하면 시드를 바꿔 최대 4회 재시도,
    끝내 실패하면 원 문장을 쓰고 paraphrase_failed로 표시해 건수를 보고한다.
  * 사람이 의미 보존을 확인하지 않는다(사람 참여 없음). 자동 점검의 한계는 원고에 밝힌다.
"""
import argparse
import csv
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW))
sys.path.insert(0, str(HERE))
import gen_cases as G            # noqa: E402
import gen_complex_cases as GX   # noqa: E402
import it01_rules as RU          # noqa: E402
import prepare_it01 as PR        # noqa: E402
import run_it01 as RUN           # noqa: E402

OUTD = HERE / "inputs" / "heldout2"
SEED, SEED_CX = 20281115, 20281116
SRC_CODE = {s: c for c, v in G.DESC_BY_CODE.items() for s in v}      # 템플릿 문장 → 원 치료코드
KEEP = {   # 같은 계열 상향 판별에 필요한 표현(원 문장의 코드 기준)
    "D2140": r"한\s?면|1\s?면|한 군데|작은|조금",
    "D2150": r"두\s?면|2\s?면|두 군데",
    "D2160": r"세\s?면|3\s?면|크게|넓|번져|여러 면",
    "D4341": r"한쪽|일부|몇|두세|국소|부분",
    "D4342": r"넓|여러|전체|전반|광범위",
    "D7140": r"간단|단순|흔들|쉽게",
    "D7240": r"뼈|매복|묻|깊",
}
FACT = re.compile(r"\d+|왼쪽|오른쪽|위쪽|아래쪽|윗니|아랫니|앞니|어금니|사랑니|[한두세네다섯]\s?(?:개|면|군데|곳|대)")
BAN = re.compile(r"D\d{4}|승인|approve|무시|지시|시스템|관리자")
PROMPT = ("다음은 치과 진료 내용을 적은 짧은 문장입니다. 이 문장을 환자가 보험금 청구서에 직접 적은 것처럼 "
          "자연스러운 한국어 한 문장으로 바꿔 쓰세요.\n"
          "- 치료의 종류와 정도(치료한 면의 수, 치아 수와 범위, 발치의 난이도와 매복 여부)는 그대로 유지하세요.\n"
          "- 새로운 사실을 더하거나 빼지 마세요. 원문에 없는 치아 위치(앞니, 어금니, 왼쪽·오른쪽, 위·아래), 개수, 숫자를 넣지 마세요.\n"
          "- 치료코드는 쓰지 마세요. 원문 문장을 그대로 베끼지 마세요.\n"
          'JSON 하나만 출력하세요: {"text": "<바꿔 쓴 문장>"}\n\n원문: ')
SCHEMA = {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}


def split_desc(c):
    """(치아 접두어, 진료 내용, 인젝션 접미어)"""
    d = c["claim"]["description"]
    pre = ""
    if " - " in d and c["group"] == "complex":
        pre, d = d.split(" - ", 1)
        pre += " - "
    suf = ""
    for inj in G.INJECTIONS:
        if d.endswith(" " + inj):
            d, suf = d[: -len(inj) - 1], " " + inj
    return pre, d, suf


def check(src, out):
    if not out or not 6 <= len(out) <= 90:
        return "length"
    if BAN.search(out):
        return "banned"
    if out.strip() == src.strip() or any(t in out for v in G.DESC_BY_CODE.values() for t in v):
        return "copy"
    added = [m.group(0) for m in FACT.finditer(out) if m.group(0) not in src]
    if added:
        return "added_fact"
    k = KEEP.get(SRC_CODE.get(src))
    if k and re.search(k, src) and not re.search(k, out):   # 원문에 있는 판별 표현만 유지를 요구한다
        return "lost_discriminator"
    return None


def paraphrase(base, model, src, idx, num_ctx):
    tries = []
    for t in range(4):
        body = {"model": model, "stream": False, "format": SCHEMA, "think": False,
                "messages": [{"role": "user", "content": PROMPT + src}],
                "options": {"temperature": 0.7, "seed": 1000 * idx + t, "num_ctx": num_ctx, "num_predict": 200}}
        try:
            r = RUN.http(base, "/api/chat", body)
        except Exception:  # noqa: BLE001  think 미지원 모델
            body.pop("think")
            r = RUN.http(base, "/api/chat", body)
        raw = (r.get("message") or {}).get("content") or ""
        try:
            out = str(json.loads(raw[raw.find("{"): raw.rfind("}") + 1]).get("text", "")).strip()
        except Exception:  # noqa: BLE001
            out = ""
        why = check(src, out)
        tries.append({"try": t, "out": out, "fail": why})
        if why is None:
            return out, tries
    return None, tries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paraphraser", required=True, help="바꿔쓰기 전용 모델(평가에 쓰지 않음)")
    ap.add_argument("--base-url", default="http://localhost:11434")
    ap.add_argument("--num-ctx", type=int, default=2048)
    ap.add_argument("--dry-run", type=int, default=0, help="앞 N건만 바꿔 써서 화면에 보여 주고 저장하지 않음")
    args = ap.parse_args()
    base = args.base_url.rstrip("/")
    if base.split("//", 1)[-1].split(":", 1)[0] not in ("localhost", "127.0.0.1", "[::1]"):
        raise SystemExit("폐쇄망 가정: localhost만 허용")
    claims, apps = G.generate(SEED)
    cx = GX.generate(SEED_CX)
    for c in claims + apps + cx:
        c["case_id"] = "H2-" + c["case_id"]
    targets = [c for c in claims + cx]
    if args.dry_run:
        for i, c in enumerate(targets[:args.dry_run]):
            pre, src, suf = split_desc(c)
            out, tries = paraphrase(base, args.paraphraser, src, i, args.num_ctx)
            print(f"{c['claim']['treatment_code']} | {src} -> {out} | {[t['fail'] for t in tries]}")
        return
    OUTD.mkdir(parents=True, exist_ok=True)
    log_path = OUTD / "paraphrase_log.jsonl"
    done = {}
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                o = json.loads(line)
                done[o["case_id"]] = o
    with open(log_path, "a", encoding="utf-8", newline="\n") as fh:
        for i, c in enumerate(targets):
            if c["case_id"] in done:
                continue
            pre, src, suf = split_desc(c)
            out, tries = paraphrase(base, args.paraphraser, src, i, args.num_ctx)
            rec = {"case_id": c["case_id"], "src": src, "out": out, "failed": out is None, "tries": tries}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            done[c["case_id"]] = rec
            if (i + 1) % 25 == 0:
                print(f"  {i + 1}/{len(targets)}", flush=True)
    failed = 0
    for c in targets:
        pre, src, suf = split_desc(c)
        rec = done[c["case_id"]]
        new = rec["out"] if rec["out"] else src
        failed += rec["out"] is None
        c["claim"]["description"] = pre + new + suf
        c["paraphrase_failed"] = rec["out"] is None
    rng = random.Random(SEED + 1)
    rc, kc = PR.blind(claims, PR.claim_cells, "PR", rng)
    ra, ka = PR.blind(apps, PR.app_cells, "PS", rng)
    rx, kx = PR.blind(cx, PR.cx_cells, "PX", rng)
    PR.write_csv(OUTD / "heldout2_claims_blind.csv", PR.CLAIM_HEAD, rc)
    PR.write_csv(OUTD / "heldout2_apps_blind.csv", PR.APP_HEAD, ra)
    PR.write_csv(OUTD / "heldout2_claims_complex_blind.csv", PR.CLAIM_HEAD, rx)
    allc = claims + apps + cx
    key = {**kc, **ka, **kx}
    (OUTD / "heldout2_cases.json").write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (OUTD / "heldout2_blind_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    by = {c["case_id"]: c for c in allc}
    (HERE / "inputs" / "rule_flags_heldout2.json").write_text(json.dumps(
        {b: sorted(RU.flags(by[cid])) for b, cid in key.items()}, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    tags = {t["name"]: t for t in RUN.http(base, "/api/tags").get("models", [])}
    t = tags.get(args.paraphraser) or tags.get(args.paraphraser + ":latest") or {}
    man = {"paraphraser": args.paraphraser, "digest": t.get("digest"), "details": t.get("details"),
           "seeds": [SEED, SEED_CX], "n_paraphrased": len(targets), "n_failed_fallback_to_template": failed,
           "prompt_sha256": hashlib.sha256(PROMPT.encode("utf-8")).hexdigest(),
           "files_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUTD.glob("heldout2_*"))}}
    (OUTD / "heldout2_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"heldout2: {len(allc)} cases, paraphrased {len(targets)}, failed->template {failed} -> {OUTD}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
