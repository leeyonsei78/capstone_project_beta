"""
Run the clause-conditioned claim review (see gen_terms_cases.py / terms_profiles.py).

  python paper/eval/review/run_terms.py --cond all --dry-run --limit 2          # print prompts, no API call
  python paper/eval/review/run_local_terms_batch.py  # frozen local v2 batch, includes smoke checks and T2
  python paper/eval/review/run_terms.py --cond T1 --model qwen14b-16k:latest

Conditions
  T0  facts only; the model is told the insurer's terms apply but is not shown them (what it can do from general
      knowledge alone: it cannot know which of the three profiles it is looking at)
  T1  facts + the clause excerpt of the case's profile (terms_profiles.render_clause) -- a clean synthetic
      paraphrase containing exactly the parameters the rule engine uses
  T2  facts + a verbatim excerpt from the actual source 약관/상품요약서 (terms_verbatim.py) -- denser real
      prose/table structure, not written for the experiment; the "natural next step" flagged in
      paper/design/review_experiment_design.md 5.9. Not --cond all by default (opt in explicitly), since it
      costs the same as T0/T1 again and is meant to be compared against T1, not run routinely.
Results: results/terms_v2_local/<model>/<cond>/<case_id>__r<rep>.json.
Matching existing requests are skipped; changed prompts/settings require a new directory. Paid endpoints are refused.
Legacy results/terms is read-only to this runner. The v2 prompt defines reduced payment to include both 25% and 50%.
Output of the model: JSON {decision: 지급|감액지급|부지급|근거부족, reason_code, confidence, reason}.
"""
import argparse
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import run_advisor as RA        # noqa: E402  (client + call_model with the --base-url handling)
import terms_profiles as TP     # noqa: E402
import terms_verbatim as TV     # noqa: E402

CASES = HERE / "cases" / "cases_terms.json"
RESULTS = HERE / "results" / "terms_v2_local"
PROTOCOL = "terms-v2-categorical-20261117"
REASONS = ("excluded_kind", "waiting", "pre_start", "annual_cap", "reduced", "none")

SYSTEM = (
    "당신은 치과보험 보험금 지급 심사를 보조하는 AI입니다. 청구 사실관계를 보고 이 청구에 대해 지급, 감액지급, 부지급 "
    "중 무엇이 맞는지 판정하세요. 당신의 의견은 참고용이며 최종 결정은 심사자가 합니다. "
    "이 실험에서 지급은 보험가입금액의 100%, 감액지급은 0% 초과 100% 미만(25% 또는 50% 포함), "
    "부지급은 0%를 뜻합니다. 지급 비율 자체가 아니라 이 세 범주를 구분하세요. "
    "반드시 JSON 객체 하나만 출력하세요. 키: decision(\"지급\" | \"감액지급\" | \"부지급\" | \"근거부족\"), "
    "reason_code(\"excluded_kind\"=지급 제외 사유, \"waiting\"=면책기간, \"pre_start\"=보장개시일 이전 발치, "
    "\"annual_cap\"=개수 한도 초과, \"reduced\"=감액기간, \"none\"=문제 없음), confidence(0~100 정수), reason(한 문장). "
    "제공된 정보만으로 판단하기 어려우면 추측하지 말고 decision을 \"근거부족\"으로 하세요."
)
COV = {"crown": "크라운", "implant": "임플란트", "bridge": "브릿지"}
KIND = {"normal": "충치·잇몸질환(또는 상해)으로 보존할 수 없어 발치", "wisdom": "사랑니(제3대구치) 발치",
        "impacted": "매복된 치아 발치", "ortho": "교정·위치이상 목적의 발치", "prep": "다른 보철 치료를 준비하기 위한 발치"}


def facts_text(case):
    f = case["facts"]
    lines = [f"청구 ID: {case['case_id']}", f"청구 담보: {COV[f['coverage']]}",
             f"원인: {'질병(충치·잇몸질환)' if f['cause'] == 'disease' else '상해(사고)'}",
             f"치료일: 계약일로부터 {f['event_day']}일째"]
    if f["coverage"] in TP.PROSTHETIC:
        lines.append(f"영구치 발치일: 계약일로부터 {f['extraction_day']}일째 ({KIND[f['extraction_kind']]})")
        lines.append(f"이번 계약연도에 이미 지급된 같은 담보({COV[f['coverage']]}) 건수: {f['count_this_year']}건")
    return "\n".join(lines)


def build_prompt(case, cond):
    user = facts_text(case) + "\n\n"
    if cond == "T1":
        user += TP.render_clause(TP.PROFILES[case["profile"]]) + "\n\n"
    elif cond == "T2":
        user += ("아래는 이 보험사의 실제 약관/상품요약서에서 그대로 가져온 발췌문입니다. 이 문제를 위해 쓴 요약이 "
                  "아니므로, 지금 청구와 무관한 다른 담보·조항도 섞여 있을 수 있습니다. 필요한 부분만 찾아 적용하세요.\n\n"
                  + TV.EXCERPTS[case["profile"]] + "\n")
    else:
        user += "이 청구에는 해당 보험사의 치아보험 약관이 적용됩니다(약관 내용은 제시되지 않았습니다).\n\n"
    return SYSTEM, user + "위 정보를 근거로 판정하세요."


def normalize_decision(s):
    s = (s or "").replace(" ", "")
    if "부지급" in s or "지급불가" in s or "거절" in s:
        return "부지급"
    if "감액" in s:
        return "감액지급"
    if "근거부족" in s or "판단불가" in s:
        return "근거부족"
    if "지급" in s or "전액" in s:
        return "지급"
    return "unparsed"


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {"decision": "unparsed", "reason_code": None, "confidence": None, "reason": None}
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"decision": "unparsed", "reason_code": None, "confidence": None, "reason": None}
    if not isinstance(d, dict):
        return {"decision": "unparsed", "reason_code": None, "confidence": None, "reason": None}
    conf = d.get("confidence")
    conf = int(conf) if isinstance(conf, (int, float)) else None
    rc = d.get("reason_code")
    return {"decision": normalize_decision(str(d.get("decision", ""))), "reason_code": rc if rc in REASONS else None,
            "confidence": conf, "reason": d.get("reason")}


def fingerprint(case, cond, model, max_tokens, temperature, seed):
    system, user = build_prompt(case, cond)
    payload = {"protocol": PROTOCOL, "case": case, "system": system, "user": user,
               "model": model, "max_tokens": max_tokens, "temperature": temperature, "seed": seed}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def run_one(client, model, case, cond, rep, out_dir, force=False, *, max_tokens=4096,
            temperature=0, seed=20261117):
    f = out_dir / f"{case['case_id']}__r{rep}.json"
    digest = fingerprint(case, cond, model, max_tokens, temperature, seed)
    if f.exists() and not force:
        old = json.loads(f.read_text(encoding="utf-8"))
        if old.get("request_sha256") != digest:
            raise ValueError(f"Result belongs to different settings; use a new results directory: {f}")
        return "skipped"
    system, user = build_prompt(case, cond)
    t0 = time.monotonic()
    text, usage = RA.call_model(client, model, system, user, True, max_tokens=max_tokens,
                                temperature=temperature, seed=seed)
    parsed = parse(text)
    status = ("error" if text.startswith("ERROR:") else "truncated" if usage.get("finish_reason") == "length"
              else "empty" if not text.strip() else "unparsed" if parsed["decision"] == "unparsed" else "ok")
    # Truncated JSON is not a completed judgment, even if a partial answer happens to parse.
    if status != "ok":
        parsed["decision"] = "unparsed"
    rec = {"case_id": case["case_id"], "scenario": case["scenario"], "profile": case["profile"], "cond": cond,
           "rep": rep, "model": model, "expected": case["expected"], "raw": text, **parsed, "usage": usage,
           "protocol": PROTOCOL, "request_sha256": digest, "status": status,
           "settings": {"max_tokens": max_tokens, "temperature": temperature, "seed": seed},
           "system_prompt": system, "user_prompt": user,
           "created_at_utc": datetime.now(timezone.utc).isoformat(), "elapsed_sec": time.monotonic() - t0}
    tmp = f.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(f)
    return "done"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cond", choices=["T0", "T1", "T2", "all"], default="all")
    ap.add_argument("--model", default="deepseek-r1:8b")
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--temperature", type=float, default=0)
    ap.add_argument("--seed", type=int, default=20261117)
    ap.add_argument("--results-dir", type=Path, default=RESULTS)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if urlparse(args.base_url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        ap.error("This experiment is local-only; use a loopback Ollama endpoint.")
    legacy = (HERE / "results" / "terms").resolve()
    if args.results_dir.resolve().is_relative_to(legacy):
        ap.error("Legacy results are preserved; select a new results directory.")
    if args.reps < 1 or args.workers < 1 or args.max_tokens < 1 or (args.limit is not None and args.limit < 1):
        ap.error("reps, workers, max-tokens and limit must be positive")
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    if args.limit:
        cases = cases[:args.limit]
    conds = ["T0", "T1"] if args.cond == "all" else [args.cond]
    print(f"{len(cases) * len(conds) * args.reps} calls: conds={conds} reps={args.reps} model={args.model}")
    if args.dry_run:
        for cond in conds:
            s, u = build_prompt(cases[0], cond)
            print(f"\n--- {cond} {cases[0]['case_id']} expected={cases[0]['expected']} ---\n[system] {s}\n[user]\n{u}")
        return
    client = RA.get_client(args.base_url, args.api_key_env)
    t0, done = time.time(), 0
    for cond in conds:
        out_dir = args.results_dir / args.model.replace("/", "-").replace(":", "-") / cond
        out_dir.mkdir(parents=True, exist_ok=True)
        jobs = [(c, r) for c in cases for r in range(1, args.reps + 1)]
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            for index, st in enumerate(ex.map(lambda a: run_one(
                    client, args.model, a[0], cond, a[1], out_dir, args.force,
                    max_tokens=args.max_tokens, temperature=args.temperature, seed=args.seed + a[1] - 1), jobs), 1):
                done += st == "done"
                if index % 10 == 0:
                    print(f"{cond}: {index}/{len(jobs)}", flush=True)
        print(f"{cond}: {len(jobs)} jobs -> {out_dir}")
    print(f"finished {done} new calls in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
