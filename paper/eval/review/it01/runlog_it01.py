"""
V_IT_01 실행 기록 인벤토리. 모델 호출 없음, 표준 라이브러리만 사용. 저장소 루트에서:
  python -X utf8 paper/eval/review/it01/runlog_it01.py      # results/run_inventory.{md,json}

runs/<모델>/ 아래 실행 원문(jsonl)과 manifest.json을 읽어 다음을 기록한다.
  * 실행 환경: 실행 시각, OS, Python, Ollama 버전, GPU, 모델 digest·양자화, git 커밋·dirty, 입력 해시, 설정
  * 단위(세트×조건×반복)별: 건수, 판정 불가(파싱 실패·오류), 사고 출력 글자 수 합, 건당 시간 중앙값, 파일 SHA-256
심사자는 이 표의 SHA-256으로 저장소의 실행 원문이 분석에 쓰인 파일과 같은지 확인할 수 있다.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS, OUT = HERE / "runs", HERE / "results"
VALID = ("approve", "investigate")
EXPECTED = {"dev": 314, "heldout": 314, "heldout2": 314, "inj": 90, "injbase": 90}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    inv = {"inputs_manifest_sha256": sha(HERE / "inputs" / "inputs_manifest.json"), "models": {}}
    L = ["# V_IT_01 실행 인벤토리 (자동 생성: runlog_it01.py)", "",
         f"입력 매니페스트 SHA-256: `{inv['inputs_manifest_sha256']}`", ""]
    for md in sorted(p for p in RUNS.iterdir() if p.is_dir()) if RUNS.exists() else []:
        man = json.loads((md / "manifest.json").read_text(encoding="utf-8"))
        m = man[-1]
        units = []
        for f in sorted(md.glob("*.jsonl")):
            recs = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
            w = sorted(r["wall_s"] for r in recs if r.get("wall_s") is not None)
            set_name = f.stem.split("__")[0]
            units.append({"file": f.name, "n": len(recs), "expected": EXPECTED.get(set_name),
                          "unparsed_or_error": sum(1 for r in recs if r.get("label") not in VALID),
                          "thinking_chars_total": sum(r.get("thinking_chars") or 0 for r in recs),
                          "think_flag_values": sorted({str(r.get("think_flag")) for r in recs}),
                          "median_wall_s": w[len(w) // 2] if w else None,
                          "sum_wall_h": round(sum(w) / 3600, 2), "sha256": sha(f)})
        info = {"manifest_entries": len(man), "created_utc": m.get("created_utc"), "platform": m.get("platform"),
                "python": m.get("python"), "ollama_version": (m.get("ollama_version") or {}).get("version"),
                "gpu": m.get("gpu"), "model": (m.get("model") or {}).get("name"),
                "digest": (m.get("model") or {}).get("digest"),
                "parameter_size": ((m.get("model") or {}).get("details") or {}).get("parameter_size"),
                "quantization": ((m.get("model") or {}).get("details") or {}).get("quantization_level"),
                "git_commit": m.get("git_commit"), "git_dirty": m.get("git_dirty"),
                "inputs_manifest_sha256": m.get("inputs_manifest_sha256"),
                "inputs_match_current": m.get("inputs_manifest_sha256") == inv["inputs_manifest_sha256"],
                "system_prompt_sha256": m.get("system_prompt_sha256"), "stage": m.get("stage"),
                "num_ctx": m.get("num_ctx"), "num_predict": m.get("num_predict"), "units": units,
                "manifest_sha256": sha(md / "manifest.json")}
        inv["models"][md.name] = info
        L += [f"## {md.name}", "",
              "| 항목 | 값 |", "|---|---|"]
        for k in ("model", "digest", "parameter_size", "quantization", "created_utc", "platform", "python",
                  "ollama_version", "gpu", "git_commit", "git_dirty", "inputs_manifest_sha256",
                  "inputs_match_current", "system_prompt_sha256", "stage", "num_ctx", "num_predict",
                  "manifest_entries", "manifest_sha256"):
            L.append(f"| {k} | `{info[k]}` |")
        L += ["", "| 파일 | 건수(기대) | 판정 불가 | 사고 출력 글자 | think 인자 | 건당 중앙값(초) | 합계(시간) | SHA-256 |",
              "|---|---:|---:|---:|---|---:|---:|---|"]
        for u in units:
            L.append(f"| {u['file']} | {u['n']} ({u['expected']}) | {u['unparsed_or_error']} | {u['thinking_chars_total']} | "
                     f"{','.join(u['think_flag_values'])} | {u['median_wall_s']} | {u['sum_wall_h']} | `{u['sha256']}` |")
        L.append("")
    OUT.mkdir(exist_ok=True)
    (OUT / "run_inventory.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (OUT / "run_inventory.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
