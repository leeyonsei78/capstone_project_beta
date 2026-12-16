"""
V_IT_01 Q1 v2 사전 고정 입력(textv2, inj3, seeds)의 SHA-256 목록을 만든다. 모델 호출 없음.

  python -X utf8 paper/eval/review/it01/q1v2/make_inputs_manifest.py
  -> paper/eval/review/it01/q1v2/inputs/inputs_frozen_manifest.json
textv2p(바꿔쓰기 버전)는 PC에서 생성되며 자체 textv2p_manifest.json에 파일 해시를 남긴다.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q1v2_common as C  # noqa: E402

IN = C.INPUTS
OUTFILE = IN / "inputs_frozen_manifest.json"


def main():
    files = [p for p in IN.rglob("*") if p.is_file() and p.name != OUTFILE.name and "textv2p" not in p.parts]
    man = C.manifest_hashes(files, IN)
    canon = json.dumps(man, ensure_ascii=False, sort_keys=True)
    obj = {"files_sha256": man, "canonical_sha256": hashlib.sha256(canon.encode("utf-8")).hexdigest(),
           "note": "사전 고정 입력(textv2·inj3·seeds)만 포함. textv2p는 PC에서 생성 후 textv2p_manifest.json에 기록."}
    OUTFILE.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print("files:", len(man), "canonical_sha256:", obj["canonical_sha256"], "->", OUTFILE)


if __name__ == "__main__":
    main()
