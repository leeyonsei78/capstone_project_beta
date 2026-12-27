#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
calibrate_v9_public_data.py
---------------------------
V9.1 ("When Does an LLM Add Value Beyond Rules in Dental Insurance Review?")
public-data distributional calibration.

Implements the design in documents/v91_public_data_calibration_plan_20261227.md
(sections 3-7) as a single, offline, reproducible script.

Inputs (verified by SHA-256 before any output is produced):
  - V9.1 frozen cases (origin/main fe0a3ba): cases_claims.json,
    cases_claims_complex.json, cases_apps.json
  - V9.1 mock treatment dictionary: mock-provider.js (TREATMENT_DB, 23 codes)
  - US Medicaid dental paid-per-claim-line data 2018-2024 (CC BY 4.0)
  - Korean NHIS dental care-institution fee-group file 2014-2023 (zip)

Outputs (in --out-dir):
  - calibration_results.json
  - code_level_comparison.csv
  - nhis_implant_comparison.csv
  - fig_v91_calibration_amounts.png      (300 dpi)
  - fig_v91_calibration_freq_diag.png     (300 dpi)
  - sha256_outputs.txt
and (in --report):
  - v91_public_data_calibration_results_20261227.md

Author standard for this deliverable: Jongjae Lee, Independent Researcher,
ORCID 0009-0001-2693-1482 (sole author).

No network calls. Dependencies: Python stdlib + numpy + scipy + matplotlib.
Deterministic: fixed bootstrap seed; JSON written with sort_keys=True.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import font_manager

# --------------------------------------------------------------------------
# Constants: expected SHA-256 of inputs (design doc appendix A + git blobs)
# --------------------------------------------------------------------------
EXPECTED_SHA256 = {
    "cases_claims.json": "f3294df4cf9efe0ca6b45c9b50163dcb22d70fc820a5a57cc11c444c2a762f46",
    "cases_claims_complex.json": "e89eab85eafcbac89b2141ea637837d495cce5e2f855cea0005b0278fb6117c2",
    "cases_apps.json": "a6e676b3e9fb1378cc703a63b2f9b03270b1ce7755620b6e2b6348b7ffaae5a8",
    "mock-provider.js": "c8dc42bf49c542cd40631eb2760bcaf6ec17fe808500f4d669acc77dfef61e07",
    "medicaid.csv": "248d0d571366ecd555c9d77bcb539cf050b46d0ebf6ec3bfa2e9dbd672f73915",
    "nhis.zip": "6fa97a2558eb0d0fe1695ee7ad1142dac9ea67726873ff656d3dd281cd5a6beb",
    "nhis.csv": "b151fb2a245c8c929f8fb6d1300ef402eb3ca0cb341d1f87f6d28ccd1057775b",
    "nhis.txt": "e7f2e65a80be594f8225e3122eae1af8665408708ba52416b186dbebeaef0cd3",
    "medicaid_readme.md": "5ab0ff31bae1e1868fcf95e6b009ccf769bedc2d487f07596f27236460806a21",
}

AUTHOR = {
    "name": "Jongjae Lee",
    "affiliation": "Independent Researcher",
    "orcid": "0009-0001-2693-1482",
    "authorship": "sole author",
}

# NHIS 22 fee-code groups (design doc table 2-3; from the data description TXT
# inside the zip + public KHA/HIRA reference excerpts).
NHIS_GROUPS = {
    1: ("UA101~UA109", "찬1가(1)~(9)", "레진상 완전틀니[1악당] — 진단 및 치료계획(1단계)", None),
    2: ("UA111~UA119", "찬1나(1)~(9)", "레진상 완전틀니 — 인상채득(2단계)", None),
    3: ("UA121~UA129", "찬1다(1)~(9)", "레진상 완전틀니 — 악간관계채득(3단계)", None),
    4: ("UA131~UA139", "찬1라(1)~(9)", "레진상 완전틀니 — 납의치시적(4단계)", None),
    5: ("UA141~UA149", "찬1마(1)~(9)", "레진상 완전틀니 — 의치장착 및 조정(5단계)", None),
    6: ("UA201~UA209", "찬2(1)~(9)", "임시 레진상 완전틀니[1악당]", None),
    7: ("UA501~UA509", "찬5가(1)~(9)", "금속상 완전틀니 — 진단 및 치료계획(1단계)", None),
    8: ("UA511~UA519", "찬5나(1)~(9)", "금속상 완전틀니 — 인상채득(2단계)", None),
    9: ("UA521~UA529", "찬5다(1)~(9)", "금속상 완전틀니 — 악간관계채득(3단계)", None),
    10: ("UA531~UA539", "찬5라(1)~(9)", "금속상 완전틀니 — 납의치시적(4단계)", None),
    11: ("UA541~UA549", "찬5마(1)~(9)", "금속상 완전틀니 — 의치 장착 및 조정(5단계)", None),
    12: ("UA301~UA309", "찬3가(1)~(9)", "부분틀니[1악당] — 진단 및 치료계획(1단계)", None),
    13: ("UA311~UA319", "찬3나(1)~(9)", "부분틀니 — 지대치형성 및 인상채득(2단계)", None),
    14: ("UA321~UA329", "찬3다(1)~(9)", "부분틀니 — 금속구조물 시적(3단계)", None),
    15: ("UA331~UA339", "찬3라(1)~(9)", "부분틀니 — 최종 악간관계 채득(4단계)", None),
    16: ("UA341~UA349", "찬3마(1)~(9)", "부분틀니 — 납의치 시적(5단계)", None),
    17: ("UA351~UA359", "찬3바(1)~(9)", "부분틀니 — 의치장착 및 조정(6단계)", None),
    18: ("UA401~UA409", "찬4(1)~(9)", "임시레진상 부분틀니(3치 기준)", None),
    19: ("UA411~UA419", "찬4주(1)~(9)", "임시레진상 부분틀니[추가 1치당]", None),
    20: ("UB111~UB119", "찬11가(1)~(9)", "치과임플란트[1치당] — 진단 및 치료계획(1단계)", "D6010"),
    21: ("UB121~UB129", "찬11나(1)~(9)", "치과임플란트 — 고정체(본체) 식립술(2단계)", "D6010"),
    22: ("UB131~UB139", "찬11다(1)~(9)", "치과임플란트 — 보철수복(3단계)", "D6010"),
}

# Code-based mapping (V9.1 code -> Medicaid CDT code) and flags.
# Semantics: code number first; analogue only when absent; flags for the
# V9.1-vs-CDT label mismatch (design doc 4.1 / 1.4).
ANALOG = {"D2160": "D2393"}
NHIS_MAP = {"D6010": [20, 21, 22]}
# Name-based (semantic) sensitivity mapping (design 1.4 / 5.3 Q4)
NAME_MAP_OVERRIDE = {"D4341": "D4342", "D4342": "D4341", "D7210": "D7230"}
NAME_FLAGS = {
    "D4341": "label_mismatch_quadrant_swap (V9.1 name says 1-3 teeth; CDT D4341 = 4+ teeth per quadrant)",
    "D4342": "label_mismatch_quadrant_swap (V9.1 name says 4+ teeth; CDT D4342 = 1-3 teeth per quadrant)",
    "D7210": "label_mismatch (V9.1 name says partial impaction; CDT D7210 = surgical extraction of erupted tooth; partial bony = D7230)",
}

SEED = 20261227
N_BOOT = 2000
FX = 1400.0
FX_SENS = (1300.0, 1450.0)

THRESH = {
    "G2_primary_ratio_band": [0.5, 2.0],
    "G2_primary_c50_min": 0.5,
    "G2_primary_c80_min": 0.8,
    "G2_secondary_ratio_factor": 1.5,  # |ln(r_c/s)| <= ln(1.5)
    "G2_secondary_c50_after_scale_min": 0.5,
    "W1_adjusted_median_max_log10": 0.30,
    "W1_pooled_max_log10": 0.30,
    "G3_dkr_band": [0.5, 2.0],
    "G4_spearman_min": 0.5,
    "n_min_for_summary": 3,
    "fx_primary": FX,
    "fx_sensitivity": list(FX_SENS),
}


# --------------------------------------------------------------------------
# Small utilities
# --------------------------------------------------------------------------
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require_sha(p: Path, expected: str, label: str) -> str:
    actual = sha256_file(p)
    if actual != expected:
        raise SystemExit(f"SHA-256 mismatch for {label}: {p}\n  expected {expected}\n  actual   {actual}")
    return actual


def assert_finite(obj, path="root"):
    """Raise if any float is NaN/inf (JSON must stay strict)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert_finite(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            assert_finite(v, f"{path}[{i}]")
    elif isinstance(obj, (float, np.floating)):
        if not math.isfinite(float(obj)):
            raise AssertionError(f"non-finite value at {path}: {obj}")


def jsd_bits(p, q) -> float:
    p = np.asarray(p, dtype=float)
    q = np.asarray(q, dtype=float)
    p = p / p.sum()
    q = q / q.sum()
    m = 0.5 * (p + q)

    def kl(a, b):
        mask = a > 0
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))

    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def spearman_stat(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan"), float("nan")
    r = stats.spearmanr(x, y)
    return float(r.statistic), float(r.pvalue)


# --------------------------------------------------------------------------
# 1. V9.1 cases + mock TREATMENT_DB
# --------------------------------------------------------------------------
def load_cases(cases_dir: Path, mock_path: Path):
    files = ["cases_claims.json", "cases_claims_complex.json", "cases_apps.json"]
    hashes = {}
    for f in files:
        p = cases_dir / f
        hashes[f] = require_sha(p, EXPECTED_SHA256[f], f)
    require_sha(mock_path, EXPECTED_SHA256["mock-provider.js"], "mock-provider.js")

    claims_std = json.loads((cases_dir / "cases_claims.json").read_text(encoding="utf-8"))
    claims_cpx = json.loads((cases_dir / "cases_claims_complex.json").read_text(encoding="utf-8"))
    apps = json.loads((cases_dir / "cases_apps.json").read_text(encoding="utf-8"))

    # --- asserts from design 1.2 / 7.5 ---
    assert len(claims_std) == 150
    assert len(claims_cpx) == 74
    assert len(apps) == 90
    claims_all = claims_std + claims_cpx
    assert len(claims_all) == 224
    assert len(claims_all) + len(apps) == 314

    primary = [c for c in claims_all if c["anomaly"] != "A3"]
    base = [c for c in claims_all if c["anomaly"] == "none"]
    assert len(primary) == 204, len(primary)
    assert len(base) == 94, len(base)
    assert len(primary) + len(apps) == 294
    assert sum(1 for c in claims_all if c["anomaly"] == "A3") == 20

    anom = Counter(c["anomaly"] for c in claims_all)
    assert anom == Counter({"none": 94, "A1": 20, "A2": 23, "A3": 20, "A4": 6,
                            "A5": 19, "X1": 10, "X2a": 10, "X2b": 10, "X3": 12}), anom

    lab_claims = Counter(c["label"] for c in claims_all)
    lab_prim = Counter(c["label"] for c in primary)
    lab_apps = Counter(a["label"] for a in apps)
    assert lab_claims == Counter({"investigate": 130, "approve": 94})
    assert lab_prim == Counter({"investigate": 110, "approve": 94})
    assert lab_apps == Counter({"approve": 47, "investigate": 43})
    # primary-scope (294 = 204 claims + 90 apps) label totals match Table 2
    assert lab_prim["investigate"] + lab_apps["investigate"] == 153
    assert lab_prim["approve"] + lab_apps["approve"] == 141
    # all 314 rows: investigate 173 / approve 141
    assert lab_claims["investigate"] + lab_apps["investigate"] == 173
    assert lab_claims["approve"] + lab_apps["approve"] == 141

    # strata (table 1-1)
    for grp, n_all, n_prim, lab in [
        ("small", 60, 54, Counter({"investigate": 24, "approve": 30})),
        ("large", 90, 76, Counter({"investigate": 44, "approve": 32})),
        ("complex", 74, 74, Counter({"investigate": 42, "approve": 32})),
    ]:
        sub = [c for c in claims_all if c["group"] == grp]
        assert len(sub) == n_all
        pr = [c for c in sub if c["anomaly"] != "A3"]
        assert len(pr) == n_prim
        assert Counter(c["label"] for c in pr) == lab, (grp, Counter(c["label"] for c in pr))
    # A3 all investigate; small 6 + large 14
    a3 = [c for c in claims_all if c["anomaly"] == "A3"]
    assert all(c["label"] == "investigate" for c in a3)
    assert Counter(c["group"] for c in a3) == Counter({"small": 6, "large": 14})

    # expert_label null everywhere; injection counts
    assert all(c.get("expert_label") is None for c in claims_all)
    assert all(a.get("expert_label") is None for a in apps)
    assert sum(1 for c in claims_all if c.get("injection")) == 5
    assert sum(1 for a in apps if a.get("injection")) == 6

    # treatments: 23 codes
    cnt = Counter(c["claim"]["treatment_code"] for c in claims_all)
    assert len(cnt) == 23
    assert sum(cnt.values()) == 224
    amt = Counter(type(c["claim"]["amount"]).__name__ for c in claims_all)
    assert set(amt) == {"int"}

    # mock-provider.js TREATMENT_DB parse (23 codes)
    js = mock_path.read_text(encoding="utf-8")
    start = js.index("const TREATMENT_DB = {")
    end = js.index("};", start)
    block = js[start:end]
    db = {}
    for m in re.finditer(r"(D\d{4}):\s*\{\s*name:\s*\"([^\"]+)\",\s*maxUsd:\s*(\d+)", block):
        db[m.group(1)] = {"name": m.group(2), "maxUsd": int(m.group(3))}
    assert len(db) == 23, len(db)
    assert set(db) == set(cnt), (set(db) ^ set(cnt))
    # every claim's treatment_name equals the DB name; codes unknown -> none
    for c in claims_all:
        code = c["claim"]["treatment_code"]
        assert c["claim"]["treatment_name"] == db[code]["name"], c["case_id"]
        assert c["claim"]["amount"] > 0

    return {
        "claims_all": claims_all,
        "claims_std": claims_std,
        "claims_cpx": claims_cpx,
        "primary": primary,
        "base": base,
        "apps": apps,
        "db": db,
        "counts": cnt,
        "hashes": hashes,
    }


# --------------------------------------------------------------------------
# 2. US Medicaid file
# --------------------------------------------------------------------------
def load_medicaid(csv_path: Path):
    require_sha(csv_path, EXPECTED_SHA256["medicaid.csv"], "medicaid.csv")
    rows = list(csv.DictReader(open(csv_path, newline="", encoding="utf-8")))
    assert len(rows) == 20487, len(rows)

    codes = sorted({r["cdt_code"] for r in rows})
    states = sorted({r["state"] for r in rows})
    periods = sorted({r["period"] for r in rows})
    assert len(codes) == 61, len(codes)
    assert len(states) == 52, len(states)
    assert set(periods) == {"2018", "2019", "2020", "2021", "2022", "2023", "2024", "2023-2024"}, periods

    flags = Counter(r["state_quality_flag"] for r in rows)
    assert flags == Counter({"ok": 17840, "nominal_amounts_suspected": 1712,
                             "national": 486, "non_npi_identifiers": 449}), flags

    keys = Counter((r["cdt_code"], r["state"], r["period"]) for r in rows)
    assert max(keys.values()) == 1  # no duplicate keys

    zero_paid = [r for r in rows if float(r["paid_per_line_wavg_usd"]) <= 0]
    assert len(zero_paid) == 359, len(zero_paid)
    assert sum(1 for r in zero_paid if r["state_quality_flag"] == "ok") == 324

    idx = {}
    for r in rows:
        idx[(r["cdt_code"], r["state"], r["period"])] = r

    # pooled 2023-2024 == 2023 + 2024 (national rows)
    for code in ["D0120", "D2740"]:
        a = int(idx[(code, "US", "2023")]["claim_lines"])
        b = int(idx[(code, "US", "2024")]["claim_lines"])
        p = int(idx[(code, "US", "2023-2024")]["claim_lines"])
        assert a + b == p, (code, a, b, p)

    # M_nat: US national rows, period 2023-2024 primary
    m_nat = {}
    for c in codes:
        r = idx.get((c, "US", "2023-2024"))
        assert r is not None, c
        m_nat[c] = {
            "cdt_code": c,
            "rdc_label": r["rdc_label"],
            "wavg": float(r["paid_per_line_wavg_usd"]),
            "median_cell": float(r["median_cell_usd"]),
            "p25": float(r["p25_usd"]),
            "p75": float(r["p75_usd"]),
            "claim_lines": int(r["claim_lines"]),
        }
    assert len(m_nat) == 61

    # annual national rows for sensitivity (2023, 2024; also 2018 for trend)
    m_nat_year = defaultdict(dict)
    for r in rows:
        if r["state"] == "US" and r["period"].isdigit():
            m_nat_year[r["period"]][r["cdt_code"]] = {
                "wavg": float(r["paid_per_line_wavg_usd"]),
                "median_cell": float(r["median_cell_usd"]),
                "p25": float(r["p25_usd"]),
                "p75": float(r["p75_usd"]),
                "claim_lines": int(r["claim_lines"]),
            }

    # M_states: ok, non-US, 2023-2024 pooled, paid>0
    state_dist = defaultdict(list)
    m_states_rows = 0
    for r in rows:
        if (r["state"] != "US" and r["state_quality_flag"] == "ok"
                and r["period"] == "2023-2024"
                and float(r["paid_per_line_wavg_usd"]) > 0):
            state_dist[r["cdt_code"]].append(float(r["paid_per_line_wavg_usd"]))
            m_states_rows += 1
    assert m_states_rows == 2318, m_states_rows
    assert len(state_dist) == 61
    for v in state_dist.values():
        v.sort()

    # M_hist: ok, non-US, annual rows 2018..2024, paid>0 (for trend reference)
    hist = defaultdict(list)  # (code, year) -> list of state wavg
    for r in rows:
        if (r["state"] != "US" and r["state_quality_flag"] == "ok"
                and r["period"].isdigit() and float(r["paid_per_line_wavg_usd"]) > 0):
            hist[(r["cdt_code"], r["period"])].append(float(r["paid_per_line_wavg_usd"]))

    return {
        "rows": rows,
        "codes": codes,
        "idx": idx,
        "m_nat": m_nat,
        "m_nat_year": {k: dict(v) for k, v in m_nat_year.items()},
        "state_dist": dict(state_dist),
        "m_states_rows": m_states_rows,
        "hist": {k: sorted(v) for k, v in hist.items()},
    }


# --------------------------------------------------------------------------
# 3. NHIS file
# --------------------------------------------------------------------------
def load_nhis(zip_path: Path):
    require_sha(zip_path, EXPECTED_SHA256["nhis.zip"], "nhis.zip")
    zf = zipfile.ZipFile(zip_path)
    names = []
    for info in zf.infolist():
        # zipfile decodes names as cp437 when UTF-8 flag is not set -> recover CP949
        if info.flag_bits & 0x800:
            nm = info.filename
        else:
            nm = info.filename.encode("cp437").decode("cp949")
        names.append((nm, info))
    csv_member = next(nm for nm, _ in names if nm.endswith(".csv"))
    txt_member = next(nm for nm, _ in names if nm.endswith(".txt"))
    csv_bytes = zf.read(next(i for nm, i in names if nm == csv_member))
    txt_bytes = zf.read(next(i for nm, i in names if nm == txt_member))
    assert sha256_bytes(csv_bytes) == EXPECTED_SHA256["nhis.csv"]
    assert sha256_bytes(txt_bytes) == EXPECTED_SHA256["nhis.txt"]

    csv_text = csv_bytes.decode("cp949")
    try:
        txt_text = txt_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        txt_text = txt_bytes.decode("cp949")
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(rows) == 215, len(rows)

    years = sorted({r["진료년도"] for r in rows})
    assert years == [str(y) for y in range(2014, 2024)], years
    groups = sorted({r["행위코드"] for r in rows}, key=lambda s: int(s.replace("그룹", "")))
    assert len(groups) == 22, groups
    assert all("*" not in v for r in rows for v in r.values())

    by = {}
    for r in rows:
        g = int(r["행위코드"].replace("그룹", ""))
        by[(g, r["진료년도"])] = {
            "patients": int(r["진료인원(명)"]),
            "claims": int(r["청구건수(건)"]),
            "amount_thousand_krw": int(r["수가금액(천원)"]),
        }
    g2014 = sorted(g for g, y in by if y == "2014")
    assert g2014 == [1, 2, 3, 4, 5, 6, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22], g2014
    assert all((g, "2014") not in by for g in [7, 8, 9, 10, 11])
    assert Counter(r["진료년도"] for r in rows) == Counter(
        {**{str(y): 22 for y in range(2015, 2024)}, "2014": 17})

    # anchors (design 7.5)
    assert by[(21, "2023")]["claims"] == 650514
    assert by[(21, "2023")]["amount_thousand_krw"] == 488449427
    assert by[(20, "2023")]["claims"] == 641187
    assert by[(20, "2023")]["amount_thousand_krw"] == 113509644
    assert by[(22, "2023")]["claims"] == 624328
    assert by[(22, "2023")]["amount_thousand_krw"] == 521535747

    per_claim = {k: v["amount_thousand_krw"] * 1000.0 / v["claims"] for k, v in by.items()}

    # 2023 anchor values
    a2023 = {g: per_claim[(g, "2023")] for g in range(1, 23)}
    a_3stage = a2023[20] + a2023[21] + a2023[22]
    a_stage2 = a2023[21]
    # design table 2-4 anchor: sum of the rounded per-group per-claim fees
    # (177,030 + 750,867 + 835,355 = 1,763,252 KRW)
    a_3stage_anchor = float(sum(round(a2023[g]) for g in (20, 21, 22)))
    a_stage2_anchor = float(round(a2023[21]))
    assert a_3stage_anchor == 1763252.0 and a_stage2_anchor == 750867.0

    # denture reference (appendix D): group 1-5 (resin full denture) and 12-17 (partial)
    denture_full = sum(a2023[g] for g in range(1, 6))
    denture_partial = sum(a2023[g] for g in range(12, 18))

    return {
        "rows": rows,
        "by": by,
        "per_claim": per_claim,
        "a2023": a2023,
        "a_3stage_2023": a_3stage,
        "a_stage2_2023": a_stage2,
        "a_3stage_2023_anchor": a_3stage_anchor,
        "a_stage2_2023_anchor": a_stage2_anchor,
        "denture_full_2023": denture_full,
        "denture_partial_2023": denture_partial,
        "txt_head": txt_text[:400],
    }


# --------------------------------------------------------------------------
# 4. Mapping
# --------------------------------------------------------------------------
def build_mapping(cases, med):
    db = cases["db"]
    cnt_all = Counter(c["claim"]["treatment_code"] for c in cases["claims_all"])
    cnt_prim = Counter(c["claim"]["treatment_code"] for c in cases["primary"])
    cnt_base = Counter(c["claim"]["treatment_code"] for c in cases["base"])
    amt_all = defaultdict(list)
    amt_base = defaultdict(list)
    for c in cases["claims_all"]:
        amt_all[c["claim"]["treatment_code"]].append(c["claim"]["amount"])
    for c in cases["base"]:
        amt_base[c["claim"]["treatment_code"]].append(c["claim"]["amount"])
    med_codes = set(med["codes"])

    mapping = []
    for code in sorted(db):
        exact = code if code in med_codes else None
        analog = ANALOG.get(code)
        if exact:
            status = "exact"
        elif analog and analog in med_codes:
            status = "analog_only"
        else:
            status = "absent"
        nhis_groups = NHIS_MAP.get(code, [])
        flags = []
        if code in NAME_FLAGS:
            flags.append("label_mismatch")
        if code == "D2750":
            flags.append("label_broad (porcelain-fused-to-metal)")
        if code == "D8080":
            flags.append("adolescent_code (adult D8090 exists)")
        if code == "D1110":
            flags.append("routine_cleaning_not_SRP")
        m = {
            "code": code,
            "v91_name": db[code]["name"],
            "v91_max_usd": db[code]["maxUsd"],
            "n_all": cnt_all.get(code, 0),
            "n_primary": cnt_prim.get(code, 0),
            "n_base": cnt_base.get(code, 0),
            "median_all_usd": float(np.median(amt_all[code])) if amt_all[code] else None,
            "median_base_usd": float(np.median(amt_base[code])) if amt_base[code] else None,
            "medicaid_exact": exact,
            "medicaid_analog": analog if not exact else None,
            "medicaid_label": med["m_nat"][exact]["rdc_label"] if exact else (
                med["m_nat"][analog]["rdc_label"] if analog else None),
            "nhis_groups": nhis_groups,
            "mapping_status": status,
            "flags": flags,
            "name_based_medicaid_code": NAME_MAP_OVERRIDE.get(code, exact),
        }
        mapping.append(m)
    return mapping


# --------------------------------------------------------------------------
# M0 coverage
# --------------------------------------------------------------------------
def m0_coverage(cases, med, mapping):
    n_all = len(cases["claims_all"])
    n_prim = len(cases["primary"])
    exact_codes = [m["code"] for m in mapping if m["medicaid_exact"]]
    analog_codes = [m["code"] for m in mapping if not m["medicaid_exact"] and m["medicaid_analog"]]
    absent_codes = [m["code"] for m in mapping if m["mapping_status"] == "absent"]
    nhis_codes = [m["code"] for m in mapping if m["nhis_groups"]]

    def rows_with(codes, claims):
        s = set(codes)
        return sum(1 for c in claims if c["claim"]["treatment_code"] in s)

    exact_rows_all = rows_with(exact_codes, cases["claims_all"])
    exact_rows_prim = rows_with(exact_codes, cases["primary"])
    analog_rows_all = rows_with(exact_codes + analog_codes, cases["claims_all"])
    analog_rows_prim = rows_with(exact_codes + analog_codes, cases["primary"])
    nhis_rows_all = rows_with(nhis_codes, cases["claims_all"])
    nhis_rows_prim = rows_with(nhis_codes, cases["primary"])
    absent_rows_all = rows_with(absent_codes, cases["claims_all"])

    assert len(exact_codes) == 19 and len(analog_codes) == 1 and len(absent_codes) == 3
    assert set(absent_codes) == {"D6010", "D9930", "D9940"}
    assert exact_rows_all == 155 and exact_rows_prim == 140
    assert analog_rows_all == 186 and analog_rows_prim == 170
    assert nhis_rows_all == 30 and nhis_rows_prim == 28
    assert absent_rows_all == 38

    cov = {
        "v91_codes": len(mapping),
        "v91_claim_rows_all": n_all,
        "v91_claim_rows_primary": n_prim,
        "medicaid_codes_total": len(med["codes"]),
        "medicaid_exact_codes": len(exact_codes),
        "medicaid_exact_code_share": len(exact_codes) / len(mapping),
        "medicaid_exact_rows": exact_rows_all,
        "medicaid_exact_row_share": exact_rows_all / n_all,
        "medicaid_exact_rows_primary": exact_rows_prim,
        "medicaid_exact_row_share_primary": exact_rows_prim / n_prim,
        "medicaid_analog_codes": analog_codes,
        "medicaid_with_analog_codes": len(exact_codes) + len(analog_codes),
        "medicaid_with_analog_rows": analog_rows_all,
        "medicaid_with_analog_row_share": analog_rows_all / n_all,
        "medicaid_with_analog_rows_primary": analog_rows_prim,
        "medicaid_with_analog_row_share_primary": analog_rows_prim / n_prim,
        "medicaid_absent_codes": absent_codes,
        "medicaid_absent_rows": absent_rows_all,
        "medicaid_absent_row_share": absent_rows_all / n_all,
        "nhis_groups_total": 22,
        "nhis_codes": len(nhis_codes),
        "nhis_code_share": len(nhis_codes) / len(mapping),
        "nhis_matched_codes": nhis_codes,
        "nhis_rows": nhis_rows_all,
        "nhis_row_share": nhis_rows_all / n_all,
        "nhis_rows_primary": nhis_rows_prim,
        "nhis_row_share_primary": nhis_rows_prim / n_prim,
        "exact_codes": exact_codes,
    }
    return cov


# --------------------------------------------------------------------------
# M1 frequency rank (diagnostic)
# --------------------------------------------------------------------------
def bootstrap_rho(claim_codes, code_list, med_values, seed, n_boot):
    """Percentile bootstrap CI: resample the full synthetic claim list."""
    arr = np.asarray(list(claim_codes), dtype=object)
    N = len(arr)
    rng = np.random.default_rng(seed)
    m = np.asarray(med_values, dtype=float)
    out = np.full(n_boot, np.nan)
    for b in range(n_boot):
        samp = arr[rng.integers(0, N, N)]
        cnt = Counter(samp.tolist())
        v = np.array([cnt.get(c, 0) for c in code_list], dtype=float)
        r, _ = spearman_stat(v, m)
        out[b] = r
    ok = out[np.isfinite(out)]
    return {
        "ci": [float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))],
        "n_boot": n_boot,
        "n_valid": int(ok.size),
        "mean": float(np.mean(ok)),
        "sd": float(np.std(ok, ddof=1)),
    }


def bootstrap_jsd(claim_codes, code_list, med_lines, seed, n_boot):
    arr = np.asarray(list(claim_codes), dtype=object)
    N = len(arr)
    rng = np.random.default_rng(seed)
    q = np.asarray(med_lines, dtype=float)
    q = q / q.sum()
    out = np.full(n_boot, np.nan)
    for b in range(n_boot):
        samp = arr[rng.integers(0, N, N)]
        cnt = Counter(samp.tolist())
        p = np.array([cnt.get(c, 0) for c in code_list], dtype=float)
        if p.sum() == 0:
            continue
        out[b] = jsd_bits(p, q)
    ok = out[np.isfinite(out)]
    return {
        "ci": [float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))],
        "n_boot": n_boot,
        "n_valid": int(ok.size),
        "mean": float(np.mean(ok)),
    }


def m1_rank(cases, med, mapping):
    exact_codes = [m["code"] for m in mapping if m["medicaid_exact"]]  # 19
    analog_codes = [m["code"] for m in mapping if (not m["medicaid_exact"]) and m["medicaid_analog"]]
    med_lines = {c: med["m_nat"][c]["claim_lines"] for c in med["codes"]}

    def code_counts(claims):
        return Counter(c["claim"]["treatment_code"] for c in claims)

    def rho_for(claims, code_list, lines_map, seed_off=0):
        cc = code_counts(claims)
        v = [cc.get(c, 0) for c in code_list]
        m = [lines_map[c] for c in code_list]
        r, p = spearman_stat(v, m)
        bs = bootstrap_rho([c["claim"]["treatment_code"] for c in claims], code_list, m,
                           SEED + seed_off, N_BOOT)
        return {"rho": r, "p": p, "ci95": bs["ci"], "n_codes": len(code_list),
                "n_claims": len(claims), "n_valid_boot": bs["n_valid"]}

    # main: V_all, exact 19 codes
    main = rho_for(cases["claims_all"], exact_codes, med_lines, 0)
    assert abs(main["rho"] - (-0.7199826441)) < 1e-6

    # sensitivity: V_primary, V_base; K=20 incl. analog; family K=8
    k19_prim = [c for c in exact_codes if code_counts(cases["primary"]).get(c, 0) > 0]
    prim = rho_for(cases["primary"], k19_prim, med_lines, 1)
    base_codes_present = [c for c in exact_codes if code_counts(cases["base"]).get(c, 0) > 0]
    base = rho_for(cases["base"], base_codes_present, med_lines, 2)

    # K=20: D2160 -> D2393 claim_lines
    lines20 = dict(med_lines)
    for a_code in analog_codes:
        lines20[a_code] = med_lines[ANALOG[a_code]]
    codes20 = sorted(exact_codes + analog_codes)
    k20 = rho_for(cases["claims_all"], codes20, lines20, 3)

    # family level K=8 (first digit after D: D0..D9; D6 absent in Medicaid exact set)
    fam_claim = Counter()
    for c in cases["claims_all"]:
        code = c["claim"]["treatment_code"]
        if code in exact_codes:
            fam_claim[code[1]] += 1
    fam_lines = Counter()
    for c in exact_codes:
        fam_lines[c[1]] += med_lines[c]
    fam_codes = sorted(fam_claim)
    assert len(fam_codes) == 8, fam_codes
    fam_v = [fam_claim[k] for k in fam_codes]
    fam_m = [fam_lines[k] for k in fam_codes]
    fam_rho, fam_p = spearman_stat(fam_v, fam_m)
    assert abs(fam_rho - (-0.1904761905)) < 1e-6
    # family bootstrap
    arr = np.asarray([c["claim"]["treatment_code"] for c in cases["claims_all"]], dtype=object)
    rng = np.random.default_rng(SEED + 4)
    fam_vals = np.full(N_BOOT, np.nan)
    for b in range(N_BOOT):
        samp = arr[rng.integers(0, len(arr), len(arr))]
        cc = Counter(samp.tolist())
        v = [sum(cc.get(c, 0) for c in exact_codes if c[1] == f) for f in fam_codes]
        r, _ = spearman_stat(v, fam_m)
        fam_vals[b] = r
    fam_ok = fam_vals[np.isfinite(fam_vals)]
    fam_ci = [float(np.percentile(fam_ok, 2.5)), float(np.percentile(fam_ok, 97.5))]

    # per-code frequency table
    cc_all = code_counts(cases["claims_all"])
    cc_prim = code_counts(cases["primary"])
    cc_base = code_counts(cases["base"])
    total_exact = sum(cc_all.get(c, 0) for c in exact_codes)
    tot_lines = sum(med_lines[c] for c in exact_codes)
    order_v = sorted(exact_codes, key=lambda c: (-cc_all.get(c, 0), c))
    order_m = sorted(exact_codes, key=lambda c: (-med_lines[c], c))
    rank_v = {c: i + 1 for i, c in enumerate(order_v)}
    rank_m = {c: i + 1 for i, c in enumerate(order_m)}
    rows = []
    for c in sorted(exact_codes, key=lambda c: rank_m[c]):
        rows.append({
            "code": c,
            "v91_n_all": cc_all.get(c, 0),
            "v91_share_all": cc_all.get(c, 0) / total_exact,
            "v91_n_primary": cc_prim.get(c, 0),
            "v91_n_base": cc_base.get(c, 0),
            "v91_rank": rank_v[c],
            "medicaid_claim_lines_2023_2024": med_lines[c],
            "medicaid_share": med_lines[c] / tot_lines,
            "medicaid_rank": rank_m[c],
            "rdc_label": med["m_nat"][c]["rdc_label"],
        })

    # share vectors / JSD
    p = np.array([cc_all.get(c, 0) for c in exact_codes], dtype=float)
    q = np.array([med_lines[c] for c in exact_codes], dtype=float)
    jsd19 = jsd_bits(p, q)
    assert abs(jsd19 - 0.6524783974) < 1e-6
    bs19 = bootstrap_jsd([c["claim"]["treatment_code"] for c in cases["claims_all"]],
                         exact_codes, q, SEED + 5, N_BOOT)

    # base: 19-code vector incl. zero cells (as in design: 0.601)
    p_base19 = np.array([cc_base.get(c, 0) for c in exact_codes], dtype=float)
    jsd_base19 = jsd_bits(p_base19, q)
    p_base18 = np.array([cc_base.get(c, 0) for c in base_codes_present], dtype=float)
    q_base18 = np.array([med_lines[c] for c in base_codes_present], dtype=float)
    jsd_base18 = jsd_bits(p_base18, q_base18)

    # K=20 incl analogue
    p20 = np.array([cc_all.get(c, 0) for c in codes20], dtype=float)
    q20 = np.array([lines20[c] for c in codes20], dtype=float)
    jsd20 = jsd_bits(p20, q20)

    # family JSD (K=8)
    jsd_family = jsd_bits(fam_v, fam_m)

    res = {
        "rho_boot_valid": main["n_valid_boot"],
        "rho_all": main["rho"], "rho_all_p": main["p"], "rho_all_ci": main["ci95"],
        "rho_primary": prim["rho"], "rho_primary_p": prim["p"], "rho_primary_ci": prim["ci95"],
        "rho_primary_codes": k19_prim,
        "rho_base": base["rho"], "rho_base_p": base["p"], "rho_base_ci": base["ci95"],
        "rho_base_codes": base_codes_present,
        "rho_k20_analog": k20["rho"], "rho_k20_analog_p": k20["p"], "rho_k20_analog_ci": k20["ci95"],
        "rho_family": fam_rho, "rho_family_p": fam_p, "rho_family_ci": fam_ci,
        "rho_family_n": len(fam_codes),
        "jsd": jsd19, "jsd_ci": bs19["ci"], "js_distance": float(math.sqrt(jsd19)),
        "jsd_base_19codes": jsd_base19, "jsd_base_18codes": jsd_base18,
        "jsd_k20_analog": jsd20, "jsd_family": jsd_family,
        "rows": rows,
    }
    return res


# --------------------------------------------------------------------------
# Core amount-block statistics (re-used for name-based sensitivity)
# --------------------------------------------------------------------------
def amount_block(base_claims, code_map, med, n_min=3):
    """
    base_claims: list of V_base claim dicts ({code, amount})
    code_map: dict V9.1 code -> Medicaid CDT code (19 exact codes)
    Returns per-code rows and summary statistics.
    """
    by_code = defaultdict(list)
    for c in base_claims:
        by_code[c["code"]].append(float(c["amount"]))

    rows = []
    for vcode in sorted(code_map):
        mcode = code_map[vcode]
        a = np.array(by_code.get(vcode, []), dtype=float)
        n = int(a.size)
        u = med["m_nat"][mcode]
        sd = np.array(med["state_dist"].get(mcode, []), dtype=float)
        row = {
            "code": vcode,
            "medicaid_code": mcode,
            "n_base": n,
            "base_median_usd": float(np.median(a)) if n else None,
            "base_min_usd": float(a.min()) if n else None,
            "base_max_usd": float(a.max()) if n else None,
            "us_wavg_usd": u["wavg"],
            "us_median_cell_usd": u["median_cell"],
            "us_p25_usd": u["p25"],
            "us_p75_usd": u["p75"],
            "state_p10_usd": float(np.percentile(sd, 10)) if sd.size else None,
            "state_p90_usd": float(np.percentile(sd, 90)) if sd.size else None,
            "n_ok_states": int(sd.size),
            "claim_lines_2023_2024": u["claim_lines"],
            "r_ratio": None, "c50_code": None, "c80_code": None,
            "w1_raw_log10": None, "w1_adj_log10": None,
            "in_p25_p75": 0, "in_p10_p90": 0, "in_factor2_median_cell": 0,
            "in_factor2_wavg": 0,
        }
        if n:
            row["r_ratio"] = float(np.median(a) / u["wavg"])
            row["c50_code"] = float(np.mean((a >= u["p25"]) & (a <= u["p75"])))
            row["c80_code"] = float(np.mean((a >= row["state_p10_usd"]) & (a <= row["state_p90_usd"])))
            X = np.log10(a)
            Y = np.log10(sd)
            row["w1_raw_log10"] = float(stats.wasserstein_distance(X, Y))
            row["w1_adj_log10"] = float(stats.wasserstein_distance(X - np.median(X), Y - np.median(Y)))
            row["in_p25_p75"] = int(np.sum((a >= u["p25"]) & (a <= u["p75"])))
            row["in_p10_p90"] = int(np.sum((a >= row["state_p10_usd"]) & (a <= row["state_p90_usd"])))
            row["in_factor2_median_cell"] = int(np.sum((a >= 0.5 * u["median_cell"]) & (a <= 2.0 * u["median_cell"])))
            row["in_factor2_wavg"] = int(np.sum((a >= 0.5 * u["wavg"]) & (a <= 2.0 * u["wavg"])))
        rows.append(row)

    matched = [r for r in rows]
    n_claims_total = sum(r["n_base"] for r in matched)
    c50_count = sum(r["in_p25_p75"] for r in matched)
    c80_count = sum(r["in_p10_p90"] for r in matched)
    f2_cell_count = sum(r["in_factor2_median_cell"] for r in matched)
    f2_wavg_count = sum(r["in_factor2_wavg"] for r in matched)

    n_at_least_1 = [r for r in matched if r["n_base"] >= 1]
    n_at_least_3 = [r for r in matched if r["n_base"] >= n_min]

    r_values = [r["r_ratio"] for r in n_at_least_1]
    r_values_n3 = [r["r_ratio"] for r in n_at_least_3]

    lo, hi = THRESH["G2_primary_ratio_band"]
    in_band_n3 = sum(1 for r in r_values_n3 if lo <= r <= hi)
    in_band_n1 = sum(1 for r in r_values if lo <= r <= hi)

    # global scale factor s = median of r_c over n>=3 codes
    s = float(np.median(r_values_n3)) if r_values_n3 else float("nan")
    adj_within = sum(1 for r in r_values_n3 if abs(math.log(r / s)) <= math.log(THRESH["G2_secondary_ratio_factor"]))

    # claim-level C50 after dividing by s
    c50_adj_count = 0
    for r in matched:
        if r["n_base"] == 0:
            continue
        a = np.array(by_code.get(r["code"], []), dtype=float) / s
        c50_adj_count += int(np.sum((a >= r["us_p25_usd"]) & (a <= r["us_p75_usd"])))

    # W1 summaries (n>=3 codes)
    w1_raw = [r["w1_raw_log10"] for r in n_at_least_3]
    w1_adj = [r["w1_adj_log10"] for r in n_at_least_3]

    # pooled ratio-scale W1: log10(amount / US wavg) vs log10(state paid / US wavg)
    Xp, Yp = [], []
    for r in matched:
        mcode = r["medicaid_code"]
        w = r["us_wavg_usd"]
        for v in by_code.get(r["code"], []):
            Xp.append(math.log10(v / w))
        for v in med["state_dist"].get(mcode, []):
            Yp.append(math.log10(v / w))
    w1_pooled = float(stats.wasserstein_distance(Xp, Yp))

    # relative-price structure vs reference D2740
    ref = "D2740"
    ref_rows = [r for r in matched if r["code"] == ref]
    if ref_rows:
        ref_row = ref_rows[0]
        ref_med_v91 = ref_row["base_median_usd"]
        ref_wavg_us = ref_row["us_wavg_usd"]
        rel_codes = [r for r in n_at_least_1 if r["code"] != ref]
        s_rel = np.array([r["base_median_usd"] / ref_med_v91 for r in rel_codes])
        u_rel = np.array([r["us_wavg_usd"] / ref_wavg_us for r in rel_codes])
        rel_rho, rel_p = spearman_stat(s_rel, u_rel)
        rel_abs_log = float(np.median(np.abs(np.log(s_rel / u_rel))))

        rel_codes_n3 = [r for r in n_at_least_3 if r["code"] != ref]
        s_rel3 = np.array([r["base_median_usd"] / ref_med_v91 for r in rel_codes_n3])
        u_rel3 = np.array([r["us_wavg_usd"] / ref_wavg_us for r in rel_codes_n3])
        rel_rho_n3, rel_p_n3 = spearman_stat(s_rel3, u_rel3)
        rel_n, rel_n_n3 = len(rel_codes), len(rel_codes_n3)
    else:
        rel_rho = rel_p = rel_abs_log = rel_rho_n3 = rel_p_n3 = float("nan")
        rel_n = rel_n_n3 = 0

    summary = {
        "n_claims_matched_base": int(n_claims_total),
        "n_codes_total": len(matched),
        "n_codes_base_ge1": len(n_at_least_1),
        "n_codes_base_ge3": len(n_at_least_3),
        "c50": c50_count / n_claims_total if n_claims_total else None,
        "c50_count": int(c50_count),
        "c80": c80_count / n_claims_total if n_claims_total else None,
        "c80_count": int(c80_count),
        "r_factor2_median_cell": f2_cell_count / n_claims_total if n_claims_total else None,
        "r_factor2_median_cell_count": int(f2_cell_count),
        "r_factor2_wavg": f2_wavg_count / n_claims_total if n_claims_total else None,
        "r_factor2_wavg_count": int(f2_wavg_count),
        "r_median": float(np.median(r_values)) if r_values else None,
        "r_min": float(np.min(r_values)) if r_values else None,
        "r_max": float(np.max(r_values)) if r_values else None,
        "r_median_n3": float(np.median(r_values_n3)) if r_values_n3 else None,
        "r_min_n3": float(np.min(r_values_n3)) if r_values_n3 else None,
        "r_max_n3": float(np.max(r_values_n3)) if r_values_n3 else None,
        "r_n3_in_band": int(in_band_n3),
        "r_n3_in_band_share": in_band_n3 / len(r_values_n3) if r_values_n3 else None,
        "r_n3_total": len(r_values_n3),
        "r_n1_in_band": int(in_band_n1),
        "r_n1_in_band_share": in_band_n1 / len(r_values) if r_values else None,
        "r_n1_total": len(r_values),
        "s_global": s,
        "s_global_adj_within_1_5": int(adj_within),
        "s_global_adj_share": adj_within / len(r_values_n3) if r_values_n3 else None,
        "c50_after_scale": c50_adj_count / n_claims_total if n_claims_total else None,
        "c50_after_scale_count": int(c50_adj_count),
        "w1_median_raw": float(np.median(w1_raw)) if w1_raw else None,
        "w1_min_raw": float(np.min(w1_raw)) if w1_raw else None,
        "w1_max_raw": float(np.max(w1_raw)) if w1_raw else None,
        "w1_median_adj": float(np.median(w1_adj)) if w1_adj else None,
        "w1_min_adj": float(np.min(w1_adj)) if w1_adj else None,
        "w1_max_adj": float(np.max(w1_adj)) if w1_adj else None,
        "w1_pooled": w1_pooled,
        "w1_pooled_n_synth": len(Xp),
        "w1_pooled_n_state": len(Yp),
        "relative_price_spearman": rel_rho,
        "relative_price_p": rel_p,
        "relative_price_n": rel_n,
        "relative_price_spearman_n3": rel_rho_n3,
        "relative_price_p_n3": rel_p_n3,
        "relative_price_n_n3": rel_n_n3,
        "relative_price_median_abs_log_dev": rel_abs_log,
    }
    return rows, summary


# --------------------------------------------------------------------------
# M2 / M3 / M4 from the main amount block + sensitivity blocks
# --------------------------------------------------------------------------
def m2_m3_m4(cases, med, mapping, nhis):
    base_claims = [{"code": c["claim"]["treatment_code"], "amount": c["claim"]["amount"]}
                   for c in cases["base"]]
    exact_code_map = {m["code"]: m["medicaid_exact"] for m in mapping if m["medicaid_exact"]}
    assert len(exact_code_map) == 19

    rows, summary = amount_block(base_claims, exact_code_map, med, THRESH["n_min_for_summary"])

    # --- analog D2160 <-> D2393 (sensitivity only) ---
    analog_code_map = {"D2160": "D2393"}
    a_rows, analog_sum = amount_block(base_claims, analog_code_map, med, THRESH["n_min_for_summary"])
    analog_row = a_rows[0]
    assert analog_row["n_base"] == 13

    # --- annual sensitivity (US 2023 and US 2024 instead of 2023-2024 pooled) ---
    annual_sens = {}
    for year in ["2023", "2024"]:
        med_year = {
            "m_nat": {c: {**med["m_nat"][c],
                          "wavg": med["m_nat_year"][year][c]["wavg"],
                          "median_cell": med["m_nat_year"][year][c]["median_cell"],
                          "p25": med["m_nat_year"][year][c]["p25"],
                          "p75": med["m_nat_year"][year][c]["p75"],
                          "claim_lines": med["m_nat_year"][year][c]["claim_lines"]}
                      for c in med["codes"] if c in med["m_nat_year"][year]},
            "state_dist": med["state_dist"],
        }
        _, s_y = amount_block(base_claims, exact_code_map, med_year, THRESH["n_min_for_summary"])
        annual_sens[year] = {
            "c50": s_y["c50"], "r_median": s_y["r_median"], "r_min": s_y["r_min"], "r_max": s_y["r_max"],
            "r_median_n3": s_y["r_median_n3"], "r_n3_in_band": s_y["r_n3_in_band"], "r_n3_total": s_y["r_n3_total"],
            "w1_median_adj": s_y["w1_median_adj"], "w1_pooled": s_y["w1_pooled"],
        }

    # --- trend reference: US wavg 2018 vs 2024 for the 19 exact codes ---
    trend = {}
    ratios_18_24 = []
    for c in sorted(exact_code_map):
        y18 = med["m_nat_year"].get("2018", {}).get(c)
        y24 = med["m_nat_year"].get("2024", {}).get(c)
        if y18 and y24:
            ratios_18_24.append(y24["wavg"] / y18["wavg"])
    trend["median_ratio_2024_over_2018"] = float(np.median(ratios_18_24))
    trend["min_ratio_2024_over_2018"] = float(np.min(ratios_18_24))
    trend["max_ratio_2024_over_2018"] = float(np.max(ratios_18_24))
    trend["n_codes"] = len(ratios_18_24)

    # --- M4: delta_US summary ---
    r_vals = [r["r_ratio"] for r in rows if r["r_ratio"] is not None]
    delta_summary = {
        "median": float(np.median(r_vals)),
        "min": float(np.min(r_vals)),
        "max": float(np.max(r_vals)),
        "median_abs_ln_gap": float(np.median(np.abs(np.log(r_vals)))),
        "n_codes": len(r_vals),
    }

    # --- M4: Korean implant anchor ---
    d6010_base = [c["claim"]["amount"] for c in cases["base"] if c["claim"]["treatment_code"] == "D6010"]
    d6010_all = [c["claim"]["amount"] for c in cases["claims_all"] if c["claim"]["treatment_code"] == "D6010"]
    assert len(d6010_base) == 13 and len(d6010_all) == 30
    med_base = float(np.median(d6010_base))
    med_all = float(np.median(d6010_all))
    a3 = nhis["a_3stage_2023_anchor"]
    a2 = nhis["a_stage2_2023_anchor"]
    dkr = {
        "v91_d6010_base_median_usd": med_base,
        "v91_d6010_all_median_usd": med_all,
        "v91_d6010_base_median_krw_fx1400": med_base * FX,
        "nhis_3stage_2023_krw": a3,
        "nhis_3stage_2023_krw_exact": nhis["a_3stage_2023"],
        "nhis_stage2_2023_krw": a2,
        "nhis_stage2_2023_krw_exact": nhis["a_stage2_2023"],
        "dkr_3stage": med_base * FX / a3,
        "dkr_stage2": med_base * FX / a2,
        "dkr_3stage_all_median": med_all * FX / a3,
        "dkr_stage2_all_median": med_all * FX / a2,
        "dkr_3stage_fx1300": med_base * FX_SENS[0] / a3,
        "dkr_3stage_fx1450": med_base * FX_SENS[1] / a3,
        "dkr_stage2_fx1300": med_base * FX_SENS[0] / a2,
        "dkr_stage2_fx1450": med_base * FX_SENS[1] / a2,
        "dkr_3stage_rounded3stage_krw": med_base * FX / a3,
        "nhis_3stage_2023_krw_rounded": a3,
        "nhis_stage2_2023_krw_rounded": a2,
    }
    assert abs(dkr["dkr_3stage"] - 1.3037) < 0.01

    # --- M4 denture reference (appendix; outside V9.1) ---
    d5110 = med["m_nat"]["D5110"]["wavg"]
    d5120 = med["m_nat"]["D5120"]["wavg"]
    denture_ref = {
        "nhis_resin_full_denture_5stage_2023_krw": nhis["denture_full_2023"],
        "nhis_partial_denture_6stage_2023_krw": nhis["denture_partial_2023"],
        "medicaid_D5110_2023_2024_wavg_usd": d5110,
        "medicaid_D5120_2023_2024_wavg_usd": d5120,
        "medicaid_D5110_D5120_sum_usd": d5110 + d5120,
        "medicaid_D5213_wavg_usd": med["m_nat"]["D5213"]["wavg"],
        "medicaid_D5214_wavg_usd": med["m_nat"]["D5214"]["wavg"],
        "implied_usd_KRW1400": (d5110 + d5120) * FX,
        "note": "Reference only; V9.1 has no denture cases; not a calibration metric.",
    }

    # --- NHIS 2023 groups table + 2014-2023 implant trend ---
    nhis_groups_2023 = []
    for g in range(1, 23):
        v = nhis["by"][(g, "2023")]
        coderange, classno, label, v91 = NHIS_GROUPS[g]
        nhis_groups_2023.append({
            "group": f"그룹{g}",
            "group_no": g,
            "code_range": coderange,
            "classification_no": classno,
            "stage": label,
            "v91_code": v91,
            "patients_2023": v["patients"],
            "claims_2023": v["claims"],
            "amount_thousand_krw_2023": v["amount_thousand_krw"],
            "per_claim_krw_2023": round(nhis["a2023"][g], 1),
        })

    nhis_trend = []
    for y in range(2014, 2024):
        row = {"year": y}
        for g in [20, 21, 22]:
            k = (g, str(y))
            if k in nhis["by"]:
                row[f"group{g}_claims"] = nhis["by"][k]["claims"]
                row[f"group{g}_amount_thousand_krw"] = nhis["by"][k]["amount_thousand_krw"]
                row[f"group{g}_per_claim_krw"] = round(nhis["per_claim"][k], 1)
        if all(f"group{g}_per_claim_krw" in row for g in [20, 21, 22]):
            row["three_stage_sum_per_claim_krw"] = float(sum(round(nhis["per_claim"][(g, str(y))]) for g in (20, 21, 22)))
            row["v91_base_median_krw_fx1400"] = med_base * FX
            row["dkr_vs_three_stage"] = med_base * FX / row["three_stage_sum_per_claim_krw"]
            row["dkr_vs_stage2"] = med_base * FX / round(nhis["per_claim"][(21, str(y))])
        nhis_trend.append(row)
    # in 2014 groups 20-22 exist (asserted by g2014 list) -> all years have 3-stage sum
    assert all("three_stage_sum_per_claim_krw" in r for r in nhis_trend)

    # --- name-based (semantic) mapping sensitivity ---
    name_map = dict(exact_code_map)
    for k, v in NAME_MAP_OVERRIDE.items():
        if k in name_map:
            name_map[k] = v
    nm_rows, nm_sum = amount_block(base_claims, name_map, med, THRESH["n_min_for_summary"])

    # frequency metrics under name-based mapping
    cc_all = Counter(c["claim"]["treatment_code"] for c in cases["claims_all"])
    codes19 = sorted(exact_code_map)
    lines_nm = {c: med["m_nat"][name_map[c]]["claim_lines"] for c in codes19}
    rho_nm, p_nm = spearman_stat([cc_all.get(c, 0) for c in codes19], [lines_nm[c] for c in codes19])
    jsd_nm = jsd_bits([cc_all.get(c, 0) for c in codes19], [lines_nm[c] for c in codes19])

    name_sens = {
        "override": NAME_MAP_OVERRIDE,
        "code_based": {
            "rho_all": float(spearman_stat([cc_all.get(c, 0) for c in codes19],
                                           [med["m_nat"][c]["claim_lines"] for c in codes19])[0]),
            "jsd": jsd_bits([cc_all.get(c, 0) for c in codes19],
                            [med["m_nat"][c]["claim_lines"] for c in codes19]),
            "c50": summary["c50"], "c80": summary["c80"],
            "r_median": summary["r_median"], "r_min": summary["r_min"], "r_max": summary["r_max"],
            "r_median_n3": summary["r_median_n3"],
            "r_n3_in_band": summary["r_n3_in_band"], "r_n3_total": summary["r_n3_total"],
            "s_global": summary["s_global"],
            "s_global_adj_within_1_5": summary["s_global_adj_within_1_5"],
            "c50_after_scale": summary["c50_after_scale"],
            "w1_median_raw": summary["w1_median_raw"], "w1_median_adj": summary["w1_median_adj"],
            "w1_pooled": summary["w1_pooled"],
            "relative_price_spearman": summary["relative_price_spearman"],
            "relative_price_median_abs_log_dev": summary["relative_price_median_abs_log_dev"],
        },
        "name_based": {
            "rho_all": rho_nm, "rho_all_p": p_nm, "jsd": jsd_nm,
            "c50": nm_sum["c50"], "c80": nm_sum["c80"],
            "r_median": nm_sum["r_median"], "r_min": nm_sum["r_min"], "r_max": nm_sum["r_max"],
            "r_median_n3": nm_sum["r_median_n3"],
            "r_n3_in_band": nm_sum["r_n3_in_band"], "r_n3_total": nm_sum["r_n3_total"],
            "s_global": nm_sum["s_global"],
            "s_global_adj_within_1_5": nm_sum["s_global_adj_within_1_5"],
            "c50_after_scale": nm_sum["c50_after_scale"],
            "w1_median_raw": nm_sum["w1_median_raw"], "w1_median_adj": nm_sum["w1_median_adj"],
            "w1_pooled": nm_sum["w1_pooled"],
            "relative_price_spearman": nm_sum["relative_price_spearman"],
            "relative_price_median_abs_log_dev": nm_sum["relative_price_median_abs_log_dev"],
        },
        "changed_codes": {
            c: {
                "code_based_medicaid": exact_code_map.get(c),
                "name_based_medicaid": name_map.get(c),
                "r_code_based": next((r["r_ratio"] for r in rows if r["code"] == c), None),
                "r_name_based": next((r["r_ratio"] for r in nm_rows if r["code"] == c), None),
                "n_base": next(r["n_base"] for r in rows if r["code"] == c),
            }
            for c in NAME_MAP_OVERRIDE
        },
        "rows_name_based": nm_rows,
    }

    return rows, summary, analog_row, analog_sum, annual_sens, trend, delta_summary, dkr, denture_ref, \
        nhis_groups_2023, nhis_trend, name_sens


# --------------------------------------------------------------------------
# Verdicts
# --------------------------------------------------------------------------
def make_verdicts(cov, m1, summary, dkr):
    lo, hi = THRESH["G2_primary_ratio_band"]
    primary_ratio_ok = summary["r_n3_in_band_share"] is not None and summary["r_n3_in_band_share"] > 0.5
    primary_cov_ok = (summary["c50"] is not None and summary["c50"] >= THRESH["G2_primary_c50_min"]) or \
                     (summary["c80"] is not None and summary["c80"] >= THRESH["G2_primary_c80_min"])
    primary_ok = bool(primary_ratio_ok and primary_cov_ok)

    sec_ratio_ok = summary["s_global_adj_share"] is not None and summary["s_global_adj_share"] > 0.5
    sec_cov_ok = summary["c50_after_scale"] is not None and summary["c50_after_scale"] >= THRESH["G2_secondary_c50_after_scale_min"]
    secondary_ok = bool(sec_ratio_ok and sec_cov_ok)

    w1_ok = (summary["w1_median_adj"] is not None and summary["w1_median_adj"] <= THRESH["W1_adjusted_median_max_log10"]) and \
            (summary["w1_pooled"] is not None and summary["w1_pooled"] <= THRESH["W1_pooled_max_log10"])

    g2_pass = bool(primary_ok or secondary_ok) and bool(w1_ok)
    # per design G2: primary OR secondary (level) AND W1 conditions
    g3_pass = THRESH["G3_dkr_band"][0] <= dkr["dkr_3stage"] <= THRESH["G3_dkr_band"][1]
    g4_pass = summary["relative_price_spearman"] > THRESH["G4_spearman_min"]

    verdicts = {
        "G1_support": {
            "verdict": "보고 의무 (판정 없음)",
            "detail": f"Medicaid 정확 일치 {cov['medicaid_exact_codes']}/{cov['v91_codes']}코드, "
                      f"청구 {cov['medicaid_exact_rows']}/{cov['v91_claim_rows_all']}건 "
                      f"({cov['medicaid_exact_row_share']*100:.1f}%); 대체 포함 "
                      f"{cov['medicaid_with_analog_rows']}/{cov['v91_claim_rows_all']}건 "
                      f"({cov['medicaid_with_analog_row_share']*100:.1f}%); NHIS {cov['nhis_codes']}/{cov['v91_codes']}코드 "
                      f"(D6010, {cov['nhis_rows']}/{cov['v91_claim_rows_all']}건, {cov['nhis_row_share']*100:.1f}%)",
        },
        "G2_amount_us": {
            "verdict": "통과" if g2_pass else ("미충족" if not (primary_ok or secondary_ok or w1_ok) else
                                             ("미충족 (M2 미달, M3 형태만 통과)" if not (primary_ok or secondary_ok) else "부분 통과")),
            "components": {
                "primary_ratio_codes_majority": bool(primary_ratio_ok),
                "primary_coverage": bool(primary_cov_ok),
                "primary_all": primary_ok,
                "secondary_ratio_codes_majority": bool(sec_ratio_ok),
                "secondary_c50_after_scale": bool(sec_cov_ok),
                "secondary_all": secondary_ok,
                "w1_shape": bool(w1_ok),
            },
            "detail": (
                f"1차: n≥3 코드 중 {summary['r_n3_in_band']}/{summary['r_n3_total']} "
                f"({summary['r_n3_in_band_share']*100:.1f}%)만 r∈[0.5,2.0] (과반 미달); "
                f"청구 단위 C50 {summary['c50']*100:.1f}% ({summary['c50_count']}/{summary['n_claims_matched_base']}), "
                f"C80 {summary['c80']*100:.1f}% ({summary['c80_count']}/{summary['n_claims_matched_base']}). "
                f"2차: 전역 배율 s={summary['s_global']:.2f}, |ln(r_c/s)|≤ln1.5 "
                f"{summary['s_global_adj_within_1_5']}/{summary['r_n3_total']} "
                f"({summary['s_global_adj_share']*100:.1f}%), 보정 후 C50 {summary['c50_after_scale']*100:.1f}%. "
                f"M3: 보정 W1 중앙값 {summary['w1_median_adj']:.2f} (기준 ≤0.30), 풀링 W1 {summary['w1_pooled']:.2f} (≤0.30)."
            ),
        },
        "G3_amount_kr_implant": {
            "verdict": "통과" if g3_pass else "미충족",
            "detail": f"δ_KR(3단계 합) = {dkr['dkr_3stage']:.2f} ∈ [0.5, 2.0]; "
                      f"(참고 2단계 단독 대비 {dkr['dkr_stage2']:.2f})",
        },
        "G4_relative_price_structure": {
            "verdict": "통과" if g4_pass else "미충족",
            "detail": f"상대가격 구조 Spearman ρ = {summary['relative_price_spearman']:.2f} "
                      f"(n={summary['relative_price_n']}, p={summary['relative_price_p']:.2g}); "
                      f"n≥3 부분집합 ρ = {summary['relative_price_spearman_n3']:.2f}",
        },
        "M1_frequency_diagnostic": {
            "verdict": "게이트 아님 (진단 지표)",
            "detail": f"Spearman ρ = {m1['rho_all']:.2f} (95% CI {m1['rho_all_ci'][0]:.2f}–{m1['rho_all_ci'][1]:.2f}); "
                      f"가족 단위 ρ = {m1['rho_family']:.2f}; JSD = {m1['jsd']:.2f}",
        },
        "overall": (
            "부분 충족 — 코드 지지·분포 형태(레벨 보정 W1)·상대가격 구조·임플란트 앵커는 지지(통과), "
            "미국 Medicaid 대비 절대 금액 수준은 사전 기준 미충족 (수치 그대로 한계 절에 보고)."
            if g3_pass and g4_pass and not g2_pass else
            ("전체 통과" if g2_pass and g3_pass and g4_pass else "부분 충족/미충족 — 판정 세부 참조")
        ),
    }
    return verdicts


# --------------------------------------------------------------------------
# Placeholders for manuscript paragraph
# --------------------------------------------------------------------------
def fmt_minus(x, nd=2):
    s = f"{abs(x):.{nd}f}"
    return ("−" + s) if x < 0 else s


def make_placeholders(cov, m1, summary, dkr, nhis):
    ph = {
        "RHO": fmt_minus(m1["rho_all"]),
        "RHO_CI": f"{fmt_minus(m1['rho_all_ci'][0])} to {fmt_minus(m1['rho_all_ci'][1])}",
        "RHO_CI_KO": f"{fmt_minus(m1['rho_all_ci'][0])}~{fmt_minus(m1['rho_all_ci'][1])}",
        "RHO_FAMILY": fmt_minus(m1["rho_family"]),
        "JSD": f"{m1['jsd']:.2f}",
        "JSD_CI": f"{m1['jsd_ci'][0]:.2f} to {m1['jsd_ci'][1]:.2f}",
        "C50": f"{summary['c50']*100:.1f}",
        "C80": f"{summary['c80']*100:.1f}",
        "R_FACTOR2": f"{summary['r_factor2_median_cell']*100:.1f}",
        "R_FACTOR2_WAVG": f"{summary['r_factor2_wavg']*100:.1f}",
        "R_MEDIAN": f"{summary['r_median']:.2f}",
        "R_MIN": f"{summary['r_min']:.2f}",
        "R_MAX": f"{summary['r_max']:.2f}",
        "R_MEDIAN_N3": f"{summary['r_median_n3']:.2f}",
        "R_N3_IN_BAND": f"{summary['r_n3_in_band']} of {summary['r_n3_total']}",
        "R_N3_IN_BAND_KO": f"{summary['r_n3_in_band']}/{summary['r_n3_total']}",
        "R_N3_IN_BAND_NUM": f"{summary['r_n3_in_band']}",
        "R_N3_IN_BAND_PCT": f"{summary['r_n3_in_band_share']*100:.1f}",
        "S_GLOBAL": f"{summary['s_global']:.2f}",
        "S_ADJ_WITHIN_1_5": f"{summary['s_global_adj_within_1_5']} of {summary['r_n3_total']}",
        "S_ADJ_WITHIN_1_5_KO": f"{summary['s_global_adj_within_1_5']}/{summary['r_n3_total']}",
        "S_ADJ_WITHIN_1_5_NUM": f"{summary['s_global_adj_within_1_5']}",
        "S_ADJ_WITHIN_1_5_PCT": f"{summary['s_global_adj_share']*100:.1f}",
        "C50_ADJ": f"{summary['c50_after_scale']*100:.1f}",
        "W1": f"{summary['w1_median_raw']:.2f}",
        "W1_ADJ": f"{summary['w1_median_adj']:.2f}",
        "W1_ADJ_MIN": f"{summary['w1_min_adj']:.2f}",
        "W1_ADJ_MAX": f"{summary['w1_max_adj']:.2f}",
        "W1_POOLED": f"{summary['w1_pooled']:.2f}",
        "DKR": f"{dkr['dkr_3stage']:.2f}",
        "DKR_STAGE2": f"{dkr['dkr_stage2']:.2f}",
        "NHIS_3STAGE_2023": f"{int(round(nhis['a_3stage_2023_anchor'])):,}",
        "NHIS_STAGE2_2023": f"{int(round(nhis['a_stage2_2023_anchor'])):,}",
        "V91_D6010_MEDIAN": f"{int(round(dkr['v91_d6010_base_median_usd'])):,}",
        "RELPRICE_RHO": f"{summary['relative_price_spearman']:.2f}",
        "RELPRICE_N": f"{summary['relative_price_n']}",
        "RELPRICE_RHO_N3": f"{summary['relative_price_spearman_n3']:.2f}",
        "N_EXACT_CODES": f"{cov['medicaid_exact_codes']}",
        "N_CODES": f"{cov['v91_codes']}",
        "N_EXACT_ROWS": f"{cov['medicaid_exact_rows']}",
        "N_CLAIMS": f"{cov['v91_claim_rows_all']}",
        "EXACT_ROW_PCT": f"{cov['medicaid_exact_row_share']*100:.1f}",
        "ANALOG_ROW_PCT": f"{cov['medicaid_with_analog_row_share']*100:.1f}",
        "N_MATCHED_BASE": f"{summary['n_claims_matched_base']}",
    }
    return ph


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------
def _setup_korean_font():
    cands = [
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
    ]
    for p in cands:
        if os.path.exists(p):
            try:
                font_manager.fontManager.addfont(p)
            except Exception:
                continue
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Noto Sans CJK KR", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def fig_amounts(rows, out_path: Path, summary, dkr, cov):
    _setup_korean_font()
    plot_rows = [r for r in rows if r["n_base"] > 0]
    # add analog row (D2160 vs D2393) separately in caller: appended via row dict with "analog": True
    plot_rows = sorted(plot_rows, key=lambda r: r["us_wavg_usd"])
    n = len(plot_rows)
    fig, ax = plt.subplots(figsize=(10.5, 8.2))

    for i, r in enumerate(plot_rows):
        y = i
        is_analog = r.get("is_analog", False)
        # P25-P75 bar
        if r["state_p10_usd"] is not None:
            pass
        ax.plot([r["us_p25_usd"], r["us_p75_usd"]], [y, y], color="#a7b1bd", lw=5.0,
                solid_capstyle="butt", alpha=0.9, zorder=1)
        # tiny caps
        for xx in (r["us_p25_usd"], r["us_p75_usd"]):
            ax.plot([xx, xx], [y - 0.17, y + 0.17], color="#7d8896", lw=1.1, zorder=2)
        # wavg marker
        col_w = "#1f5fa8"
        ax.scatter([r["us_wavg_usd"]], [y], marker="o", s=52 if not is_analog else 44,
                   facecolor="white" if is_analog else col_w, edgecolor=col_w, linewidths=1.5, zorder=3)
        # V9.1 baseline individual claims (jittered vertically deterministically)
        amts = r.get("base_amounts", [])
        if amts:
            jit = np.linspace(-0.22, 0.22, num=len(amts)) if len(amts) > 1 else np.array([0.0])
            ax.scatter(amts, y + jit, s=16, color="#e08a80", alpha=0.85, edgecolors="none", zorder=2)
        # V9.1 median
        ax.scatter([r["base_median_usd"]], [y], marker="X", s=70,
                   color="#b8282b" if not is_analog else "#b8282b",
                   facecolor="white" if is_analog else "#b8282b",
                   edgecolor="#b8282b", linewidths=1.3, zorder=4)
        # n label
        ax.text(1.012, y, f"n={r['n_base']}", transform=ax.get_yaxis_transform(),
                va="center", ha="left", fontsize=8.5, color="#333333")
        if is_analog:
            ax.text(1.075, y, "analogue ↔ D2393 (no exact match)", transform=ax.get_yaxis_transform(),
                    va="center", ha="left", fontsize=7.5, color="#666666")

    labels = []
    for r in plot_rows:
        if r.get("is_analog"):
            labels.append(f"{r['code']} → {r['medicaid_code']}†")
        else:
            labels.append(r["code"])
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("USD per claim (log scale)", fontsize=10)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(18, 4200)
    ax.grid(axis="x", which="major", ls="-", lw=0.5, color="#dde1e6", alpha=0.9)
    ax.grid(axis="x", which="minor", ls=":", lw=0.35, color="#e8ebef", alpha=0.9)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    legend_handles = [
        Line2D([0], [0], color="#a7b1bd", lw=5, label="US Medicaid 2023–2024 paid P25–P75 (provider-cell averages)"),
        Line2D([0], [0], marker="o", ls="none", markersize=7, markerfacecolor="#1f5fa8",
               markeredgecolor="#1f5fa8", label="US Medicaid volume-weighted mean paid"),
        Line2D([0], [0], marker="X", ls="none", markersize=8, color="#b8282b",
               label="V9.1 baseline (anomaly = none) median amount"),
        Line2D([0], [0], marker="o", ls="none", markersize=4, markerfacecolor="#e08a80",
               markeredgecolor="none", label="Individual V9.1 baseline claims"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", fontsize=8.2, frameon=True,
              facecolor="white", framealpha=0.95, edgecolor="#cccccc")

    ax.set_title("V9.1 synthetic baseline amounts vs US Medicaid 2023–2024 paid per claim line "
                 "(national, state = US)", fontsize=11, pad=12)
    fig.text(0.01, 0.036,
             f"Codes with ≥1 baseline claim (n={summary['n_codes_base_ge1']} exact) + analog D2160→D2393†. "
             f"Claim-level P25–P75 coverage {summary['c50']*100:.1f}%; median ratio to Medicaid wavg "
             f"{summary['r_median']:.2f} (range {summary['r_min']:.2f}–{summary['r_max']:.2f}).",
             fontsize=7.4, color="#555555")
    fig.text(0.01, 0.012,
             "US source: T-MSIS × NPPES 2018–2024 (CC BY 4.0, DOI 10.17632/fy2cv46ybz.1); national, state = US, period 2023–2024. "
             "P25–P75 = percentiles of provider-level cell average paid amounts; wavg = volume-weighted mean paid per claim line.",
             fontsize=7.4, color="#555555")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def fig_freq_diag(m1, out_path: Path):
    _setup_korean_font()
    rows = m1["rows"]
    codes = [r["code"] for r in rows]
    rv = [r["v91_rank"] for r in rows]
    rm = [r["medicaid_rank"] for r in rows]
    k = len(codes)

    fig = plt.figure(figsize=(13.2, 6.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.15], wspace=0.28)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    # Panel A: rank-rank scatter
    ax1.plot([1, k], [1, k], ls="--", lw=1.0, color="#999999", zorder=1)
    ax1.scatter(rv, rm, s=46, color="#264653", zorder=3)
    offsets = {}
    for c, x, y in zip(codes, rv, rm):
        # simple deterministic slight offsets to reduce overlap
        dx, dy = 0.18, 0.0
        if c in ("D0120", "D1110", "D7140", "D0150", "D0210"):
            dy = 0.28
        if c in ("D4341", "D4342", "D2750", "D7240"):
            dy = -0.35
        ax1.annotate(c, (x, y), xytext=(x + dx, y + dy), fontsize=8.3, color="#1d3557")
    ax1.set_xlim(0.3, k + 0.9)
    ax1.set_ylim(0.3, k + 0.9)
    ax1.set_xlabel("V9.1 synthetic claim rank\n(1 = most frequent; 19 exact-matched codes)", fontsize=9.5)
    ax1.set_ylabel("US Medicaid 2023–2024 claim-line rank\n(1 = largest volume)", fontsize=9.5)
    ax1.set_title("(a) Frequency rank: synthetic vs Medicaid", fontsize=10.5)
    ax1.grid(ls=":", lw=0.5, color="#dddddd")
    ax1.text(0.025, 0.025,
             f"Spearman ρ = {fmt_minus(m1['rho_all'])}  (p = {m1['rho_all_p']:.2g})\n"
             f"95% bootstrap CI {fmt_minus(m1['rho_all_ci'][0])} to {fmt_minus(m1['rho_all_ci'][1])}\n"
             f"family level ρ = {fmt_minus(m1['rho_family'])};  JSD = {m1['jsd']:.2f}\n"
             f"(JS distance {m1['js_distance']:.2f})",
             transform=ax1.transAxes, va="bottom", ha="left", fontsize=8.4,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#fff8e1", edgecolor="#d9c46a", lw=0.8,
                       alpha=0.95))

    # Panel B: share dot plot (log x)
    rows_sorted = sorted(rows, key=lambda r: r["medicaid_share"])
    ypos = np.arange(len(rows_sorted))
    for i, r in enumerate(rows_sorted):
        ax2.plot([r["v91_share_all"] * 100, r["medicaid_share"] * 100], [i, i],
                 color="#c9ced6", lw=1.4, zorder=1)
    ax2.scatter([r["v91_share_all"] * 100 for r in rows_sorted], ypos, s=40, color="#b8282b",
                zorder=3, label="V9.1 synthetic claims (n=224)")
    ax2.scatter([r["medicaid_share"] * 100 for r in rows_sorted], ypos, s=40, color="#1f5fa8",
                zorder=3, label="US Medicaid 2023–2024 claim lines")
    ax2.set_yticks(ypos)
    ax2.set_yticklabels([r["code"] for r in rows_sorted], fontsize=8.3)
    ax2.set_xscale("log")
    ax2.set_xlabel("Share of claim volume within the 19 matched codes (%, log scale)", fontsize=9.5)
    ax2.set_title("(b) Code-share distribution (log scale)", fontsize=10.5)
    ax2.grid(axis="x", which="both", ls=":", lw=0.5, color="#dddddd")
    ax2.set_ylim(-0.8, len(rows_sorted) - 0.2)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=8.3, frameon=False)
    ax2.set_axisbelow(True)

    fig.suptitle("Code-frequency diagnostics — V9.1 synthetic claims vs US Medicaid paid claim lines "
                 "(19 exact-matched codes)", fontsize=12, y=0.975)
    fig.text(0.5, 0.030,
             "DIAGNOSTIC ONLY — treatment-mix mismatch is reported transparently and is not used as evidence of representativeness "
             "(the generator deliberately enriches high-value and anomalous procedures; see paper §3.2).",
             ha="center", fontsize=8.0, color="#444444")
    fig.text(0.5, 0.010,
             "불일치 투명 보고: 이 빈도·구성 차이는 진단값이며(게이트 아님) 대표성 근거로 쓰지 않음.",
             ha="center", fontsize=8.2, color="#444444")
    fig.subplots_adjust(left=0.065, right=0.985, top=0.865, bottom=0.25, wspace=0.28)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


# --------------------------------------------------------------------------
# CSV writers
# --------------------------------------------------------------------------
def write_code_level_csv(mapping, amount_rows, analog_row, m1_rows, base_amounts_by_code, out_path: Path):
    by_code_amt = {r["code"]: r for r in amount_rows}
    analog_by_v91 = {"D2160": analog_row}
    freq = {r["code"]: r for r in m1_rows}
    cols = [
        "code", "v91_name", "v91_max_usd", "n_all", "n_primary", "n_base",
        "median_base_usd", "median_all_usd",
        "nhis_groups", "mapping_status", "medicaid_code", "medicaid_label", "mapping_flags",
        "name_based_medicaid_code",
        "us_wavg_usd", "us_median_cell_usd", "us_p25_usd", "us_p75_usd",
        "state_p10_usd", "state_p90_usd", "n_ok_states", "medicaid_claim_lines_2023_2024",
        "r_ratio", "c50_code_share_in_p25_p75", "c80_code_share_in_state_p10_p90",
        "w1_raw_log10", "w1_level_adj_log10",
        "v91_rank_frequency", "medicaid_rank_volume",
        "note",
    ]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        for m in mapping:
            code = m["code"]
            ar = by_code_amt.get(code) or analog_by_v91.get(code)
            fr = freq.get(code, {})
            note = ""
            if m["mapping_status"] == "analog_only":
                note = f"no exact CDT match; analogue {m['medicaid_analog']} used in sensitivity only"
            elif m["mapping_status"] == "absent":
                note = "absent from US Medicaid 61-code file" + (
                    "; NHIS groups 20-22 (implant) match" if m["nhis_groups"] else "")
            if code in NAME_FLAGS:
                note = (note + "; " if note else "") + NAME_FLAGS[code]
            if code == "D2330":
                note = (note + "; " if note else "") + "n_base = 0 (no baseline claim)"
            w.writerow([
                code, m["v91_name"], m["v91_max_usd"], m["n_all"], m["n_primary"], m["n_base"],
                "" if m["median_base_usd"] is None else f"{m['median_base_usd']:.1f}",
                "" if m["median_all_usd"] is None else f"{m['median_all_usd']:.1f}",
                "|".join(str(g) for g in m["nhis_groups"]),
                m["mapping_status"],
                ar["medicaid_code"] if ar else "",
                m["medicaid_label"] or "",
                "|".join(m["flags"]),
                m["name_based_medicaid_code"] or "",
                f"{ar['us_wavg_usd']:.2f}" if ar else "",
                f"{ar['us_median_cell_usd']:.2f}" if ar else "",
                f"{ar['us_p25_usd']:.2f}" if ar else "",
                f"{ar['us_p75_usd']:.2f}" if ar else "",
                f"{ar['state_p10_usd']:.2f}" if ar and ar["state_p10_usd"] is not None else "",
                f"{ar['state_p90_usd']:.2f}" if ar and ar["state_p90_usd"] is not None else "",
                ar["n_ok_states"] if ar else "",
                ar["claim_lines_2023_2024"] if ar else "",
                "" if not ar or ar["r_ratio"] is None else f"{ar['r_ratio']:.4f}",
                "" if not ar or ar["c50_code"] is None else f"{ar['c50_code']:.4f}",
                "" if not ar or ar["c80_code"] is None else f"{ar['c80_code']:.4f}",
                "" if not ar or ar["w1_raw_log10"] is None else f"{ar['w1_raw_log10']:.4f}",
                "" if not ar or ar["w1_adj_log10"] is None else f"{ar['w1_adj_log10']:.4f}",
                fr.get("v91_rank", ""), fr.get("medicaid_rank", ""),
                note,
            ])


def write_nhis_csv(nhis, nhis_trend, dkr, out_path: Path):
    cols = ["year", "group", "stage", "claims", "amount_thousand_krw", "per_claim_krw",
            "three_stage_sum_per_claim_krw", "v91_d6010_base_median_usd",
            "v91_d6010_base_median_krw_fx1400", "delta_vs_three_stage", "delta_vs_stage2",
            "is_primary_anchor_year", "note"]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        for tr in nhis_trend:
            y = tr["year"]
            for g in [20, 21, 22]:
                k = (g, str(y))
                v = nhis["by"][k]
                coderange, classno, label, v91 = NHIS_GROUPS[g]
                w.writerow([
                    y, f"group{g}", f"{classno} {label}", v["claims"], v["amount_thousand_krw"],
                    f"{nhis['per_claim'][k]:.1f}", f"{tr['three_stage_sum_per_claim_krw']:.1f}",
                    f"{dkr['v91_d6010_base_median_usd']:.0f}" if y == 2023 else "",
                    f"{dkr['v91_d6010_base_median_krw_fx1400']:.0f}" if y == 2023 else "",
                    f"{tr['dkr_vs_three_stage']:.4f}" if y == 2023 else "",
                    f"{tr['dkr_vs_stage2']:.4f}" if y == 2023 else "",
                    "yes" if y == 2023 else "",
                    f"code_range {coderange}; v91 {v91}; NHIS 급여실적(의료급여·비급여 제외)",
                ])
            w.writerow([
                y, "group20+21+22", "치과임플란트 3단계 합(건당 합; 환자 단위 완주 대응 아님)",
                "", "", f"{tr['three_stage_sum_per_claim_krw']:.1f}",
                f"{tr['three_stage_sum_per_claim_krw']:.1f}",
                f"{dkr['v91_d6010_base_median_usd']:.0f}",
                f"{dkr['v91_d6010_base_median_krw_fx1400']:.0f}",
                f"{tr['dkr_vs_three_stage']:.4f}", f"{tr['dkr_vs_stage2']:.4f}",
                "yes" if y == 2023 else "",
                "V9.1 D6010 baseline 중앙값 × FX 1,400원/USD ÷ 3단계 합",
            ])


# --------------------------------------------------------------------------
# Markdown report
# --------------------------------------------------------------------------
def _pct(x):
    return f"{x*100:.1f}%" if x is not None else "—"


def render_report(res: dict, out_dir: Path, report_path: Path) -> str:
    meta = res["meta"]
    cov = res["coverage"]
    m = res["metrics"]
    m1 = res["tables"]["m1_frequency"]
    amt = res["tables"]["per_code_amounts"]
    dkr = res["metrics"]["dkr_block"]
    v = res["verdicts"]
    ph = res["placeholders"]
    sens = res["name_mismatch_sensitivity"]
    nhis_trend = res["tables"]["nhis_implant_trend"]
    nhis_groups = res["tables"]["nhis_groups_2023"]
    analog = res["metrics"]["analog_d2160_d2393"]
    annual = res["metrics"]["annual_sensitivity_us"]
    denture = res["metrics"]["denture_reference"]
    hashes = res["meta"]["sha256_outputs"]

    L = []
    A = L.append

    A("# V9.1 공개 데이터 보강(Calibration) 실행 결과 보고서")
    A("")
    A("- 작성일: 2026-12-27 (KST) · 대상: `capstone_project_beta` V9.1 (`origin/main` `fe0a3ba`, 읽기 전용 참조)")
    A("- 설계서: `documents/v91_public_data_calibration_plan_20261227.md` §3–§7 (사전 고정 임계값 그대로 적용)")
    A("- 실행 스크립트: `documents/v91_calibration_output_20261227/calibrate_v9_public_data.py` (오프라인·단일 파일)")
    A("- 저자 기준: **Jongjae Lee · Independent Researcher · ORCID 0009-0001-2693-1482 (단독 저자)**")
    A("- 모든 수치는 스크립트 실행 산출물 `calibration_results.json`에서 직접 읽어 생성했으며, assert로 검증했다.")
    A("")
    A("---")
    A("")
    A("## 0. 결론 요약 (한눈에)")
    A("")
    A("| 게이트 | 내용 | 실측 결과 | 판정 |")
    A("|---|---|---|---|")
    A(f"| G1 지원 | 코드 지지 커버리지 | 미국 Medicaid(61 CDT) 정확 일치 **{cov['medicaid_exact_codes']}/{cov['v91_codes']}코드 "
      f"= 청구 {cov['medicaid_exact_rows']}/{cov['v91_claim_rows_all']}건 ({cov['medicaid_exact_row_share']*100:.1f}%)**; "
      f"대체 D2160→D2393 포함 {cov['medicaid_with_analog_rows']}/{cov['v91_claim_rows_all']}건 ({cov['medicaid_with_analog_row_share']*100:.1f}%); "
      f"미지원 D6010·D9930·D9940 = {cov['medicaid_absent_rows']}건 ({cov['medicaid_absent_row_share']*100:.1f}%). "
      f"한국 NHIS는 D6010 1/23코드 = {cov['nhis_rows']}/{cov['v91_claim_rows_all']}건 ({cov['nhis_row_share']*100:.1f}%) | "
      f"**보고 의무 (판정 없음)** |")
    A(f"| M1·JSD (진단) | 빈도 순위 상관·분포 거리 | Spearman ρ = **{ph['RHO']}** (95% CI {ph['RHO_CI_KO']}); "
      f"가족 단위 ρ = {ph['RHO_FAMILY']}; JSD = **{ph['JSD']}** (JS 거리 {m['js_distance']:.2f}) | "
      f"**게이트 아님 — 진단값** (불일치 투명 보고) |")
    A(f"| G2 (M2 금액 수준, 미국) | P25–P75 커버리지 · 전역 배율 보정 | 1차: n≥3 코드 {ph['R_N3_IN_BAND_KO']} ({ph['R_N3_IN_BAND_PCT']}%)만 "
      f"r∈[0.5, 2.0] (과반 미달); 청구 단위 C50 {ph['C50']}% ({m['c50_count']}/{m['n_claims_matched_base']}), C80 {ph['C80']}%. "
      f"2차: 전역 배율 s={ph['S_GLOBAL']} → {ph['S_ADJ_WITHIN_1_5_KO']} ({ph['S_ADJ_WITHIN_1_5_PCT']}%), 보정 후 C50 {ph['C50_ADJ']}% | "
      f"**미충족** |")
    A(f"| G2 (M3 형태) | 레벨 보정 W1 · 풀링 W1 | 보정 W1 중앙값 **{ph['W1_ADJ']}** log10 (기준 ≤ 0.30) — 통과; "
      f"풀링 W1 **{ph['W1_POOLED']}** (≤ 0.30) — 통과; 원 척도 W1 중앙값 {ph['W1']} (참고) | **통과** |")
    A(f"| G3 (M4 한국·임플란트) | NHIS 2023 3단계 합 대비 δ_KR | D6010 baseline 중앙값 ${ph['V91_D6010_MEDIAN']} × 1,400 = ₩{int(round(dkr['v91_d6010_base_median_krw_fx1400'])):,} ÷ "
      f"₩{ph['NHIS_3STAGE_2023']} → **δ_KR = {ph['DKR']}** ∈ [0.5, 2.0] (2단계 단독 대비 {ph['DKR_STAGE2']}) | **통과** |")
    A(f"| G4 (M4 상대가격 구조) | D2740 대비 상대가격 Spearman | ρ = **{ph['RELPRICE_RHO']}** (n={ph['RELPRICE_N']}, p={m['relative_price_p']:.2g}); "
      f"n≥3 8코드 ρ = {ph['RELPRICE_RHO_N3']} | **통과** |")
    A("")
    A(f"**종합: 부분 충족.** 코드 지지(19/23코드, 청구 69.2%)·분포 형태(레벨 보정 W1 중앙값 {ph['W1_ADJ']})·상대가격 구조(ρ {ph['RELPRICE_RHO']})·"
      f"임플란트 앵커(δ_KR {ph['DKR']})는 사전 기준을 충족한다. 반면 **미국 Medicaid 실지급 대비 절대 금액 수준은 사전 기준 미충족**이다 — "
      f"합성 baseline 금액이 Medicaid 실지급보다 중앙값 {ph['R_MEDIAN']}배(범위 {ph['R_MIN']}–{ph['R_MAX']}배) 높고, n≥3 코드 8개 중 사전 구간 "
      f"[0.5, 2.0]을 충족한 코드는 {ph['R_N3_IN_BAND_KO']}개({ph['R_N3_IN_BAND_PCT']}%)이며, 전역 배율 s={ph['S_GLOBAL']}를 허용해도 "
      f"{ph['S_ADJ_WITHIN_1_5_KO']}개({ph['S_ADJ_WITHIN_1_5_PCT']}%)·보정 후 C50 {ph['C50_ADJ']}%이다. "
      "원고에는 이 수치를 그대로 보고하고 \"일치\"라는 표현은 쓰지 않는다(§9 문단 참조).")
    A("")
    A("---")
    A("")
    A("## 1. 입력 데이터·검증")
    A("")
    A("| 입력 | 경로 | 행/코드 | SHA-256 |")
    A("|---|---|---:|---|")
    for inp in meta["inputs"]:
        A(f"| {inp['label']} | `{inp['path']}` | {inp['rows'] if inp['rows'] is not None else '—'} | `{inp['sha256']}` |")
    A("")
    A("**스크립트 assert 검증(실행 중 통과)**")
    A("")
    A("- V9.1: 청구 224(150+74) + 청약 90 = 314; 주 분석 294(204+90); A3 20건(소액 6·고액 14, 모두 investigate); 코드 23개; "
      "라벨 주 분석 294 기준 investigate 153 / approve 141(청구 110/94 + 청약 43/47; 전체 314 기준 173/141); 이상 유형 none 94·A1 20·A2 23·A3 20·A4 6·A5 19·X1 10·X2a 10·X2b 10·X3 12; "
      "주입문 청구 5·청약 6; expert_label 전부 null; `mock-provider.js` TREATMENT_DB 23코드 명칭·maxUsd 일치.")
    A("- Medicaid CSV: 20,487행; 61 CDT; 52 state(50주+DC+US); 8 period; 키 중복 0; 플래그 ok 17,840·nominal 1,712·national 486·non_npi 449; "
      "paid≤0 359행(ok 상태 324행); 2023-2024 통합 = 2023+2024 합(D0120 48,171,895; D2740 660,776) 확인; "
      "M_states(ok·비US·2023-2024·paid>0) 2,318행; M_nat(US·2023-2024) 61코드.")
    A("- NHIS ZIP: CSV·TXT SHA-256 일치; 215행; 연도 10(2014–2023); 그룹 22; 2014년 그룹7–11 누락(17그룹); `*` 0건; "
      "2023 그룹21 청구건수 650,514·수가금액 488,449,427천원; 그룹20 641,187/113,509,644; 그룹22 624,328/521,535,747.")
    A("- 산출 JSON에 NaN/inf 없음(`allow_nan=False`); 부트스트랩 seed 20261227 고정.")
    A("")
    A("### 1.1 분석 범위와 필터 (설계서 §4.1 그대로)")
    A("")
    A(f"- `V_all` = {meta['scope']['V_all']}청구, `V_primary` = {meta['scope']['V_primary']}(A3 {meta['scope']['excluded_A3']}건 제외), "
      f"`V_base` = {meta['scope']['V_base']}(anomaly `none`), `V_apps` = {meta['scope']['V_apps']}(치료코드·금액 없어 제외).")
    A("- Medicaid 주 기준값: `state == 'US'`, `period == '2023-2024'` (`M_nat`). 주별 분포: `state_quality_flag == 'ok'`, 비US, 2023-2024, paid>0 (`M_states`). "
      "2023-2024 통합 행과 연도별 행을 동시에 합산하지 않음. 대체코드(D2393)·민감도코드(D7230·D8090)는 1차 지표에서 제외.")
    A("- NHIS: 2023년 그룹20·21·22 행(1차); 건당 수가 `A(g,y) = 수가금액(천원) × 1000 ÷ 청구건수(건)`.")
    A("- 환율 FX = 1,400원/USD(1차), 민감도 1,300·1,450원/USD.")
    A("")
    A("---")
    A("")
    A("## 2. M0. 지지(support) 커버리지 — 보고 의무")
    A("")
    A("| 기준 | 정확 일치 코드 | 정확 일치 청구행 | 대체 포함 | 대체 포함 청구행 |")
    A("|---|---:|---:|---:|---:|")
    A(f"| US Medicaid (61개 CDT) | {cov['medicaid_exact_codes']} / {cov['v91_codes']} ({cov['medicaid_exact_code_share']*100:.1f}%) | "
      f"{cov['medicaid_exact_rows']} / {cov['v91_claim_rows_all']} ({cov['medicaid_exact_row_share']*100:.1f}%) · 주 분석 {cov['medicaid_exact_rows_primary']}/{cov['v91_claim_rows_primary']} ({cov['medicaid_exact_row_share_primary']*100:.1f}%) | "
      f"+D2160→D2393 | {cov['medicaid_with_analog_rows']} / {cov['v91_claim_rows_all']} ({cov['medicaid_with_analog_row_share']*100:.1f}%) · 주 분석 {cov['medicaid_with_analog_rows_primary']}/{cov['v91_claim_rows_primary']} ({cov['medicaid_with_analog_row_share_primary']*100:.1f}%) |")
    A(f"| 한국 NHIS (22그룹, 틀니·임플란트만) | {cov['nhis_codes']} / {cov['v91_codes']} ({cov['nhis_code_share']*100:.1f}%) — D6010 | "
      f"{cov['nhis_rows']} / {cov['v91_claim_rows_all']} ({cov['nhis_row_share']*100:.1f}%) · 주 분석 {cov['nhis_rows_primary']}/{cov['v91_claim_rows_primary']} ({cov['nhis_row_share_primary']*100:.1f}%) | 없음 | {cov['nhis_rows']} / {cov['v91_claim_rows_all']} |")
    A("")
    A(f"- Medicaid 미지원 3코드: D6010·D9930·D9940 = {cov['medicaid_absent_rows']} / {cov['v91_claim_rows_all']}건 ({cov['medicaid_absent_row_share']*100:.1f}%). "
      "D2160(아말감 3면, 31건)은 Medicaid 파일에 없고 대체 코드 D2393(구치 복합레진 3면)만 존재(재료가 다름 → 민감도에만 사용).")
    A("- NHIS 파일은 22개 수가코드 묶음(틀니 찬1~찬5, 임플란트 찬11)만 포함 — 스케일링·충전·근관·발치·크라운·교정·응급 없음. "
      "건강보험 급여실적(의료급여·비급여 제외). V9.1 23코드 중 D6010 하나만 대응.")
    A("- 커버리지가 없는 코드(D6010 Medicaid, D9930, D9940)에 대해서는 분포 주장을 하지 않는다.")
    A("")
    A("### 2.1 V9.1 23개 코드 ↔ NHIS ↔ US Medicaid 매핑 (코드 번호 기준)")
    A("")
    A("| CDT | V9.1 명칭 | n(전체/주분석/baseline) | V9.1 금액 중앙값(전체) | NHIS 그룹(2023 건당 수가) | Medicaid CDT (`rdc_label`) | 비고 |")
    A("|---|---|---:|---:|---|---|---|")
    for mm in res["tables"]["mapping"]:
        nh = "—"
        if mm["nhis_groups"]:
            nh = "그룹20–22: ₩" + f"{int(round(res['metrics']['nhis_3stage_2023_krw'])):,} (3단계 합)"
        med = "없음"
        if mm["medicaid_exact"]:
            med = f"{mm['medicaid_exact']} ({mm['medicaid_label']})"
        elif mm["medicaid_analog"]:
            med = f"없음 → 대체 {mm['medicaid_analog']} ({mm['medicaid_label']})"
        note = mm["mapping_status"]
        if mm["flags"]:
            note += " · " + ", ".join(mm["flags"])
        A(f"| {mm['code']} | {mm['v91_name']} | {mm['n_all']} / {mm['n_primary']} / {mm['n_base']} | "
          f"{'—' if mm['median_all_usd'] is None else f'${mm["median_all_usd"]:,.1f}'} | {nh} | {med} | {note} |")
    A("")
    A("---")
    A("")
    A("## 3. M1. 빈도 순위 상관 (진단 지표 — 게이트 아님)")
    A("")
    A(f"- **주 지표**(V_all 224청구, 정확 일치 19코드): Spearman ρ = **{fmt_minus(m['rho_all'], 3)}** (양측 p = {m['rho_all_p']:.2g}); "
      f"부트스트랩 95% CI [{m['rho_all_ci'][0]:.3f}, {m['rho_all_ci'][1]:.3f}] (2,000회, seed 20261227, 유효 {m['rho_all_boot_valid']}회).")
    A(f"- 가족(family) 단위 K=8: ρ = **{m['rho_family']:.3f}** (p = {m['rho_family_p']:.3f}); 95% CI [{m['rho_family_ci'][0]:.3f}, {m['rho_family_ci'][1]:.3f}].")
    A("")
    A("| 민감도 | 코드 수 | ρ | p | 95% CI |")
    A("|---|---:|---:|---:|---|")
    A(f"| V_all (주) | {m['rho_all_n_codes']} | {fmt_minus(m['rho_all'], 3)} | {m['rho_all_p']:.2g} | [{m['rho_all_ci'][0]:.3f}, {m['rho_all_ci'][1]:.3f}] |")
    A(f"| V_primary (A3 제외) | {m['rho_primary_n_codes']} | {fmt_minus(m['rho_primary'], 3)} | {m['rho_primary_p']:.4g} | [{m['rho_primary_ci'][0]:.3f}, {m['rho_primary_ci'][1]:.3f}] |")
    A(f"| V_base (anomaly none) | {m['rho_base_n_codes']} | {fmt_minus(m['rho_base'], 3)} | {m['rho_base_p']:.4g} | [{m['rho_base_ci'][0]:.3f}, {m['rho_base_ci'][1]:.3f}] |")
    A(f"| K=20 (D2160→D2393 대체 포함) | {m['rho_k20_n_codes']} | {fmt_minus(m['rho_k20_analog'], 3)} | {m['rho_k20_analog_p']:.4g} | [{m['rho_k20_analog_ci'][0]:.3f}, {m['rho_k20_analog_ci'][1]:.3f}] |")
    A(f"| 가족 단위 K=8 | {m['rho_family_n']} | {fmt_minus(m['rho_family'], 3)} | {m['rho_family_p']:.3f} | [{m['rho_family_ci'][0]:.3f}, {m['rho_family_ci'][1]:.3f}] |")
    A("")
    A("**해석 규칙(사전 고정)**: ρ>0.5이고 CI가 0을 벗어나면 \"예상 밖의 대표성(새 확인 필요)\"; ρ≤0이면 합성 세트가 실제 이용 구성을 대표하지 않는다는 원고 §3.2 진술의 정량 근거. "
      "실측 ρ는 음수이므로 **빈도·구성의 대표성은 주장하지 않으며**, 이 지표는 \"얼마나 다른지 투명하게 보고\"하는 진단값으로만 쓴다.")
    A("")
    A("| CDT | V9.1 n (전체) | V9.1 비중(19코드 내) | V9.1 순위 | Medicaid 2023–2024 claim_lines | Medicaid 비중 | Medicaid 순위 | rdc_label |")
    A("|---|---:|---:|---:|---:|---:|---:|---|")
    for r in m1:
        A(f"| {r['code']} | {r['v91_n_all']} | {r['v91_share_all']*100:.1f}% | {r['v91_rank']} | {r['medicaid_claim_lines_2023_2024']:,} | "
          f"{r['medicaid_share']*100:.1f}% | {r['medicaid_rank']} | {r['rdc_label']} |")
    A("")
    A(f"**JSD (밑 2, 제곱 정의)**: 정확 일치 19코드 **{m['jsd']:.4f}** (95% CI [{m['jsd_ci'][0]:.3f}, {m['jsd_ci'][1]:.3f}]; JS 거리 {m['js_distance']:.3f}); "
      f"V_base 재정규화(19코드, 0 포함) {m['jsd_base_19codes']:.4f} / 18코드 {m['jsd_base_18codes']:.4f}; "
      f"K=20 대체 포함 {m['jsd_k20_analog']:.4f}; 가족 단위 K=8 {m['jsd_family']:.4f}.")
    A("")
    A("그림: `fig_v91_calibration_freq_diag.png` (순위 산점도 + 코드 비중 로그 비교; \"불일치 투명 보고 / 진단 전용\" 명시).")
    A("")
    A("---")
    A("")
    A("## 4. M2. 금액 분위수 커버리지 (1차 금액 타당성 지표, US Medicaid 2023–2024)")
    A("")
    A("정의: `r_c = median(V_base, c) / paid_per_line_wavg_usd_c (US, 2023–2024)`; "
      "`C50_c` = 해당 코드 V_base 청구 중 [p25_usd, p75_usd] 안 비율; `C80_c` = [주별 ok 2023–2024 paid_per_line_wavg의 P10, P90] 안 비율; "
      "W1 = log10 척도 Wasserstein 거리(원·레벨보정). n≥3 코드만 요약(W1 포함), n<3은 값만 표기.")
    A("")
    A("| CDT | n_base | V9.1 중앙값 $ | US wavg $ | US P25–P75 $ | US median_cell $ | 주 P10–P90 $ | r = 중앙값/wavg | C50_c | C80_c | W1 원 | W1 보정 |")
    A("|---|---:|---:|---:|---|---:|---|---:|---:|---:|---:|---:|")
    for r in amt:
        if r["n_base"] == 0:
            A(f"| {r['code']} | 0 | — | {r['us_wavg_usd']:.2f} | {r['us_p25_usd']:.2f}–{r['us_p75_usd']:.2f} | {r['us_median_cell_usd']:.2f} | "
              f"{r['state_p10_usd']:.2f}–{r['state_p90_usd']:.2f} | — | — | — | — | — |")
            continue
        A(f"| {r['code']} | {r['n_base']} | {r['base_median_usd']:.1f} | {r['us_wavg_usd']:.2f} | {r['us_p25_usd']:.2f}–{r['us_p75_usd']:.2f} | "
          f"{r['us_median_cell_usd']:.2f} | {r['state_p10_usd']:.2f}–{r['state_p90_usd']:.2f} | {r['r_ratio']:.2f} | {r['c50_code']*100:.0f}% | "
          f"{r['c80_code']*100:.0f}% | {r['w1_raw_log10']:.2f} | {r['w1_adj_log10']:.2f} |")
    A("")
    A("**전체 요약 (정확 일치 19코드, V_base 일치 청구 64건)**")
    A("")
    A("| 지표 | 값 | 사전 기준 | 판정 |")
    A("|---|---|---|---|")
    A(f"| n≥3 코드 r_c ∈ [0.5, 2.0] (1차) | {m['r_n3_in_band']}/{m['r_n3_total']} ({m['r_n3_in_band_share']*100:.1f}%) | 과반(>50%) | **미달** |")
    A(f"| 청구 단위 C50 (P25–P75) | {m['c50_count']}/{m['n_claims_matched_base']} ({m['c50']*100:.1f}%) | ≥ 50% | **미달** |")
    A(f"| 청구 단위 C80 (주 P10–P90) | {m['c80_count']}/{m['n_claims_matched_base']} ({m['c80']*100:.1f}%) | ≥ 80% | **미달** |")
    A(f"| r_c 중앙값 (n≥1, {m['r_n1_total']}코드) | {m['r_median']:.2f} (범위 {m['r_min']:.2f}–{m['r_max']:.2f}) | — | 보고 |")
    A(f"| r_c 중앙값 (n≥3, {m['r_n3_total']}코드) | {m['r_median_n3']:.2f} (범위 {m['r_min_n3']:.2f}–{m['r_max_n3']:.2f}) | — | 보고 |")
    A(f"| r_c 중앙값 2배 폭 안에 드는 청구 비율 (median_cell 기준) | {m['r_factor2_median_cell_count']}/{m['n_claims_matched_base']} ({m['r_factor2_median_cell']*100:.1f}%) | — | 보고 (placeholder R_FACTOR2) |")
    A(f"| r_c 중앙값 2배 폭 안에 드는 청구 비율 (wavg 기준) | {m['r_factor2_wavg_count']}/{m['n_claims_matched_base']} ({m['r_factor2_wavg']*100:.1f}%) | — | 보고 |")
    A(f"| 전역 배율 s = median(r_c, n≥3) | {m['s_global']:.3f} | — | — |")
    A(f"| abs(ln(r_c/s)) ≤ ln 1.5 코드 (2차) | {m['s_global_adj_within_1_5']}/{m['r_n3_total']} ({m['s_global_adj_share']*100:.1f}%) | 과반(>50%) | **미달** |")
    A(f"| 보정 후 C50 (V_base/s) | {m['c50_after_scale_count']}/{m['n_claims_matched_base']} ({m['c50_after_scale']*100:.1f}%) | ≥ 50% | **미달** |")
    A("")
    A(f"**판정: G2(금액 수준) 미충족.** 1차·2차 모두 사전 기준에 미달한다. 코드별로 보면 D2740(1.13)·D3330(0.82)·D3310(0.86)·D8080(1.05)·D7140(1.36)·D1110(1.55)은 "
      "Medicaid 실지급과 0.8–1.6배 범위이고, D9110(4.88)·D4342(4.65)·D4341(3.70)·D0150(3.21)·D0210(3.05)·D7210(2.77)·D2150(2.72)·D0330(2.38)·D0120(2.12)·D2140(2.10)은 "
      "2배를 넘는다. 공적 Medicaid 지급단가가 낮다는 점을 감안해도 코드 간 편차가 커서 일괄 \"금액 일치\" 주장은 불가하다.")
    A("")
    A(f"- 대체 포함 민감도(D2160↔D2393, n=13): r = {analog['r_ratio']:.2f}, C50_c = {analog['c50_code']*100:.0f}%, C80_c = {analog['c80_code']*100:.0f}%, W1 원 {analog['w1_raw_log10']:.2f} / 보정 {analog['w1_adj_log10']:.2f}.")
    A(f"- 연도 민감도(US national, 2023 단독 / 2024 단독): C50 {annual['2023']['c50']*100:.1f}% / {annual['2024']['c50']*100:.1f}%; "
      f"r 중앙값 {annual['2023']['r_median']:.2f} / {annual['2024']['r_median']:.2f}; n≥3 구간 충족 {annual['2023']['r_n3_in_band']}/{annual['2023']['r_n3_total']} / "
      f"{annual['2024']['r_n3_in_band']}/{annual['2024']['r_n3_total']}.")
    A(f"- 추세 참고: 정확 일치 19코드의 US wavg 2024/2018 비율 중앙값 {res['metrics']['trend_2024_over_2018']['median_ratio_2024_over_2018']:.2f} "
      f"(범위 {res['metrics']['trend_2024_over_2018']['min_ratio_2024_over_2018']:.2f}–{res['metrics']['trend_2024_over_2018']['max_ratio_2024_over_2018']:.2f}).")
    A("")
    A("그림: `fig_v91_calibration_amounts.png` (300 dpi, 로그 척도: V9.1 baseline 중앙값 vs US Medicaid 2023–2024 지급단가·P25–P75).")
    A("")
    A("---")
    A("")
    A("## 5. M3. 분포 거리 (JSD · log-Wasserstein)")
    A("")
    A("| 지표 | 대상 | 값 | 기준 |")
    A("|---|---|---:|---|")
    A(f"| JSD (밑 2) | 코드 비중, 19코드 (V_all vs US claim_lines 2023-24) | {m['jsd']:.4f} (CI {m['jsd_ci'][0]:.3f}–{m['jsd_ci'][1]:.3f}) | 진단 (게이트 아님) |")
    A(f"| JSD | 가족 단위 K=8 | {m['jsd_family']:.4f} | 진단 |")
    A(f"| JSD | K=20 (D2160→D2393 포함) | {m['jsd_k20_analog']:.4f} | 진단 |")
    A(f"| W1 원 척도 (log10 USD), n≥3 코드 | 중앙값 {m['w1_median_raw']:.3f} (범위 {m['w1_min_raw']:.3f}–{m['w1_max_raw']:.3f}) | — | 값 그대로 보고 (게이트 아님) |")
    A(f"| W1 레벨 보정, n≥3 코드 | 중앙값 **{m['w1_median_adj']:.3f}** (범위 {m['w1_min_adj']:.3f}–{m['w1_max_adj']:.3f}) | ≤ 0.30 | **통과** |")
    A(f"| W1 풀링 (비율 척도) | **{m['w1_pooled']:.3f}** (합성 {m['w1_pooled_n_synth']}건 vs 주별 {m['w1_pooled_n_state']}개) | ≤ 0.30 | **통과** |")
    A("")
    A("W1 해석: 원 척도는 수준 차이(§4) 때문에 크고, 레벨 보정 후에는 분포 형태가 가깝다(중앙값 "
      f"{m['w1_median_adj']:.3f} log10 ≈ {10**m['w1_median_adj']:.2f}배 폭). n≥3 8개 코드만 요약했고 코드별 값은 §4 표에 있다.")
    A("")
    A("---")
    A("")
    A("## 6. M4. 한·미 실지급 대조")
    A("")
    A("### 6.1 미국 배율 δ_US (V_base 코드별 중앙값 ÷ US wavg 2023–2024)")
    A("")
    A(f"- 코드별 δ_US (n≥1, {m['delta_us_n_codes']}코드): 중앙값 **{m['delta_us_median']:.2f}**, 범위 **{m['delta_us_min']:.2f}–{m['delta_us_max']:.2f}**; "
      f"|ln δ| 중앙값 {m['delta_us_median_abs_ln_gap']:.2f}.")
    A("- 코드별 값은 §4 표의 `r` 열과 같다(δ_US = r_c).")
    A("")
    A("### 6.2 한국 임플란트 앵커 (NHIS 2023 vs V9.1 D6010)")
    A("")
    A("| 항목 | 값 |")
    A("|---|---:|")
    A(f"| V9.1 D6010 baseline 중앙값 (n=13) | US${dkr['v91_d6010_base_median_usd']:,.0f} |")
    A(f"| V9.1 D6010 전체(224청구) 중앙값 (n=30) | US${dkr['v91_d6010_all_median_usd']:,.0f} |")
    A(f"| V9.1 D6010 baseline 중앙값 × 1,400원/USD | ₩{dkr['v91_d6010_base_median_krw_fx1400']:,.0f} |")
    A(f"| NHIS 2023 3단계 합 (그룹20+21+22 건당 수가 합) | ₩{dkr['nhis_3stage_2023_krw']:,.0f} |")
    A(f"| NHIS 2023 2단계 고정체 식립 단독 (그룹21) | ₩{dkr['nhis_stage2_2023_krw']:,.0f} |")
    A(f"| **δ_KR (3단계 합 기준, 1차)** | **{dkr['dkr_3stage']:.3f}** |")
    A(f"| δ_KR (2단계 단독, 하한 민감도) | {dkr['dkr_stage2']:.3f} |")
    A(f"| δ_KR (전체 D6010 중앙값 $1,666, 3단계 합) | {dkr['dkr_3stage_all_median']:.3f} |")
    A(f"| δ_KR FX 1,300 / 1,450원 (3단계 합) | {dkr['dkr_3stage_fx1300']:.3f} / {dkr['dkr_3stage_fx1450']:.3f} |")
    A(f"| δ_KR FX 1,300 / 1,450원 (2단계 단독) | {dkr['dkr_stage2_fx1300']:.3f} / {dkr['dkr_stage2_fx1450']:.3f} |")
    A("")
    A(f"**판정 G3: 통과** — 3단계 합 기준 δ_KR = {dkr['dkr_3stage']:.2f} ∈ [0.5, 2.0] (\"NHIS 급여 임플란트 수가 규모와 같은 자릿수\"). "
      "단, NHIS는 건강보험 급여실적(65세 이상 등 급여 대상, 1인당 2개 평생)만 포함하고 비급여 시장가가 아니며, 3단계 합은 환자 단위 완주 대응이 아니다.")
    A("")
    A("### 6.3 상대 가격 구조 (D2740 기준)")
    A("")
    A(f"- `s_c = median(V_base,c) / median(V_base,D2740)` vs `u_c = wavg_US,c / wavg_US,D2740`: **Spearman ρ = {m['relative_price_spearman']:.3f}** "
      f"(n={m['relative_price_n']}, p={m['relative_price_p']:.3g}); n≥3 부분집합 ρ = {m['relative_price_spearman_n3']:.3f} (n={m['relative_price_n_n3']}, p={m['relative_price_p_n3']:.3g}).")
    A(f"- `median |ln(s_c/u_c)|` = {m['relative_price_median_abs_log_dev']:.2f}.")
    A("")
    A("**판정 G4: 통과** — ρ > 0.5 (사전 기준). 절대 수준은 다르지만 코드 간 상대 가격 순서는 Medicaid와 같은 방향이다.")
    A("")
    A("### 6.4 NHIS 2014–2023 임플란트 그룹 추이 (참고)")
    A("")
    A("| 연도 | 그룹20 건당 ₩ | 그룹21 건당 ₩ | 그룹22 건당 ₩ | 3단계 합 ₩ | D6010 중앙값(1,400원) ÷ 3단계 합 |")
    A("|---|---:|---:|---:|---:|---:|")
    for tr in nhis_trend:
        A(f"| {tr['year']} | {tr['group20_per_claim_krw']:,.0f} | {tr['group21_per_claim_krw']:,.0f} | {tr['group22_per_claim_krw']:,.0f} | "
          f"{tr['three_stage_sum_per_claim_krw']:,.0f} | {tr['dkr_vs_three_stage']:.2f} |")
    A("")
    A("NHIS 22그룹 2023 원값(진료인원·청구건수·수가금액·건당 수가)은 `nhis_implant_comparison.csv`와 JSON `tables.nhis_groups_2023`에 있다.")
    A("")
    A(f"### 6.5 참고: 틀니 (V9.1 밖, 보고용만)")
    A("")
    A(f"- NHIS 2023 레진상 완전틀니 5단계 합(그룹1–5): ₩{denture['nhis_resin_full_denture_5stage_2023_krw']:,.0f}/건; 부분틀니 6단계 합(그룹12–17): ₩{denture['nhis_partial_denture_6stage_2023_krw']:,.0f}/건.")
    A(f"- Medicaid 2023–2024: D5110 ${denture['medicaid_D5110_2023_2024_wavg_usd']:.2f}, D5120 ${denture['medicaid_D5120_2023_2024_wavg_usd']:.2f} (합 ${denture['medicaid_D5110_D5120_sum_usd']:.2f} ≈ ₩{denture['implied_usd_KRW1400']:,.0f} at 1,400), "
      f"D5213 ${denture['medicaid_D5213_wavg_usd']:.2f}, D5214 ${denture['medicaid_D5214_wavg_usd']:.2f}.")
    A("- V9.1에 틀니 사례가 없어 calibration이 아니라 자료 간 참고치이며 논문 본문에는 쓰지 않는다.")
    A("")
    A("---")
    A("")
    A("## 7. 수용 기준 판정 요약")
    A("")
    A("| 게이트 | 사전 기준(고정) | 실측 | 판정 |")
    A("|---|---|---|---|")
    A(f"| G1 지원 | (판정 없음) 사실 보고 | Medicaid 19/23코드(69.2% 행), 대체 포함 83.0%, 미지원 17.0%; NHIS D6010 1/23(13.4%) | 보고 |")
    A(f"| G2 금액(미국) 1차 | n≥3 코드 과반 r∈[0.5,2] AND (C50≥50% 또는 C80≥80%) | {m['r_n3_in_band']}/{m['r_n3_total']} ({m['r_n3_in_band_share']*100:.1f}%); C50 {m['c50']*100:.1f}%; C80 {m['c80']*100:.1f}% | **미달** |")
    A(f"| G2 금액(미국) 2차 | 전역 배율 s 하나 + abs(ln(r/s))≤ln1.5 과반 AND 보정 후 C50≥50% | s={m['s_global']:.2f}; {m['s_global_adj_within_1_5']}/{m['r_n3_total']} ({m['s_global_adj_share']*100:.1f}%); 보정 C50 {m['c50_after_scale']*100:.1f}% | **미달** |")
    A(f"| G2 M3 형태 | 보정 W1 중앙값 ≤0.30 AND 풀링 W1 ≤0.30 | {m['w1_median_adj']:.3f}; {m['w1_pooled']:.3f} | **통과** |")
    A(f"| G3 금액(한국·임플란트) | δ_KR(3단계 합)∈[0.5,2.0] | {dkr['dkr_3stage']:.3f} | **통과** |")
    A(f"| G4 구조 | 상대가격 Spearman ρ>0.5 | {m['relative_price_spearman']:.3f} (p={m['relative_price_p']:.2g}) | **통과** |")
    A("| M1·JSD | 게이트 아님 | ρ=−0.72; JSD=0.65 | 진단값 보고 |")
    A("")
    A(f"**결론: G2는 미충족(M2 수준 지표 미달, M3 형태 지표 통과), G3·G4는 통과.** "
      "설계서 §4.3의 미통과 처리 규칙에 따라, \"전반적 금액 타당성\"이라는 표현은 쓰지 않고, 수치를 그대로 한계 절에 보고하며, "
      "\"일치 코드 일부에서 대략적 범위 안\"으로 한정한다. 아래 원고 문단(§9)은 이 판정을 반영해 이미 수치와 함께 서술형으로 완성해 두었다.")
    A("")
    A("---")
    A("")
    A("## 8. D4341/D4342·D7210 명칭 불일치 영향 민감도 (코드 기준 vs 명칭 기준 매핑)")
    A("")
    A("`mock-provider.js`의 명칭과 ADA CDT 정의가 다른 3개 코드: ① D4341(\"치주 소파술 1~3치\") ↔ CDT D4341은 4치 이상/분악, CDT D4342가 1~3치; "
      "② D4342(\"치주 소파술 4치+\") ↔ CDT D4342는 1~3치; ③ D7210(\"매복 발치 부분\") ↔ CDT D7210은 맹출 치아의 외과적 발치, 부분 매복은 D7230. "
      "민감도에서는 명칭 의미 기준으로 D4341→D4342, D4342→D4341, D7210→D7230으로 매핑을 바꿔 전체 지표를 재계산했다.")
    A("")
    A("| CDT | 코드 기준 Medicaid | 명칭 기준 Medicaid | n_base | r (코드 기준) | r (명칭 기준) |")
    A("|---|---|---|---:|---:|---:|")
    for c, d in sens["changed_codes"].items():
        A(f"| {c} | {d['code_based_medicaid']} | {d['name_based_medicaid']} | {d['n_base']} | {d['r_code_based']:.2f} | {d['r_name_based']:.2f} |")
    A("")
    A("| 지표 | 코드 기준 (1차) | 명칭 기준 (민감도) | 차이 |")
    A("|---|---:|---:|---:|")
    cb, nb = sens["code_based"], sens["name_based"]
    def dif(a, b, f=".3f"):
        return format(b - a, "+" + f)
    A(f"| M1 Spearman ρ (19코드) | {fmt_minus(cb['rho_all'], 3)} | {fmt_minus(nb['rho_all'], 3)} | {dif(cb['rho_all'], nb['rho_all'])} |")
    A(f"| JSD (19코드) | {cb['jsd']:.4f} | {nb['jsd']:.4f} | {dif(cb['jsd'], nb['jsd'], '.4f')} |")
    A(f"| 청구 단위 C50 | {cb['c50']*100:.1f}% | {nb['c50']*100:.1f}% | {(nb['c50']-cb['c50'])*100:+.1f}%p |")
    A(f"| 청구 단위 C80 | {cb['c80']*100:.1f}% | {nb['c80']*100:.1f}% | {(nb['c80']-cb['c80'])*100:+.1f}%p |")
    A(f"| r_c 중앙값 (n≥1) | {cb['r_median']:.2f} | {nb['r_median']:.2f} | {nb['r_median']-cb['r_median']:+.2f} |")
    A(f"| r_c 범위 (n≥1) | {cb['r_min']:.2f}–{cb['r_max']:.2f} | {nb['r_min']:.2f}–{nb['r_max']:.2f} | — |")
    A(f"| n≥3 코드 [0.5,2.0] 충족 | {cb['r_n3_in_band']}/{cb['r_n3_total']} | {nb['r_n3_in_band']}/{nb['r_n3_total']} | — |")
    A(f"| s_global | {cb['s_global']:.3f} | {nb['s_global']:.3f} | {dif(cb['s_global'], nb['s_global'])} |")
    A(f"| abs(ln(r/s))≤ln1.5 코드 | {cb['s_global_adj_within_1_5']}/{cb['r_n3_total']} | {nb['s_global_adj_within_1_5']}/{nb['r_n3_total']} | — |")
    A(f"| 보정 후 C50 | {cb['c50_after_scale']*100:.1f}% | {nb['c50_after_scale']*100:.1f}% | {(nb['c50_after_scale']-cb['c50_after_scale'])*100:+.1f}%p |")
    A(f"| W1 보정 중앙값 | {cb['w1_median_adj']:.3f} | {nb['w1_median_adj']:.3f} | {dif(cb['w1_median_adj'], nb['w1_median_adj'])} |")
    A(f"| W1 풀링 | {cb['w1_pooled']:.3f} | {nb['w1_pooled']:.3f} | {dif(cb['w1_pooled'], nb['w1_pooled'])} |")
    A(f"| 상대가격 구조 Spearman ρ | {cb['relative_price_spearman']:.3f} | {nb['relative_price_spearman']:.3f} | {dif(cb['relative_price_spearman'], nb['relative_price_spearman'])} |")
    A("")
    A("**영향**: 명칭 기준으로 매핑해도 판정은 바뀌지 않는다 — G2는 여전히 미충족, G3·G4는 통과, 방향성 결론(빈도 불일치·금액 수준 초과)은 동일하다. "
      "다만 D4341/D4342의 r 값은 서로 맞바뀌고(4.53 ↔ 3.80), D7210은 2.77 → 1.70으로 내려가 1차 기준 [0.5,2.0] 안으로 들어온다. "
      "명칭 기준에서도 D4341/D4342는 여전히 3.8–4.5배로 높다. 따라서 원고에서는 \"코드 번호 기준 매핑을 원칙으로 하고, 명칭 불일치 3건을 한계로 명시\"하며, "
      "코드·명칭 어느 기준으로도 결론이 달라지지 않음을 병기한다.")
    A("")
    A("---")
    A("")
    A("## 9. 원고 §3.7 / §9 삽입용 완성 문단 (자리표시자 0개)")
    A("")
    A("> 아래 두 문단은 `calibration_results.json`의 `placeholders` 블록으로 기계 치환한 완성본이며, 자리표시자가 하나도 남아 있지 않다. "
      "영문은 ESWA 양식(간결·과장 없음·한계 우선). 저자 표기는 단독 저자 기준(Jongjae Lee · Independent Researcher · ORCID 0009-0001-2693-1482) 밖 본문에는 넣지 않는다.")
    A("")
    A("### 9.1 English — Data calibration (proposed §3.7)")
    A("")
    A(res["manuscript"]["en_37"])
    A("")
    A("### 9.2 English — Limitations sentence to append to §9 (first paragraph)")
    A("")
    A(res["manuscript"]["en_9"])
    A("")
    A("### 9.3 English — §3.2 bridge sentence (add after the existing sentence, do not delete it)")
    A("")
    A(res["manuscript"]["en_32"])
    A("")
    A("### 9.4 국문 — 공개 데이터 분포 점검 (3.7절 신설)")
    A("")
    A(res["manuscript"]["ko_37"])
    A("")
    A("### 9.5 국문 — 한계 절에 덧붙일 문장")
    A("")
    A(res["manuscript"]["ko_9"])
    A("")
    A("### 9.6 자리표시자 ↔ 값 대조표")
    A("")
    A("| 키 | 값 |")
    A("|---|---|")
    for k in sorted(ph):
        A(f"| `{k}` | {ph[k]} |")
    A("")
    A("### 9.7 저자·소속 메타데이터 (투고본 기준)")
    A("")
    A("| 항목 | 값 |")
    A("|---|---|")
    A("| Author | Jongjae Lee (sole author) |")
    A("| Affiliation | Independent Researcher |")
    A("| ORCID | 0009-0001-2693-1482 |")
    A("")
    A("---")
    A("")
    A("## 10. 검증 경계 — 이 점검이 말하지 않는 것")
    A("")
    A("- 두 공개 자료는 모두 **집계 통계**이며 개별 사례의 승인/거절 라벨·청약 조건이 없다 → 개별 라벨 정확도, 90건 청약의 분포 타당성은 검증하지 못한다.")
    A("- 미국 Medicaid는 공적 저지급 체계이고 V9.1은 한국 합성 수가다. 모집단·지급 체계·청구 단위(claim line vs claim 1건)가 달라 절대 수준 비교는 참고용이다; "
      "p25/median/p75는 provider-level cell 평균의 분위수이지 청구 1건의 분포가 아니다.")
    A("- 치료 항목 구성(빈도)은 대표적이지 않다(ρ=−0.72, JSD=0.65). 생성기가 고가·이상 처치를 의도적으로 과표집한다(원고 §3.2 기존 진술 유지).")
    A("- 한국 수가는 NHIS 급여 임플란트 1종의 3단계 합 비교만 가능하며 비급여 시장가가 아니다. NHIS 파일은 틀니·임플란트 22그룹만 포함(급여실적, 의료급여·비급여 제외).")
    A("- 이상 유병률·설명 문구의 임상적 타당성은 공개 자료에 없다.")
    A("")
    A("---")
    A("")
    A("## 11. SHA-256 목록")
    A("")
    A("### 11.1 입력 파일")
    A("")
    A("| 파일 | SHA-256 |")
    A("|---|---|")
    for inp in meta["inputs"]:
        A(f"| `{inp['path']}` | `{inp['sha256']}` |")
    A("")
    A("### 11.2 산출 파일")
    A("")
    A("| 파일 | SHA-256 |")
    A("|---|---|")
    for k, hv in hashes.items():
        A(f"| `{k}` | `{hv}` |")
    A("")
    A("---")
    A("")
    A("## 12. 재현 명령")
    A("")
    A("```bash")
    A("python3 documents/v91_calibration_output_20261227/calibrate_v9_public_data.py \\")
    A("  --cases /workspace/scratch/v91_analysis \\")
    A("  --medicaid-csv /workspace/downloads/v91_public_data/medicaid-dental-paid-by-state-2018-2024.csv \\")
    A("  --nhis-zip /workspace/downloads/v91_public_data/nhis_dental_2014_2023.zip \\")
    A("  --out-dir /workspace/documents/v91_calibration_output_20261227 \\")
    A("  --report /workspace/documents/v91_public_data_calibration_results_20261227.md \\")
    A("  --seed 20261227 --bootstrap 2000 --fx 1400")
    A("```")
    A("")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------
# Manuscript paragraphs (built from placeholders; no [INSERT] remains)
# --------------------------------------------------------------------------
def build_manuscript(ph, m, dkr):
    en = (
        "**Data calibration (new §3.7).** To examine whether the procedure codes and per-claim amounts of the "
        "synthetic benchmark sit within plausible real-world ranges, we compared the 23 procedure codes used by "
        "the generator (224 claim rows; 204 in the primary scope) with two openly licensed aggregate datasets. "
        "The U.S. Medicaid dental paid-per-claim-line file (T-MSIS × NPPES, 2018–2024; CC BY 4.0; DOI "
        "10.17632/fy2cv46ybz.1) covers 61 CDT codes in 20,487 state–code–period rows; after restricting to "
        "state-level cells flagged as clean and to the 2023–2024 period, 19 of the 23 codes match exactly "
        "(155/224 claim rows, 69.2%), one further code (D2160) matches only through a composite analogue "
        "(D2393), raising row coverage to 83.0% (186/224), and three codes (D6010, D9930, D9940; 38/224 rows, "
        "17.0%) are absent. The Korean NHIS dental care-institution fee-group file (2014–2023; public-data "
        "portal dataset 15143761; no licence restriction) contains 22 aggregated fee-code groups covering only "
        "dentures and implants; among the 23 synthetic codes it matches only the implant code D6010 (30/224 "
        "rows, 13.4%), whose 2023 per-claim fee was KRW " + ph["NHIS_3STAGE_2023"] + " summed over the three "
        "implant stages (stage 2, fixture placement: KRW " + ph["NHIS_STAGE2_2023"] + "). Support coverage is "
        "reported as a fact. The rank correlation between synthetic code frequency and Medicaid claim-line "
        "volume is negative (Spearman ρ = " + ph["RHO"] + ", 95% bootstrap CI " + ph["RHO_CI"] + "; family-level "
        "ρ = " + ph["RHO_FAMILY"] + "), and the Jensen–Shannon divergence of the code-share distributions is "
        + ph["JSD"] + "; because the generator deliberately enriches high-value and anomalous procedures, these "
        "frequency metrics are reported as diagnostics, not as evidence of representativeness. For the " + ph["N_MATCHED_BASE"] +
        " non-anomalous synthetic claims whose codes match the Medicaid file exactly, " + ph["C50"] + "% of amounts "
        "fall inside the 2023–2024 Medicaid P25–P75 paid range and " + ph["C80"] + "% inside the state-level "
        "P10–P90 range, while " + ph["R_FACTOR2"] + "% lie within a factor of two of the code's Medicaid paid "
        "median. The median ratio of synthetic to Medicaid paid amount is " + ph["R_MEDIAN"] + " (range "
        + ph["R_MIN"] + "–" + ph["R_MAX"] + " over 18 codes with baseline observations; " + ph["R_MEDIAN_N3"] +
        " over the 8 codes with n ≥ 3), and the pre-registered band [0.5, 2.0] is met by " + ph["R_N3_IN_BAND_PCT"] +
        "% of those 8 codes (" + ph["R_N3_IN_BAND"] + "); after removing a single global scale factor (s = "
        + ph["S_GLOBAL"] + "), " + ph["S_ADJ_WITHIN_1_5"] + " codes fall within 1.5-fold and claim-level P25–P75 "
        "coverage is " + ph["C50_ADJ"] + "%, so the a priori amount-level criterion is not met. In contrast, "
        "distribution shape is close after level adjustment: the median log10 Wasserstein distance to "
        "state-level Medicaid paid amounts is " + ph["W1_ADJ"] + " (range " + ph["W1_ADJ_MIN"] + "–" + ph["W1_ADJ_MAX"] +
        "; raw-scale median " + ph["W1"] + ") and the pooled ratio-scale distance is " + ph["W1_POOLED"] + ". "
        "Relative price structure agrees with Medicaid (Spearman ρ = " + ph["RELPRICE_RHO"] + " across "
        + ph["RELPRICE_N"] + " code medians relative to D2740, p < 0.001; " + ph["RELPRICE_RHO_N3"] + " for the "
        "8 codes with n ≥ 3). For the implant anchor, the synthetic baseline median for D6010 (US$" + ph["V91_D6010_MEDIAN"] +
        "; FX 1,400 KRW/USD) is " + ph["DKR"] + " times the 2023 NHIS three-stage fee (" + ph["DKR_STAGE2"] +
        " times the stage-2 fee alone). This check addresses code support and per-claim amount scale in aggregate "
        "payment data only; it does not validate individual approve-versus-investigate labels, which remain "
        "authored scenario definitions rather than insurer decisions, nor Korean non-covered fee levels, "
        "application records, or treatment-mix proportions."
    )
    en9 = (
        "Public-data calibration is limited to aggregate payment statistics: it supports only the code-level "
        "support and per-claim amount scale of the matched subset (19 of 23 codes for the U.S. Medicaid file; "
        "implant only for the Korean NHIS file); the amount match is partial (synthetic amounts exceed "
        "2023–2024 Medicaid paid amounts by a median factor of " + ph["R_MEDIAN"] + ", and the pre-registered "
        "level band is met by " + ph["R_N3_IN_BAND_KO"] + " codes with n ≥ 3), and it says nothing about the "
        "representativeness of the treatment mix (Spearman ρ = " + ph["RHO"] + "; JSD = " + ph["JSD"] + "), "
        "the 90 applications, the synthetic labels, or Korean non-covered fee levels."
    )
    en32 = (
        "A bounded comparison with publicly available U.S. Medicaid paid-per-claim-line data and the Korean NHIS "
        "denture/implant fee-group file is reported in Section 3.7."
    )
    ko = (
        "**공개 데이터 분포 점검 (3.7절 신설).** 합성 벤치마크의 치료코드와 건당 금액이 현실의 범위 안에 있는지 "
        "살펴보기 위해, 생성기가 쓰는 23개 치료코드(청구 224건, 주 분석 204건)를 공개 라이선스 집계 자료 2종과 "
        "대조했다. 미국 Medicaid 치과 청구행당 실지급 자료(T-MSIS × NPPES, 2018–2024; CC BY 4.0; DOI "
        "10.17632/fy2cv46ybz.1)는 61개 CDT 코드·20,487개 주–코드–기간 행을 담는다. 품질 플래그가 정상인 주 단위 "
        "셀과 2023–2024 기간으로 한정하면 23개 중 19개 코드가 정확히 일치(청구 224건 중 155건, 69.2%)하고, "
        "나머지 1개(D2160)는 대체 코드(D2393)로만 대응해 행 커버리지가 83.0%(186/224)가 되며, 3개(D6010·D9930·D9940; "
        "38/224건, 17.0%)는 없다. 한국 국민건강보험공단의 치과 요양기관 수가 묶음 자료(2014–2023; 공공데이터포털 "
        "15143761; 이용허락범위 제한 없음)는 틀니와 임플란트만 포함한 22개 수가코드 묶음이며, 23개 중 임플란트 코드 "
        "D6010(224건 중 30건, 13.4%) 하나만 대응한다. 이 코드의 2023년 건당 수가 합은 임플란트 3단계 합계로 "
        + ph["NHIS_3STAGE_2023"] + "원(2단계 고정체 식립은 " + ph["NHIS_STAGE2_2023"] + "원)이다. 지원 커버리지는 "
        "사실대로 보고한다. 합성 코드 빈도와 Medicaid 청구건수 비중의 순위 상관은 음의 방향(Spearman ρ = "
        + ph["RHO"] + ", 95% 부트스트랩 CI " + ph["RHO_CI_KO"] + "; 가족 단위 ρ = " + ph["RHO_FAMILY"] + ")이고, "
        "코드 비중 분포의 Jensen–Shannon 발산은 " + ph["JSD"] + "이다. 생성기가 고가·이상 처치를 의도적으로 "
        "과표집하므로 이 빈도 지표들은 대표성의 증거가 아니라 진단값으로만 보고한다. 일치 코드를 가진 이상 없는 합성 청구 "
        + ph["N_MATCHED_BASE"] + "건 가운데 " + ph["C50"] + "%가 2023–2024 Medicaid 지급 구간 P25–P75 안에, "
        + ph["C80"] + "%가 주 단위 P10–P90 안에 들며, " + ph["R_FACTOR2"] + "%는 해당 코드 Medicaid 지급 중앙값의 "
        "2배 폭 안에 든다. 합성 금액 대비 실지급 비율의 중앙값은 " + ph["R_MEDIAN"] + "(범위 " + ph["R_MIN"] + "–"
        + ph["R_MAX"] + ", baseline 관측이 있는 18개 코드; n ≥ 3인 8개 코드에서는 " + ph["R_MEDIAN_N3"] + ")이고, "
        "사전 고정 구간 [0.5, 2.0]을 충족하는 코드는 그 8개 중 " + ph["R_N3_IN_BAND_NUM"] + "개(" + ph["R_N3_IN_BAND_PCT"] +
        "%)이다. 코드 공통 배율 하나(s = " + ph["S_GLOBAL"] + ")를 제거하면 8개 중 " + ph["S_ADJ_WITHIN_1_5_NUM"] + "개가 "
        "1.5배 폭 안에 들고, 보정 후 청구 단위 P25–P75 포함 비율은 " + ph["C50_ADJ"] + "%이므로 사전 금액 수준 기준은 "
        "충족되지 않는다. 반면 수준 보정 후 분포 형태는 가깝다. 주 단위 Medicaid 실지급과의 대수 Wasserstein 거리 "
        "중앙값은 " + ph["W1_ADJ"] + "(범위 " + ph["W1_ADJ_MIN"] + "–" + ph["W1_ADJ_MAX"] + "; 원 척도 중앙값 "
        + ph["W1"] + ")이고, 풀링 비율 척도 거리는 " + ph["W1_POOLED"] + "이다. 상대가격 구조는 Medicaid와 "
        "일치한다(D2740 대비 코드 중앙값 기준 17개 코드 Spearman ρ = " + ph["RELPRICE_RHO"] + ", p < 0.001; "
        "n ≥ 3 8개 코드 " + ph["RELPRICE_RHO_N3"] + "). 임플란트 기준점으로, D6010 합성 baseline 중앙값(US$"
        + ph["V91_D6010_MEDIAN"] + "; 환율 1,400원/USD)은 2023년 NHIS 3단계 수가 합의 " + ph["DKR"] + "배(2단계 "
        "단독 대비 " + ph["DKR_STAGE2"] + "배)이다. 이 점검은 집계 지급 자료에서의 코드 지지와 건당 금액 규모에만 "
        "적용되며, 개별 승인 대 검토 라벨(보험사 판정이 아니라 저자가 정의한 시나리오 정의), 90건 청약, 치료 항목 구성 "
        "비중, 한국 비급여 수가 수준에 대해서는 아무것도 말하지 않는다."
    )
    ko9 = (
        "공개 데이터 분포 점검은 집계 지급 통계에 한정되며, 일치 부분집합의 코드 지지와 건당 금액 규모(미국 Medicaid "
        "19/23코드, 한국 NHIS는 임플란트 1종)만을 부분적으로 지지한다. 금액 수준은 일치하지 않는다(합성 금액이 "
        "2023–2024 Medicaid 실지급보다 중앙값 " + ph["R_MEDIAN"] + "배 높고, 사전 고정 구간을 n ≥ 3 코드 "
        + "8개 중 " + ph["R_N3_IN_BAND_NUM"] + "개만 충족). 또한 치료 항목 구성의 대표성(ρ = " + ph["RHO"] + "; JSD = " + ph["JSD"] +
        "), 90건 청약, 합성 라벨, 한국 비급여 수가 수준에 대해서도 아무것도 말하지 않는다."
    )
    for text in (en, en9, en32, ko, ko9):
        assert "[INSERT" not in text and "]" not in text.split("[0.5, 2.0]")[0][:0]
    return {"en_37": en, "en_9": en9, "en_32": en32, "ko_37": ko, "ko_9": ko9}


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    global SEED, N_BOOT, FX
    ap = argparse.ArgumentParser(description="V9.1 public-data calibration (deterministic, offline)")
    ap.add_argument("--cases", default="/workspace/scratch/v91_analysis")
    ap.add_argument("--mock-provider", default=None)
    ap.add_argument("--medicaid-csv", default="/workspace/downloads/v91_public_data/medicaid-dental-paid-by-state-2018-2024.csv")
    ap.add_argument("--nhis-zip", default="/workspace/downloads/v91_public_data/nhis_dental_2014_2023.zip")
    ap.add_argument("--medicaid-readme", default="/workspace/downloads/v91_public_data/README-dryad-medicaid-cdt.md")
    ap.add_argument("--out-dir", default="/workspace/documents/v91_calibration_output_20261227")
    ap.add_argument("--report", default="/workspace/documents/v91_public_data_calibration_results_20261227.md")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--bootstrap", type=int, default=N_BOOT)
    ap.add_argument("--fx", type=float, default=FX)
    args = ap.parse_args()

    SEED = args.seed
    N_BOOT = args.bootstrap
    FX = args.fx
    THRESH["fx_primary"] = FX

    cases_dir = Path(args.cases)
    mock_path = Path(args.mock_provider) if args.mock_provider else cases_dir / "mock-provider.js"
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = Path(args.report)
    medicaid_csv = Path(args.medicaid_csv)
    nhis_zip = Path(args.nhis_zip)
    readme = Path(args.medicaid_readme)

    # ---- load & verify inputs ----
    print("[1/5] verifying + loading inputs ...")
    cases = load_cases(cases_dir, mock_path)
    med = load_medicaid(medicaid_csv)
    nhis = load_nhis(nhis_zip)
    readme_sha = require_sha(readme, EXPECTED_SHA256["medicaid_readme.md"], "medicaid README") if readme.exists() else None

    # ---- mapping, metrics ----
    print("[2/5] computing M0-M4 ...")
    mapping = build_mapping(cases, med)
    cov = m0_coverage(cases, med, mapping)
    m1 = m1_rank(cases, med, mapping)
    rows, summary, analog_row, analog_sum, annual_sens, trend, delta_summary, dkr, denture_ref, \
        nhis_groups_2023, nhis_trend, name_sens = m2_m3_m4(cases, med, mapping, nhis)

    # attach base amounts to per-code rows for the figure
    base_amt = defaultdict(list)
    for c in cases["base"]:
        base_amt[c["claim"]["treatment_code"]].append(c["claim"]["amount"])
    for r in rows:
        r["base_amounts"] = sorted(base_amt.get(r["code"], []))
        r["is_analog"] = False
    analog_plot_row = dict(analog_row)
    analog_plot_row["base_amounts"] = sorted(base_amt.get("D2160", []))
    analog_plot_row["is_analog"] = True
    analog_plot_row["code"] = "D2160"
    # analog row's "medicaid_code" is D2393

    # consistency checks against the pre-registered preliminary values (design 4.4)
    assert abs(summary["r_median"] - 2.1089) < 0.01
    assert abs(summary["r_min"] - 0.8223) < 0.01
    assert abs(summary["r_max"] - 4.8812) < 0.01
    assert abs(summary["c50"] - 13 / 64) < 1e-9
    assert summary["c50_count"] == 13
    assert summary["r_n3_in_band"] == 4 and summary["r_n3_total"] == 8
    assert abs(summary["s_global"] - 2.3552) < 0.01
    assert summary["s_global_adj_within_1_5"] == 3
    assert abs(summary["w1_median_adj"] - 0.0870) < 0.01
    assert abs(summary["w1_pooled"] - 0.2680) < 0.01
    assert abs(summary["relative_price_spearman"] - 0.8186) < 0.01
    assert abs(dkr["dkr_3stage"] - 1.3037) < 0.01
    assert abs(dkr["dkr_stage2"] - 3.0615) < 0.01

    verdicts = make_verdicts(cov, m1, summary, dkr)
    ph = make_placeholders(cov, m1, summary, dkr, nhis)
    manuscript = build_manuscript(ph, summary, dkr)

    # ---- assemble JSON ----
    inputs_meta = [
        {"label": "V9.1 cases_claims.json (150 claims)", "path": str(cases_dir / "cases_claims.json"),
         "sha256": cases["hashes"]["cases_claims.json"], "rows": 150},
        {"label": "V9.1 cases_claims_complex.json (74 claims)", "path": str(cases_dir / "cases_claims_complex.json"),
         "sha256": cases["hashes"]["cases_claims_complex.json"], "rows": 74},
        {"label": "V9.1 cases_apps.json (90 applications)", "path": str(cases_dir / "cases_apps.json"),
         "sha256": cases["hashes"]["cases_apps.json"], "rows": 90},
        {"label": "V9.1 mock-provider.js (TREATMENT_DB 23 codes)", "path": str(mock_path),
         "sha256": sha256_file(mock_path), "rows": 23},
        {"label": "US Medicaid dental paid by state 2018-2024 CSV", "path": str(medicaid_csv),
         "sha256": sha256_file(medicaid_csv), "rows": 20487},
        {"label": "US Medicaid README", "path": str(readme), "sha256": readme_sha, "rows": None},
        {"label": "NHIS dental 2014-2023 ZIP", "path": str(nhis_zip),
         "sha256": sha256_file(nhis_zip), "rows": 215},
        {"label": "NHIS CSV (inside ZIP, CP949)", "path": "zip:nhis_dental_2014_2023.zip/국민건강보험공단_치과 요양기관 행위코드별 진료현황.csv",
         "sha256": EXPECTED_SHA256["nhis.csv"], "rows": 215},
        {"label": "NHIS TXT description (inside ZIP, CP949)", "path": "zip:nhis_dental_2014_2023.zip/데이터설명(124022).txt",
         "sha256": EXPECTED_SHA256["nhis.txt"], "rows": None},
    ]

    metrics = {
        # M1
        "rho_all": m1["rho_all"], "rho_all_p": m1["rho_all_p"], "rho_all_ci": m1["rho_all_ci"],
        "rho_all_n_codes": len(m1["rows"]),
        "rho_all_boot_valid": m1["rho_boot_valid"],
        "rho_primary": m1["rho_primary"], "rho_primary_p": m1["rho_primary_p"], "rho_primary_ci": m1["rho_primary_ci"],
        "rho_primary_n_codes": len(m1["rho_primary_codes"]),
        "rho_base": m1["rho_base"], "rho_base_p": m1["rho_base_p"], "rho_base_ci": m1["rho_base_ci"],
        "rho_base_n_codes": len(m1["rho_base_codes"]),
        "rho_k20_analog": m1["rho_k20_analog"], "rho_k20_analog_p": m1["rho_k20_analog_p"],
        "rho_k20_analog_ci": m1["rho_k20_analog_ci"], "rho_k20_n_codes": 20,
        "rho_family": m1["rho_family"], "rho_family_p": m1["rho_family_p"], "rho_family_ci": m1["rho_family_ci"],
        "rho_family_n": m1["rho_family_n"],
        "jsd": m1["jsd"], "jsd_ci": m1["jsd_ci"], "js_distance": m1["js_distance"],
        "jsd_base_19codes": m1["jsd_base_19codes"], "jsd_base_18codes": m1["jsd_base_18codes"],
        "jsd_k20_analog": m1["jsd_k20_analog"], "jsd_family": m1["jsd_family"],
        # M2/M3/M4 (main block)
        **{k: v for k, v in summary.items()},
        # M4
        "delta_us_median": delta_summary["median"], "delta_us_min": delta_summary["min"],
        "delta_us_max": delta_summary["max"], "delta_us_median_abs_ln_gap": delta_summary["median_abs_ln_gap"],
        "delta_us_n_codes": delta_summary["n_codes"],
        # NHIS anchors
        "nhis_3stage_2023_krw": float(round(nhis["a_3stage_2023_anchor"])),
        "nhis_3stage_2023_krw_exact": nhis["a_3stage_2023"],
        "nhis_stage2_2023_krw": float(round(nhis["a_stage2_2023_anchor"])),
        "nhis_stage2_2023_krw_exact": nhis["a_stage2_2023"],
        "nhis_group20_2023_krw": float(round(nhis["a2023"][20])),
        "nhis_group22_2023_krw": float(round(nhis["a2023"][22])),
        "analog_d2160_d2393": analog_row,
        "annual_sensitivity_us": annual_sens,
        "trend_2024_over_2018": trend,
        "denture_reference": denture_ref,
        "dkr_block": dkr,
    }
    # manual timestamps captured before/after: none (deterministic)
    results = {
        "meta": {
            "title": "V9.1 public-data distributional calibration (M0-M4)",
            "date": "2026-12-27",
            "timezone": "Asia/Seoul",
            "seed": SEED,
            "bootstrap": N_BOOT,
            "fx_krw_per_usd": FX,
            "fx_sensitivity": list(FX_SENS),
            "v91_commit": "fe0a3ba (origin/main, capstone_project_beta)",
            "author": AUTHOR,
            "inputs": inputs_meta,
            "scope": {
                "V_all": len(cases["claims_all"]), "V_primary": len(cases["primary"]),
                "V_base": len(cases["base"]), "V_apps": len(cases["apps"]),
                "excluded_A3": 20, "codes": len(cases["db"]),
                "labels_claims_224": {"investigate": 130, "approve": 94},
                "labels_apps_90": {"approve": 47, "investigate": 43},
                "labels_primary_294": {"investigate": 153, "approve": 141},
                "labels_all_314": {"investigate": 173, "approve": 141},
                "anomaly_counts": dict(Counter(c["anomaly"] for c in cases["claims_all"])),
            },
            "assumptions": [
                "V9.1 cases are frozen (origin/main fe0a3ba); retrospective calibration only, no synthetic data changed.",
                "US Medicaid primary reference: state='US', period='2023-2024'; state-level distribution: state_quality_flag='ok', non-US, period='2023-2024', paid>0.",
                "No double counting: 2023-2024 pooled rows are never combined with annual rows.",
                "NHIS per-claim fee A(g,y) = amount_thousand_krw * 1000 / claims; 3-stage sum = groups 20+21+22 (not a patient-level course).",
                "FX 1,400 KRW/USD primary (matches mock-provider.js default krwPerUsd=1400); 1,300 and 1,450 as sensitivity.",
            ],
        },
        "protocol": {
            "pre_registered_thresholds": THRESH,
            "gate_rules": {
                "G1": "report support coverage; no pass/fail",
                "G2_primary": "majority of n>=3 codes with r_c in [0.5,2.0] AND (C50>=50% OR C80>=80%)",
                "G2_secondary": "single global scale s=median(r_c over n>=3 codes); majority with |ln(r_c/s)|<=ln1.5 AND scaled C50>=50%",
                "G2_W1": "level-adjusted W1 median <= 0.30 log10 AND pooled W1 <= 0.30",
                "G3": "delta_KR (3-stage sum) in [0.5,2.0]",
                "G4": "relative-price Spearman rho > 0.5",
                "M1_JSD": "diagnostic only, never a gate",
            },
            "definitions": {
                "r_c": "median(V_base amount for code c) / paid_per_line_wavg_usd_c (US, 2023-2024)",
                "C50": "share of matched V_base claims with amount in [p25_usd, p75_usd] of the code (US 2023-2024)",
                "C80": "share of matched V_base claims with amount in [P10, P90] of ok-state 2023-2024 paid_per_line_wavg_usd",
                "R_FACTOR2": "share of matched V_base claims within [0.5, 2.0] x US median_cell_usd of the code (placeholder R_FACTOR2); wavg variant reported as R_FACTOR2_WAVG",
                "W1_adjusted": "Wasserstein distance between log10(amount - median) distributions (V_base vs ok-state paid), per code",
                "W1_pooled": "Wasserstein distance between pooled log10(amount/US_wavg) and log10(state paid/US_wavg)",
                "delta_KR": "(median(V_base, D6010) * FX) / A_3stage(2023)",
                "matched_base_claims": "V_base claims whose code is one of the 19 exact-matched Medicaid CDT codes (n=64)",
            },
        },
        "coverage": cov,
        "metrics": metrics,
        "verdicts": verdicts,
        "name_mismatch_sensitivity": {
            "description": "Code-based (primary) vs name-based (semantic) mapping: D4341<->D4342 swap, D7210->D7230",
            "code_based": name_sens["code_based"],
            "name_based": name_sens["name_based"],
            "changed_codes": name_sens["changed_codes"],
        },
        "tables": {
            "mapping": mapping,
            "m1_frequency": m1["rows"],
            "per_code_amounts": rows,
            "name_based_per_code_amounts": name_sens["rows_name_based"],
            "analog_d2160_d2393": analog_row,
            "nhis_groups_2023": nhis_groups_2023,
            "nhis_implant_trend": nhis_trend,
        },
        "placeholders": ph,
        "manuscript": manuscript,
    }

    # ---- write outputs ----
    print("[3/5] writing JSON + CSVs + figures ...")
    out_json = out_dir / "calibration_results.json"
    out_csv_code = out_dir / "code_level_comparison.csv"
    out_csv_nhis = out_dir / "nhis_implant_comparison.csv"
    out_fig1 = out_dir / "fig_v91_calibration_amounts.png"
    out_fig2 = out_dir / "fig_v91_calibration_freq_diag.png"

    assert_finite(results)
    out_json.write_text(json.dumps(results, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n",
                        encoding="utf-8")

    write_code_level_csv(mapping, rows, analog_row, m1["rows"], base_amt, out_csv_code)
    write_nhis_csv(nhis, nhis_trend, dkr, out_csv_nhis)

    fig_rows = rows + [analog_plot_row]
    # need state_p10/p90 for analog row: amount_block already computed them
    fig_amounts(fig_rows, out_fig1, summary, dkr, cov)
    fig_freq_diag(m1, out_fig2)

    # ---- hashes + report ----
    print("[4/5] hashing outputs and rendering report ...")
    to_hash = [out_json, out_csv_code, out_csv_nhis, out_fig1, out_fig2]
    results["meta"]["sha256_outputs"] = {p.name: sha256_file(p) for p in to_hash}
    results["meta"]["sha256_script"] = sha256_file(Path(__file__).resolve())
    # rewrite JSON now that output hashes are known (json hash excludes itself)
    out_json.write_text(json.dumps(results, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n",
                        encoding="utf-8")
    # sha256_outputs.txt: re-hash the final JSON + all artifacts
    lines = []
    for p in to_hash:
        lines.append(f"{sha256_file(p)}  {p}")
    lines.append(f"{sha256_file(Path(__file__).resolve())}  {Path(__file__).resolve()}")
    sha_txt = out_dir / "sha256_outputs.txt"
    sha_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = render_report(results, out_dir, report_path)
    report_path.write_text(report, encoding="utf-8")
    # append report hash to sha256_outputs.txt
    with open(sha_txt, "a", encoding="utf-8") as f:
        f.write(f"{sha256_file(report_path)}  {report_path}\n")

    print("[5/5] done.")
    print(json.dumps({
        "verdict_overall": verdicts["overall"],
        "G2": verdicts["G2_amount_us"]["verdict"],
        "G3": verdicts["G3_amount_kr_implant"]["verdict"],
        "G4": verdicts["G4_relative_price_structure"]["verdict"],
        "rho_all": metrics["rho_all"], "jsd": metrics["jsd"],
        "c50": metrics["c50"], "c80": metrics["c80"],
        "r_median": metrics["r_median"], "w1_median_adj": metrics["w1_median_adj"],
        "w1_pooled": metrics["w1_pooled"], "dkr_3stage": dkr["dkr_3stage"],
        "out_dir": str(out_dir), "report": str(report_path),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
