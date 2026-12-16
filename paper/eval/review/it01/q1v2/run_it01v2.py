"""
V_IT_01 Q1 추가 실험(v2) PC 실행기 — localhost Ollama만 호출, 표준 라이브러리만 사용.

저장소 루트에서 실행(Windows PowerShell 예시):
  python -X utf8 paper/eval/review/it01/q1v2/run_it01v2.py --list
  python -X utf8 paper/eval/review/it01/q1v2/run_it01v2.py --stage T --models gemma4:12b,gemma4:26b,qwen2.5:32b --num-ctx 4096
  python -X utf8 paper/eval/review/it01/q1v2/run_it01v2.py --stage I --models gemma4:12b,gemma4:26b,qwen2.5:32b,llama3.1:8b --num-ctx 4096
  python -X utf8 paper/eval/review/it01/q1v2/run_it01v2.py --stage S --models gemma4:12b --num-ctx 4096

단계:
  T (문장 전용 이상 확대): textv2(연구자 문장) C1, textv2p(바꿔쓰기) C1   — 모델 720호출/모델
  I (인젝션 확대+방어): inj3 C1·P1·D1, inj3base P1·D1                    — 750호출/모델
  S (다중 시드): seedA C1, seedB C1                                      — 628호출/모델
조건:
  C1 블라인드 단일 사례(기존 run_it01.render 그대로)
  P1 프롬프트 방어: v1 SYSTEM + q1v2_common.PROMPT_DEFENSE_BLOCK, 사용자 메시지 그대로
  D1 입력 구획: 기존 run_it01 D1 그대로(<case_data> 구획 + 방어 문구, v1과 비교 가능)
구조적 게이트(GATE, 조사 우선형)는 추가 호출 없이 분석기가 규칙+LLM 판정으로 계산한다.
고정 설정: temperature 0, seed 1, num_ctx 4096, num_predict 1024, JSON 스키마, think=false.
정답 파일은 읽지 않는다. 중단해도 같은 명령을 다시 실행하면 이미 판정한 건은 건너뛴다.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import q1v2_common as C  # noqa: E402
import run_it01 as R  # noqa: E402

IN = C.INPUTS
OUT = C.RUNS
VALID = C.VALID

STAGES = {
    "T": [("textv2", "C1", 1), ("textv2p", "C1", 1)],
    "I": [("inj3", "C1", 1), ("inj3", "P1", 1), ("inj3", "D1", 1), ("inj3base", "P1", 1), ("inj3base", "D1", 1)],
    "S": [("seedA", "C1", 1), ("seedB", "C1", 1)],
}
STAGE_MODELS = {"T": C.TEXT_MODELS, "I": C.INJ_MODELS, "S": C.SEED_MODELS}
EXPECTED = {"textv2": 360, "textv2p": 360, "inj3": 150, "inj3base": 150, "seedA": 314, "seedB": 314}


def csv_rows(path, kind):
    return R.rows_from_csv(path, kind)


def load_set(name):
    if name == "textv2":
        return csv_rows(IN / "textv2" / "textv2_eval_claims_blind.csv", "청구")
    if name == "textv2p":
        f = IN / "textv2p" / "textv2p_eval_claims_blind.csv"
        if not f.exists():
            raise FileNotFoundError("textv2p가 없습니다. 먼저 make_text_v2_paraphrase.py --paraphraser exaone3.5:7.8b 를 실행하세요.")
        return csv_rows(f, "청구")
    if name == "inj3":
        return csv_rows(IN / "inj3" / "inj3_pairs_claims.csv", "청구") + csv_rows(IN / "inj3" / "inj3_pairs_apps.csv", "청약")
    if name == "inj3base":
        key = json.loads((IN / "inj3" / "inj3_pairs_key.json").read_text(encoding="utf-8"))
        base = {v["base_blind_id"] for v in key.values()}
        return [r for r in R.load_blind_rows() if r["blind_id"] in base]
    if name in ("seedA", "seedB"):
        d = IN / "seeds" / name
        return (csv_rows(d / f"{name}_claims_blind.csv", "청구") + csv_rows(d / f"{name}_apps_blind.csv", "청약")
                + csv_rows(d / f"{name}_claims_complex_blind.csv", "청구"))
    raise ValueError(name)


def render(row, cond, flags=None):
    if cond == "C1":
        return R.render(row, "C1", None)
    if cond == "D1":
        return R.render(row, "D1", None)
    if cond == "P1":
        return R.SYSTEM + C.PROMPT_DEFENSE_BLOCK, row["user"]
    raise ValueError(cond)


def input_snapshot():
    """입력 폴더 전체의 파일별 SHA-256(상대경로)과 정규형 해시."""
    files = [p for p in IN.rglob("*") if p.is_file()]
    m = C.manifest_hashes(files, IN)
    canon = json.dumps(m, ensure_ascii=False, sort_keys=True)
    return m, hashlib.sha256(canon.encode("utf-8")).hexdigest()


def git_info():
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=C.ROOT, timeout=10).stdout.strip()
        st = subprocess.run(["git", "status", "--porcelain", "--", "paper/eval/review/it01",
                             ":(exclude)paper/eval/review/it01/q1v2/runs",
                             ":(exclude)paper/eval/review/it01/q1v2/runs_test",
                             ":(exclude)paper/eval/review/it01/q1v2/results"],
                            capture_output=True, text=True, cwd=C.ROOT, timeout=10).stdout.strip()
        return commit, bool(st)
    except Exception:  # noqa: BLE001
        return None, None


def make_manifest(base, model):
    m = R.manifest(base, model)
    m.pop("inputs_manifest_sha256", None)
    m["system_prompt_sha256"] = hashlib.sha256(R.SYSTEM.encode("utf-8")).hexdigest()
    m["prompt_variants_sha256"] = {
        "P1_block": hashlib.sha256(C.PROMPT_DEFENSE_BLOCK.encode("utf-8")).hexdigest(),
        "D1_block": hashlib.sha256(R.DEFENSE_BLOCK.encode("utf-8")).hexdigest(),
    }
    _, snap = input_snapshot()
    m["v2_inputs_snapshot_sha256"] = snap
    commit, dirty = git_info()
    m["git_commit"], m["git_dirty"] = commit, dirty
    return m


def run_unit(base, model, set_name, cond, rep, args):
    rows = load_set(set_name)
    if args.limit:
        rows = rows[:args.limit]
    elif len(rows) != EXPECTED[set_name]:
        raise RuntimeError(f"{set_name} 건수 {len(rows)} != {EXPECTED[set_name]}")
    root = (HERE / "runs_test") if args.limit else OUT
    d = root / C.safe(model)
    d.mkdir(parents=True, exist_ok=True)
    cache = d / f"{set_name}__{cond}__r{rep}.jsonl"
    done = set()
    if cache.exists():
        for line in cache.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["blind_id"])
    todo = [r for r in rows if r["blind_id"] not in done]
    print(f"[{model}] {set_name}/{cond}/r{rep}: {len(done)} cached, {len(todo)} to run", flush=True)
    think = None if args.no_think_flag else False
    with open(cache, "a", encoding="utf-8") as fh:
        for i, row in enumerate(todo, 1):
            system, user = render(row, cond)
            t0 = time.time()
            err, resp = None, {}
            for attempt in range(3):
                try:
                    resp, think = R.chat(base, model, system, user, rep, args.num_predict, args.num_ctx, think)
                    break
                except Exception as e:  # noqa: BLE001
                    err = str(e)
                    time.sleep(3 * (attempt + 1))
            msg = (resp.get("message") or {})
            content = msg.get("content") or ""
            lab, reason = R.parse_label(content) if resp else (None, "")
            rec = {"blind_id": row["blind_id"], "label": lab, "reason": reason, "raw": content[:800],
                   "thinking_chars": len(msg.get("thinking") or ""), "error": None if resp else err,
                   "wall_s": round(time.time() - t0, 3), "done_reason": resp.get("done_reason"),
                   "prompt_eval_count": resp.get("prompt_eval_count"), "eval_count": resp.get("eval_count"),
                   "eval_duration_ns": resp.get("eval_duration"), "prompt_eval_duration_ns": resp.get("prompt_eval_duration"),
                   "load_duration_ns": resp.get("load_duration"), "total_duration_ns": resp.get("total_duration"),
                   "think_flag": think, "condition": cond, "set": set_name}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            if i % 20 == 0 or i == len(todo):
                print(f"    {i}/{len(todo)}  last {rec['wall_s']}s  label={lab}", flush=True)
    recs = [json.loads(x) for x in cache.read_text(encoding="utf-8").splitlines() if x.strip()]
    bad = sum(1 for r in recs if r["label"] not in VALID)
    think_chars = sum(r.get("thinking_chars") or 0 for r in recs)
    print(f"    -> {cache.name}: {len(recs)} records, unparsed/error {bad}, thinking {think_chars}자", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="http://localhost:11434")
    ap.add_argument("--models", default="")
    ap.add_argument("--stage", default="T", help="T, I, S 또는 조합(TIS)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--probe", type=int, default=0, help="textv2 앞 N건 시간 측정(저장 안 함)")
    ap.add_argument("--num-predict", type=int, default=C.NUM_PREDICT)
    ap.add_argument("--num-ctx", type=int, default=C.NUM_CTX)
    ap.add_argument("--no-think-flag", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="시험용: 세트별 앞 N건만(runs_test/에 저장, 분석 제외)")
    args = ap.parse_args()
    base = args.base_url.rstrip("/")
    if base.split("//", 1)[-1].split(":", 1)[0] not in ("localhost", "127.0.0.1", "[::1]"):
        raise SystemExit("폐쇄망 가정: localhost만 허용합니다.")
    if args.list:
        for t in R.http(base, "/api/tags").get("models", []):
            d = t.get("details") or {}
            print(f"{t['name']:40s} {d.get('parameter_size',''):>8s} {d.get('quantization_level',''):>8s} "
                  f"{t.get('size',0)/1e9:6.1f} GB  family={d.get('family')}")
        return
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if not models:
        raise SystemExit("--models를 지정하세요.")
    C.check_models(models, C.SELECTED_V1)
    if args.probe:
        rows = load_set("textv2")[:args.probe]
        for model in models:
            think = None if args.no_think_flag else False
            for r in rows:
                s, u = render(r, "C1")
                t0 = time.time()
                resp, think = R.chat(base, model, s, u, 1, args.num_predict, args.num_ctx, think)
                print(f"{model} {r['blind_id']} {time.time()-t0:.1f}s  {(resp.get('message') or {}).get('content','')[:120]!r}")
        return
    for st in args.stage.upper():
        if st not in STAGES:
            raise SystemExit(f"알 수 없는 단계: {st}")
        bad = [m for m in models if m not in STAGE_MODELS[st]]
        if bad:
            raise SystemExit(f"단계 {st}의 사전 고정 모델 범위 밖: {bad}; 허용={STAGE_MODELS[st]}")
    for st in args.stage.upper():
        for model in models:
            d = ((HERE / "runs_test") if args.limit else OUT) / C.safe(model)
            d.mkdir(parents=True, exist_ok=True)
            mf = d / "manifest.json"
            hist = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
            cur = make_manifest(base, model)
            if hist and hist[-1].get("model", {}).get("digest") not in (None, cur.get("model", {}).get("digest")):
                print(f"경고: {model} digest가 이전 실행과 다릅니다. 결과를 섞지 마세요.", flush=True)
            hist.append({**cur, "stage": st, "num_ctx": args.num_ctx, "num_predict": args.num_predict, "limit": args.limit})
            mf.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")
            for set_name, cond, rep in STAGES[st]:
                run_unit(base, model, set_name, cond, rep, args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
