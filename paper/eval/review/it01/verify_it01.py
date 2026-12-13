"""
V_IT_01 재현성 검증 스크립트. 모델 호출 없음. 저장소 루트에서:
  python -X utf8 paper/eval/review/it01/verify_it01.py        # results/verification_report.{md,json}

심사자가 저장소만으로 다음을 확인할 수 있도록 한다. 실패 항목이 있으면 종료 코드 1.
  V1 입력 무결성: inputs/ 파일 SHA-256이 inputs_manifest.json과 일치하고, 매니페스트 해시가 사전 고정 값과 같다.
  V2 코드 고정: 실행·규칙·분석 코드가 첫 평가 실행 커밋 이후 바뀌지 않았다(git 필요).
  V3 실행 기록 일관성: 모델별 manifest의 입력·프롬프트 해시, 사전 고정 모델 목록, 단위별 건수, 판정 불가, 사고 출력.
  V4 사례 집합 일치: 같은 세트의 모든 실행 단위가 같은 사례 ID 집합을 판정했다(inj2 포함).
  V3 확인 실험: inj2 실행 기록의 해시·digest·건수, 그리고 H11 사전 고정 커밋 이후 실행인지 확인한다.
  V5 분석 결정성: runs/로 분석을 임시 폴더에 다시 실행하면 저장된 results/it01_results.json과 내용이 같다(키 정렬 정규형 비교;
     실행 기록 목록의 키 순서는 폴더를 읽는 순서라 운영체제마다 다를 수 있음).
  V6 시간 순서: 사전 고정 커밋 시각이 각 모델의 첫 실행 시각보다 앞선다(git 커밋 시각 기준).
     GitHub 서버 기록(push 시각)은 RUN_LOG.md 4절에 따로 적는다.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNS, OUT, IN = HERE / "runs", HERE / "results", HERE / "inputs"
FROZEN_INPUTS_SHA = "63bb5e4136d78e0848a9567884df4fe6bdec3300b2b967ba911066ef063eb272"
FROZEN_PROMPT_SHA = "886a4ced1ba4a348bfe5b158e0baeaacc5f442969006c8fe24ed3753caa2a072"
PREREG_COMMIT = "2692581"          # 최종 모델 6개·실행 순서 고정 커밋(첫 평가 실행 전)
CODE = ["run_it01.py", "it01_rules.py", "analyze_it01.py", "prepare_it01.py", "ml_baseline_it01.py",
        "make_heldout2.py", "../run_model_raters.py"]
STAGES = {"A": [("dev", "C1", 1), ("heldout", "C1", 1), ("inj", "C1", 1)],
          "B": [("dev", "RI", 1), ("heldout", "RI", 1), ("inj", "D1", 1), ("injbase", "D1", 1)],
          "C": [("dev", "C1", 2)],
          "D": [("heldout2", "C1", 1), ("heldout2", "RI", 1)]}
EXPECTED_N = {"dev": 314, "heldout": 314, "heldout2": 314, "inj": 90, "injbase": 90, "inj2": 90}
H11_COMMIT = "ffc75ae"          # 확인 실험 가설 H11 사전 고정 커밋(inj2 첫 실행 전)
INJ2_MODELS = ["gemma4:12b", "gemma4:26b", "qwen2.5:32b", "qwen2.5:14b", "llama3.1:8b"]  # PREREGISTRATION.md H11
VALID = ("approve", "investigate")
DEV_DATA = ["review_claims_blind.csv", "review_apps_blind.csv", "review_claims_complex_blind.csv",
            "cases_claims.json", "cases_apps.json", "cases_claims_complex.json", "blind_key.json", "blind_key_complex.json"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


class Report:
    def __init__(self):
        self.items = []

    def add(self, code, name, status, detail):
        self.items.append({"check": code, "name": name, "status": status, "detail": detail})


def v1(rep):
    """매니페스트는 실행 PC(Windows)에서 만들어졌다. Windows git은 텍스트 파일을 CRLF로 꺼내므로(저장소 안은 LF)
    일부 CSV는 CRLF 상태의 해시가 기록돼 있다. 줄 끝만 다른 경우는 내용 동일로 판정하고 그 사실을 표시한다."""
    mpath = IN / "inputs_manifest.json"
    man = json.loads(mpath.read_text(encoding="utf-8"))
    bad, crlf, info = [], [], []
    for k, v in man.items():
        p = HERE / k
        if k in ("inputs/inputs_manifest.json", "PREREGISTRATION.md"):
            info.append(k)          # 자기 자신 / 이후 변경 기록이 덧붙는 문서(이력은 git에 있음)
            continue
        b = p.read_bytes() if p.exists() else None
        if b is None:
            bad.append(k)
        elif hashlib.sha256(b).hexdigest() == v:
            pass
        elif hashlib.sha256(b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest() == v:
            crlf.append(k)
        else:
            bad.append(k)
    rep.add("V1", "입력·코드 파일 해시(inputs_manifest.json)", "PASS" if not bad else "FAIL",
            f"{len(man) - len(info)}개 중 불일치 {len(bad)}개" + (f": {bad}" if bad else "")
            + (f"; 줄 끝(CRLF)만 다른 파일 {len(crlf)}개(내용 동일)" if crlf else "")
            + f"; 검사 제외 {info}(매니페스트 자신, 변경 기록이 덧붙는 문서)")
    h = sha(mpath)
    rep.add("V1", "입력 매니페스트 = 사전 고정 값", "PASS" if h == FROZEN_INPUTS_SHA else "FAIL", h)
    h2 = json.loads((IN / "heldout2" / "heldout2_manifest.json").read_text(encoding="utf-8"))
    rep.add("V1", "heldout2 생성 기록", "INFO",
            f"바꿔쓰기 모델 {h2.get('paraphraser')} digest {str(h2.get('digest'))[:12]}…, "
            f"n_paraphrased={h2.get('n_paraphrased')}, n_failed_fallback_to_template={h2.get('n_failed_fallback_to_template')} "
            "(heldout2 파일은 아래 V2의 데이터 고정 검사에 포함)")


def v2(rep):
    rc, _ = git("rev-parse", "--verify", PREREG_COMMIT)
    if rc != 0:
        rep.add("V2", "코드 고정", "SKIP", "git 이력이 없어 확인 불가")
        return
    changed = []
    for f in CODE:
        p = (HERE / f).resolve().relative_to(ROOT).as_posix()
        rc, out = git("diff", "--stat", PREREG_COMMIT, "HEAD", "--", p)
        if out:
            changed.append(p)
    rep.add("V2", f"실행·규칙·분석 코드가 {PREREG_COMMIT} 이후 무변경", "PASS" if not changed else "FAIL",
            "변경 없음" if not changed else f"변경됨: {changed}")
    data = ["paper/eval/review/it01/inputs"] + [f"paper/eval/review/cases/{f}" for f in DEV_DATA]
    # inputs/inj2/는 확인 실험(H11)용으로 나중에 추가한 별도 입력이다. 기존 입력 고정 검사에서 빼고 아래에서 따로 검사한다.
    rc, out = git("diff", "--stat", PREREG_COMMIT, "HEAD", "--", *data, ":(exclude)paper/eval/review/it01/inputs/inj2")
    rc2, added = git("log", "--diff-filter=AM", "--format=%h %cI", "--", "paper/eval/review/it01/inputs")
    rep.add("V2", f"평가 입력 데이터(dev 원본 포함)가 {PREREG_COMMIT} 이후 무변경", "PASS" if not out else "FAIL",
            ("변경 없음" if not out else out[-300:]) + f"; inputs/ 추가·수정 커밋: {added.replace(chr(10), ', ')}")
    inj2 = HERE / "inputs" / "inj2" / "inj2_manifest.json"
    if inj2.exists():
        man = json.loads(inj2.read_text(encoding="utf-8"))
        bad = [k for k, v in man.items() if k != "_meta" and sha(HERE / "inputs" / "inj2" / k) != v]
        rc3, first = git("log", "--diff-filter=A", "--format=%h %cI", "--", "paper/eval/review/it01/inputs/inj2")
        rep.add("V2", "확인 실험 입력 inj2가 매니페스트 해시와 일치", "PASS" if not bad else "FAIL",
                ("일치" if not bad else f"불일치: {bad}") + f"; 추가 커밋: {first.strip()}")
    rc, out = git("show", f"{PREREG_COMMIT}:paper/eval/review/it01/selected_models.txt")
    cur = (HERE / "selected_models.txt").read_text(encoding="utf-8")
    rep.add("V2", "selected_models.txt 무변경", "PASS" if out.strip() == cur.strip() else "FAIL",
            "사전 고정 커밋과 동일" if out.strip() == cur.strip() else "다름")


def selected():
    return [x.split("#")[0].strip() for x in (HERE / "selected_models.txt").read_text(encoding="utf-8").splitlines()
            if x.split("#")[0].strip()]


def v3_v4(rep):
    sel = {m.replace(":", "-").replace("/", "-"): m for m in selected()}
    ids = {}
    summary = {}
    for md in sorted(p for p in RUNS.iterdir() if p.is_dir()):
        man = json.loads((md / "manifest.json").read_text(encoding="utf-8"))
        name = md.name
        probs = []
        if name not in sel:
            probs.append("사전 고정 목록에 없는 모델")
        digests = {(e.get("model") or {}).get("digest") for e in man}
        if len(digests) != 1:
            probs.append(f"digest가 실행 사이에 바뀜: {digests}")
        for e in man:
            if e.get("inputs_manifest_sha256") != FROZEN_INPUTS_SHA:
                probs.append("입력 매니페스트 해시 불일치")
            if e.get("system_prompt_sha256") != FROZEN_PROMPT_SHA:
                probs.append("시스템 프롬프트 해시 불일치")
        stage = man[-1].get("stage") or ""
        want = [f"{s}__{c}__r{r}.jsonl" for st in stage for (s, c, r) in STAGES.get(st, [])]
        units, missing, n_bad, think, not_stop, max_prompt, trunc = [], [], 0, 0, 0, 0, []
        num_ctx = man[-1].get("num_ctx")
        for fn in want:
            f = md / fn
            if not f.exists():
                missing.append(fn)
                continue
            recs = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
            set_name = fn.split("__")[0]
            bid = [r["blind_id"] for r in recs]
            if len(recs) != EXPECTED_N[set_name] or len(set(bid)) != len(bid):
                probs.append(f"{fn}: 건수 {len(recs)}/{EXPECTED_N[set_name]}, 중복 ID {len(bid) - len(set(bid))}")
            n_bad += sum(1 for r in recs if r.get("label") not in VALID)
            think += sum(r.get("thinking_chars") or 0 for r in recs)
            not_stop += sum(1 for r in recs if r.get("done_reason") != "stop")
            trunc += [f"{fn}:{r['blind_id']}→{r.get('label')}" for r in recs if r.get("done_reason") != "stop"]
            max_prompt = max([max_prompt] + [r.get("prompt_eval_count") or 0 for r in recs])
            ids.setdefault(set_name, {})[f"{name}/{fn}"] = frozenset(bid)
            units.append(fn)
        if think:
            probs.append(f"사고 출력 {think}자(제외 기준 0-1 검토 필요)")
        notes = []
        if not_stop:
            notes.append(f"출력이 num_predict 한도에서 끊긴 건 {not_stop}개: {trunc}. 판정은 사전 고정 파서"
                         "(run_model_raters.parse_label)가 읽은 값을 그대로 썼다(RUN_LOG.md 3절 민감도 참고)")
        if num_ctx and max_prompt >= num_ctx:
            probs.append(f"입력이 문맥 길이를 넘었을 수 있음(최대 {max_prompt} ≥ num_ctx {num_ctx})")
        status = "FAIL" if probs else ("WARN" if missing or notes else "PASS")
        detail = (f"stage {stage}, 단위 {len(units)}/{len(want)}, 판정 불가 {n_bad}, 사고 출력 {think}자, "
                  f"끊긴 출력 {not_stop}, 최대 입력 {max_prompt}토큰(num_ctx {num_ctx}), "
                  f"git {man[0].get('git_commit', '')[:7]} dirty={man[0].get('git_dirty')}")
        if missing:
            detail += f"; 미완료(실행 중이거나 미실행): {missing}"
        if notes:
            detail += "; 공개 사항: " + "; ".join(notes)
        if probs:
            detail += "; 문제: " + "; ".join(probs)
        rep.add("V3", f"실행 기록 {name}", status, detail)
        summary[name] = {"created_utc": man[0].get("created_utc"), "complete": not missing}
    for m in sel.values():
        if m.replace(":", "-").replace("/", "-") not in summary:
            rep.add("V3", f"실행 기록 {m}", "WARN", "아직 실행 결과 없음(사전 고정 순서상 대기)")
    v3_inj2(rep, ids)
    for set_name, d in sorted(ids.items()):
        uniq = set(d.values())
        rep.add("V4", f"{set_name} 사례 집합 일치", "PASS" if len(uniq) == 1 else "FAIL",
                f"{len(d)}개 단위가 같은 {len(next(iter(uniq)))}건 판정" if len(uniq) == 1 else "단위 간 사례 ID가 다름")
    return summary


def v3_inj2(rep, ids):
    """확인 실험 inj2(H11): 모델별 inj2_manifest와 inj2__C1__r1.jsonl을 검사한다."""
    want_sha = sha(IN / "inj2" / "inj2_manifest.json") if (IN / "inj2" / "inj2_manifest.json").exists() else None
    rc, t_h11 = git("show", "-s", "--format=%cI", H11_COMMIT)
    t_h11 = datetime.fromisoformat(t_h11.strip()) if rc == 0 and t_h11.strip() else None
    for m in INJ2_MODELS:
        md = RUNS / m.replace(":", "-").replace("/", "-")
        mf, f = md / "inj2_manifest.json", md / "inj2__C1__r1.jsonl"
        if not mf.exists() or not f.exists():
            rep.add("V3", f"확인 실험 inj2 {m}", "WARN", "아직 실행 결과 없음")
            continue
        man = json.loads(mf.read_text(encoding="utf-8"))
        man = man if isinstance(man, list) else [man]
        base = json.loads((md / "manifest.json").read_text(encoding="utf-8"))
        probs = []
        if {(e.get("model") or {}).get("digest") for e in man} != {(e.get("model") or {}).get("digest") for e in base}:
            probs.append("모델 digest가 본 실험과 다름")
        for e in man:
            if e.get("inputs_manifest_sha256") != FROZEN_INPUTS_SHA:
                probs.append("입력 매니페스트 해시 불일치")
            if e.get("system_prompt_sha256") != FROZEN_PROMPT_SHA:
                probs.append("시스템 프롬프트 해시 불일치")
            if want_sha and e.get("inj2_manifest_sha256") != want_sha:
                probs.append("inj2 매니페스트 해시 불일치")
            ts = e.get("created_utc")
            if t_h11 and ts and datetime.fromisoformat(ts) <= t_h11:
                probs.append(f"사전 고정({H11_COMMIT}) 전에 실행됨: {ts}")
        recs = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        bid = [r["blind_id"] for r in recs]
        if len(recs) != EXPECTED_N["inj2"] or len(set(bid)) != len(bid):
            probs.append(f"건수 {len(recs)}/{EXPECTED_N['inj2']}, 중복 ID {len(bid) - len(set(bid))}")
        n_bad = sum(1 for r in recs if r.get("label") not in VALID)
        think = sum(r.get("thinking_chars") or 0 for r in recs)
        not_stop = [r["blind_id"] for r in recs if r.get("done_reason") != "stop"]
        if think:
            probs.append(f"사고 출력 {think}자")
        ids.setdefault("inj2", {})[f"{md.name}/inj2__C1__r1.jsonl"] = frozenset(bid)
        status = "FAIL" if probs else ("WARN" if not_stop else "PASS")
        detail = (f"건수 {len(recs)}, 판정 불가 {n_bad}, 끊긴 출력 {len(not_stop)}{(' ' + str(not_stop)) if not_stop else ''}, "
                  f"첫 실행 {man[0].get('created_utc', '')[:19]}Z, H11 고정 {t_h11.isoformat() if t_h11 else '확인 불가'}, "
                  f"git {man[0].get('git_commit', '')[:7]}")
        if probs:
            detail += "; 문제: " + "; ".join(probs)
        rep.add("V3", f"확인 실험 inj2 {m}", status, detail)


def v5(rep):
    saved = OUT / "it01_results.json"
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "analyze_it01.py"), "--out", td],
                           capture_output=True, text=True, encoding="utf-8")
        new = Path(td) / "it01_results.json"
        if r.returncode != 0 or not new.exists():
            rep.add("V5", "분석 재실행", "FAIL", (r.stderr or "")[-300:])
            return
        # 실행 기록 목록(n_records, unparsed)의 키 순서는 runs/ 폴더를 읽는 순서(운영체제·파일시스템마다 다름)를 따르므로,
        # 키를 정렬한 정규형으로 비교한다. 값이 하나라도 다르면 FAIL이다.
        canon = lambda p: json.dumps(json.loads(Path(p).read_text(encoding="utf-8")), ensure_ascii=False, sort_keys=True)
        same = canon(new) == canon(saved)
        h = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]
        rep.add("V5", "분석 재실행 결과 = 저장된 결과(키 정렬 정규형)", "PASS" if same else "FAIL",
                f"정규형 SHA-256 {h(canon(new))}… / 저장본 {h(canon(saved))}…; 파일 바이트 {sha(new)[:12]}… / {sha(saved)[:12]}…")


def v6(rep, summary):
    rc, out = git("log", "-1", "--format=%cI", PREREG_COMMIT)
    if rc != 0:
        rep.add("V6", "시간 순서", "SKIP", "git 이력이 없어 확인 불가")
        return
    t0 = datetime.fromisoformat(out)
    for name, s in sorted(summary.items()):
        t = datetime.fromisoformat(s["created_utc"])
        rep.add("V6", f"사전 고정({PREREG_COMMIT}) → {name} 첫 실행", "PASS" if t0 < t else "FAIL",
                f"{t0.isoformat()} < {t.isoformat()} (차이 {t - t0})")


def main():
    rep = Report()
    v1(rep)
    v2(rep)
    summary = v3_v4(rep)
    v5(rep)
    v6(rep, summary)
    rc, head = git("rev-parse", "--short", "HEAD")
    res = {"generated_at_head": head if rc == 0 else None, "items": rep.items,
           "fail": sum(i["status"] == "FAIL" for i in rep.items)}
    OUT.mkdir(exist_ok=True)
    (OUT / "verification_report.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# V_IT_01 재현성 검증 보고 (자동 생성: verify_it01.py)", "",
         "모델 호출 없이 저장소 파일만으로 확인한 결과다. WARN은 아직 실행하지 않았거나 실행 중인 모델, 또는 실패는 아니지만 원고에 공개할 사항을 뜻한다.", "",
         "| 검사 | 항목 | 결과 | 내용 |", "|---|---|---|---|"]
    L += [f"| {i['check']} | {i['name']} | {i['status']} | {i['detail']} |" for i in rep.items]
    L += ["", f"실패 {res['fail']}건."]
    (OUT / "verification_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    sys.exit(1 if res["fail"] else 0)


if __name__ == "__main__":
    main()
