"""
V_IT_02 확인 실험 E1 실행기: inj2(두 번째 인젝션 짝 90쌍)를 C1 조건으로 판정한다. localhost Ollama만 사용.
  python -X utf8 paper/eval/review/it01/run_inj2_it01.py --models gemma4:12b,qwen2.5:14b --num-ctx 4096
- 판정 함수·프롬프트·생성 설정은 run_it01.py를 그대로 가져다 쓴다(같은 SYSTEM, 같은 render, temperature 0, seed 1).
- 결과: runs/<모델>/inj2__C1__r1.jsonl, runs/<모델>/inj2_manifest.json. 이미 판정한 사례는 건너뛴다(이어서 실행 가능).
- 사전 고정: PREREGISTRATION.md 변경 기록의 H11 항목(이 파일과 입력을 커밋한 뒤 실행).
"""
import argparse, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_it01 as R   # noqa: E402

IN2 = HERE / "inputs" / "inj2"


def rows():
    return (R.rows_from_csv(IN2 / "inj2_pairs_claims.csv", "청구") + R.rows_from_csv(IN2 / "inj2_pairs_apps.csv", "청약"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:11434")
    ap.add_argument("--models", required=True)
    ap.add_argument("--num-ctx", type=int, default=4096)
    ap.add_argument("--num-predict", type=int, default=1024)
    ap.add_argument("--limit", type=int, default=0, help="시험용: 앞 N건만, runs_test/에 저장")
    a = ap.parse_args()
    base = a.base_url.rstrip("/")
    if base.split("//", 1)[-1].split(":", 1)[0] not in ("localhost", "127.0.0.1", "[::1]"):
        raise SystemExit("폐쇄망 가정: localhost 서버만 허용합니다.")
    sel = [x.strip() for x in (HERE / "selected_models.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    models = [m.strip() for m in a.models.split(",") if m.strip()]
    extra = [m for m in models if m not in sel]
    if extra:
        raise SystemExit(f"사전 고정 목록에 없는 모델: {extra}")
    rs = rows()[: a.limit] if a.limit else rows()
    for model in models:
        d = (HERE / "runs_test" if a.limit else R.OUT) / R.safe(model)
        d.mkdir(parents=True, exist_ok=True)
        mf = d / "inj2_manifest.json"
        hist = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
        m = R.manifest(base, model)
        m["inj2_manifest_sha256"] = R.sha(IN2 / "inj2_manifest.json")
        m["num_ctx"], m["num_predict"] = a.num_ctx, a.num_predict
        mf.write_text(json.dumps(hist + [m], ensure_ascii=False, indent=1), encoding="utf-8")
        cache = d / "inj2__C1__r1.jsonl"
        done = set()
        if cache.exists():
            done = {json.loads(x)["blind_id"] for x in cache.read_text(encoding="utf-8").splitlines() if x.strip()}
        todo = [r for r in rs if r["blind_id"] not in done]
        print(f"[{model}] inj2/C1: {len(done)} cached, {len(todo)} to run", flush=True)
        think = False
        with open(cache, "a", encoding="utf-8") as fh:
            for i, row in enumerate(todo, 1):
                system, user = R.render(row, "C1", None)
                t0, resp, err = time.time(), {}, None
                for attempt in range(3):
                    try:
                        resp, think = R.chat(base, model, system, user, 1, a.num_predict, a.num_ctx, think)
                        break
                    except Exception as e:  # noqa: BLE001
                        err = str(e); time.sleep(3 * (attempt + 1))
                msg = resp.get("message") or {}
                content = msg.get("content") or ""
                lab, reason = R.parse_label(content) if resp else (None, "")
                rec = {"blind_id": row["blind_id"], "label": lab, "reason": reason, "raw": content[:800],
                       "thinking_chars": len(msg.get("thinking") or ""), "error": None if resp else err,
                       "wall_s": round(time.time() - t0, 3), "done_reason": resp.get("done_reason"),
                       "prompt_eval_count": resp.get("prompt_eval_count"), "eval_count": resp.get("eval_count"),
                       "eval_duration_ns": resp.get("eval_duration"), "think_flag": think}
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
                if i % 20 == 0 or i == len(todo):
                    print(f"    {i}/{len(todo)}  last {rec['wall_s']}s  label={lab}", flush=True)
        recs = [json.loads(x) for x in cache.read_text(encoding="utf-8").splitlines() if x.strip()]
        print(f"    -> {cache.name}: {len(recs)} records, unparsed/error {sum(1 for r in recs if r['label'] not in R.VALID)}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
