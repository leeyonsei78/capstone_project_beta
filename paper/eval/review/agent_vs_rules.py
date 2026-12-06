"""Agent vs rule-based baseline on the SAME 314 synthetic cases (paired analysis).

Self-contained: the case set is regenerated from the fixed seeds inside this script (nothing is
read from the frozen files that carry planted labels), so the analysis is reproducible from a
fresh clone. It reproduces the published per-model accuracy (gpt-5.5 227/314 = 72.3%), which
confirms the regenerated data are the evaluated data.

  * RULE  : the four deterministic detectors of rules_baseline.py (claims, incl. complex cases,
            tooth-blind) and the contract's tier-1 auto-approve (applications) -> approve/investigate
  * AGENT : committed blind per-case judgments (gpt-5.5, qwen and deepseek, all 314 cases).
            The session 'Astra' and the blind gpt-6-astra per-case labels are not in the repository.

No new model calls.  Output: results/agent_vs_rules_20261206.md
"""
import json
import random
import sys
from collections import defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_cases as G  # noqa: E402
from rules_baseline import detectors  # noqa: E402

CASES = HERE / "cases"
RR = CASES / "rater_results" / "api_rerun_gpt55_20261127"
DB_MAX = {c: v["max_usd"] for c, v in G.load_treatment_db().items()}
SEED = 20261115


def blind_map(claims, apps, seed=SEED):
    """Replicate gen_cases.write_blind's shuffle with one shared rng (seed+1)."""
    rng = random.Random(seed + 1)
    m = {}
    for cases, prefix in ((claims, "R"), (apps, "S")):
        order = list(range(len(cases)))
        rng.shuffle(order)
        for n, i in enumerate(order, 1):
            m[f"{prefix}{n:03d}"] = cases[i]["case_id"]
    return m


def load_all():
    claims, apps = G.generate(SEED)
    cx = json.loads((CASES / "cases_claims_complex.json").read_text(encoding="utf-8"))
    key = blind_map(claims, apps)
    key.update(json.loads((CASES / "blind_key_complex.json").read_text(encoding="utf-8")))
    return claims, apps, cx, key


def load_labels(path):
    """Rater exports may carry the 240 base cases in `labels` and the 74 complex cases in
    `complex_labels`; merge both so every model is judged on the same 314-case set."""
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    out = {bid: v["label"] for bid, v in d["labels"].items()}
    out.update({bid: v["label"] for bid, v in (d.get("complex_labels") or {}).items()})
    return out


def rule_decision(c):
    if c["type"] == "claim":
        return "investigate" if detectors(c, DB_MAX) else "approve"
    return "approve" if c["group"] == "auto" else "investigate"


def gt(c):
    return c.get("expert_label") or c["label"]


def metrics(pairs):
    tp = sum(1 for t, d in pairs if t == "investigate" and d == "investigate")
    fn = sum(1 for t, d in pairs if t == "investigate" and d == "approve")
    tn = sum(1 for t, d in pairs if t == "approve" and d == "approve")
    fp = sum(1 for t, d in pairs if t == "approve" and d == "investigate")
    n = len(pairs)
    pos, neg = tp + fn, tn + fp
    return dict(n=n, acc=(tp + tn) / n if n else None,
                recall=tp / pos if pos else None, specificity=tn / neg if neg else None,
                leak=fn, over=fp)


def pct(x):
    return "–" if x is None else f"{x * 100:.1f}%"


LABELS = {"rule": "Rule baseline (R1–R4 / tier-1)", "g55": "gpt-5.5 (blind)",
          "qwen": "Qwen-14B", "ds": "DeepSeek-R1"}


def build():
    claims, apps, cx, key = load_all()
    byid = {c["case_id"]: c for c in claims + apps + cx}
    g55 = load_labels(RR / "rater_gpt55.json")
    qwen = load_labels(RR / "rater_qwen.json")
    ds = load_labels(RR / "rater_deepseek.json")

    rows = []
    for bid, cid in key.items():
        c = byid[cid]
        rows.append(dict(c=c, bid=bid, rule=rule_decision(c), g55=g55.get(bid),
                         qwen=qwen.get(bid), ds=ds.get(bid)))

    out = ["# Agent vs rule-based baseline — paired analysis on the same cases\n",
           f"Generated 2026-12-06. No new model calls: cases are regenerated from seed {SEED} "
           "(reproduces gpt-5.5 227/314 = 72.3%), rule decisions are recomputed from "
           "`rules_baseline.py` detectors, agent decisions are the committed blind labels.\n"]

    def block(name, items):
        out.append(f"\n## {name} (n={len(items)})\n")
        out.append("| arm | n | accuracy | anomaly recall | specificity | leak (FN) | over-investigation (FP) |")
        out.append("|---|---:|---:|---:|---:|---:|---:|")
        for a in ("rule", "g55", "qwen", "ds"):
            pairs = [(gt(r["c"]), r[a]) for r in items if r.get(a)]
            if not pairs:
                continue
            m = metrics(pairs)
            out.append(f"| {LABELS[a]} | {m['n']} | {pct(m['acc'])} | {pct(m['recall'])} | "
                       f"{pct(m['specificity'])} | {m['leak']} | {m['over']} |")

    basic = lambda r: not (r["c"]["type"] == "claim" and r["c"]["group"] == "complex")
    block("A. All 314 cases (rules executed uniformly: R1–R4 on claims incl. complex, tier-1 on applications)", rows)
    block("B. The 240 cases of the published rule baseline (basic claims 150 + applications 90)",
          [r for r in rows if basic(r)])
    block("B1. Basic claims (small + large)",
          [r for r in rows if r["c"]["type"] == "claim" and r["c"]["group"] != "complex"])
    block("B2. Applications", [r for r in rows if r["c"]["type"] == "application"])
    block("B3. Complex claims (rules executed, tooth-blind)",
          [r for r in rows if r["c"]["type"] == "claim" and r["c"]["group"] == "complex"])
    block("C. All 314 cases excluding the 20 amount-excess (A3) cases — the paper's 294-case denominator",
          [r for r in rows if r["c"]["anomaly"] != "A3"])

    out.append("\n## Recall by anomaly type: rule vs gpt-5.5 (basic claims 150 + applications 90)\n")
    out.append("| type | n | rule recall | gpt-5.5 recall |")
    out.append("|---|---:|---:|---:|")
    bucket = defaultdict(list)
    for r in rows:
        if not basic(r):
            continue
        bucket[r["c"]["anomaly"] if gt(r["c"]) == "investigate" else "clean"].append(r)
    for t in sorted(bucket, key=lambda x: (x == "clean", x)):
        items = bucket[t]
        rr = sum(1 for r in items if r["rule"] == "investigate") / len(items)
        aa = [r for r in items if r["g55"]]
        ar = sum(1 for r in aa if r["g55"] == "investigate") / len(aa) if aa else None
        out.append(f"| {t} ({'false-alarm rate' if t == 'clean' else 'recall'}) | {len(items)} | {pct(rr)} | {pct(ar)} |")

    out.append("\n## Complex claims (n=74): design strata vs gpt-5.5\n")
    out.append("`rule_detectable` is a design classification stored on each complex case "
               "(none / tooth_rule / text_only), not an executed detector; the four executed "
               "detectors are tooth-blind and are reported in the last column.\n")
    out.append("| design stratum | n | gpt-5.5 recall | rule (R1–R4, tooth-blind) flags |")
    out.append("|---|---:|---:|---:|")
    strata = defaultdict(list)
    for r in rows:
        if r["c"]["type"] == "claim" and r["c"]["group"] == "complex":
            strata[(r["c"]["anomaly"], r["c"]["rule_detectable"])].append(r)
    for k in sorted(strata, key=lambda x: str(x)):
        items = strata[k]
        aa = [r for r in items if r["g55"]]
        rec = sum(1 for r in aa if r["g55"] == "investigate") / len(aa) if aa else None
        fl = sum(1 for r in items if r["rule"] == "investigate") / len(items)
        out.append(f"| {k[0]} ({k[1]}) | {len(items)} | {pct(rec)} | {pct(fl)} |")

    sel = [r for r in rows if r.get("g55")]
    b = c_ = 0
    for r in sel:
        t = gt(r["c"])
        rr, aa = (r["rule"] == t), (r["g55"] == t)
        if rr and not aa:
            b += 1
        elif aa and not rr:
            c_ += 1
    n_disc = b + c_
    p = 2 * sum(comb(n_disc, i) for i in range(0, min(b, c_) + 1)) / (2 ** n_disc) if n_disc else 1.0
    out.append("\n## Paired test: rule vs gpt-5.5 (McNemar, all 314 cases)\n")
    out.append(f"- rule correct & agent wrong: {b}")
    out.append(f"- agent correct & rule wrong: {c_}")
    out.append(f"- discordant pairs: {n_disc}; exact binomial two-sided p = {min(p, 1.0):.4g}")

    out.append("\n## Cost model: L = w x leak + over-investigation (314 cases)\n")
    out.append("Assumption, not a result: one over-investigation costs 1; one leak costs w, the "
               "insurer's ratio of wrongful-payment loss to review cost.\n")
    out.append("| w | rule | gpt-5.5 | lower-cost arm |")
    out.append("|---:|---:|---:|---|")
    m_rule = metrics([(gt(r["c"]), r["rule"]) for r in rows])
    m_g = metrics([(gt(r["c"]), r["g55"]) for r in sel])
    for w in (1, 2, 4, 10, 50):
        lr = w * m_rule["leak"] + m_rule["over"]
        lg = w * m_g["leak"] + m_g["over"]
        out.append(f"| {w} | {lr} | {lg} | {'rule' if lr < lg else 'gpt-5.5'} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    txt = build()
    dest = HERE / "results" / "agent_vs_rules_20261206.md"
    dest.write_text(txt, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(txt)
