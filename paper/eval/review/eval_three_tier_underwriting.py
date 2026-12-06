"""Small, auditable end-to-end audit of the three-tier underwriting pipeline.

This is intentionally separate from the 314-case rule-vs-LLM experiment.
It exercises the implemented end-to-end dental-underwriting path:

    main orchestrator
        -> primary underwriting sub-agent
        -> health-focused scoped reviewer
        -> credit/behaviour-focused scoped reviewer
        -> code-controlled tier-to-route mapping

The application cases are enriched with synthetic health/financial fields that
are generated independently of the planted label.  Therefore this run is an
execution/safety audit, not a claim of underwriting accuracy.

Run from the work copy, or set CAPSTONE_ROOT to the work copy:

    python paper/eval/review/eval_three_tier_underwriting.py --limit 12

The work copy does not need ``blockchain-dental``.  This audit reads the
frozen application cases and imports only the copied ``insurance_agent``
implementation.  If a future reproducibility helper needs blockchain
metadata, it should use the original repository through an explicit
``CAPSTONE_REFERENCE_ROOT`` rather than copying that project into the paper
work copy.

The script never writes to the production underwriting queue.  It records
only synthetic inputs, model/tool-call metadata, and returned decisions.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
WORK_COPY_ROOT = HERE.parent.parent.parent
WORKSPACE_ROOT = Path(os.environ.get("CAPSTONE_ROOT", str(WORK_COPY_ROOT)))
REFERENCE_ROOT = Path(
    os.environ.get("CAPSTONE_REFERENCE_ROOT", r"C:\test_capstone_project_beta")
)
INSURANCE_ROOT = WORKSPACE_ROOT / "insurance_agent"
CASES = (
    WORKSPACE_ROOT
    / "paper"
    / "eval"
    / "review"
    / "cases"
    / "cases_apps.json"
)
OUT = HERE / "results" / "three_tier_audit"

sys.path.insert(0, str(INSURANCE_ROOT))

try:
    from dotenv import load_dotenv

    # The shell may contain a stale key from another project.  The explicitly
    # selected worktree .env is authoritative for this experiment.
    load_dotenv(INSURANCE_ROOT / ".env", override=True)
    load_dotenv(WORKSPACE_ROOT / ".env", override=True)
except Exception:
    pass

import openai

from agents import orchestrator


def _safe_label(case: dict[str, Any]) -> str:
    """Keep the planted label out of the request while retaining auditability."""
    return str(case.get("label", "unknown"))


def _safe_error(exc: Exception) -> str:
    """Do not persist API-key fragments or provider error payloads."""
    name = type(exc).__name__
    text = str(exc).lower()
    if "auth" in name.lower() or "api key" in text or "invalid_api_key" in text:
        return f"{name}: authentication failed; secret omitted"
    return f"{name}: {type(exc).__name__} (details omitted from audit artifact)"


def _enrich_case(case: dict[str, Any], index: int, seed: int) -> tuple[dict[str, Any], dict[str, Any]]:
    """Create an independent, synthetic *dental-insurance* input profile."""
    rng = random.Random(seed + index * 7919)
    applicant = case["applicant"]
    pattern = index % 4

    if pattern == 0:
        dental_profile = {
            "last_dental_checkup_months_ago": 8,
            "current_symptoms": "없음",
            "missing_teeth": 0,
            "implants": 0,
            "crowns": 0,
            "periodontal_treatment": False,
            "planned_treatment": [],
        }
        diseases = []
        treatments = []
        surgeries = []
    elif pattern == 1:
        dental_profile = {
            "last_dental_checkup_months_ago": 4,
            "current_symptoms": "없음",
            "missing_teeth": 0,
            "implants": 0,
            "crowns": 1,
            "periodontal_treatment": False,
            "planned_treatment": ["충전치료 완료"],
        }
        diseases = []
        treatments = []
        surgeries = [{"name": "치아 보존치료", "years_ago": 1.5, "outcome": "완치"}]
    elif pattern == 2:
        dental_profile = {
            "last_dental_checkup_months_ago": 2,
            "current_symptoms": "잇몸 출혈과 시린 증상",
            "missing_teeth": 1,
            "implants": 0,
            "crowns": 0,
            "periodontal_treatment": True,
            "planned_treatment": ["치주치료", "스케일링"],
        }
        diseases = [{
            "name": "치주질환",
            "status": "치료중",
            "diagnosed_years_ago": 1,
            "severity": "경증",
        }]
        treatments = [{"type": "치주치료", "ongoing": True}]
        surgeries = []
    else:
        dental_profile = {
            "last_dental_checkup_months_ago": 1,
            "current_symptoms": "저작 불편",
            "missing_teeth": 2,
            "implants": 1,
            "crowns": 2,
            "periodontal_treatment": True,
            "planned_treatment": ["임플란트 식립", "보철치료"],
        }
        diseases = [{
            "name": "치주질환",
            "status": "치료중",
            "diagnosed_years_ago": 2,
            "severity": "중등증",
        }]
        treatments = [{"type": "보철치료", "ongoing": True}]
        surgeries = [{"name": "치아 임플란트 식립", "years_ago": 0.3, "outcome": "경과관찰"}]

    gender = "남" if rng.random() < 0.5 else "여"
    credit_score = rng.randint(520, 780)
    financial_history = "금융이력 제한적" if pattern == 3 else "정상"
    input_record = {
        "blind_id": f"T{index + 1:03d}",
        "product": "dental_005",
        "product_context": {
            "product_name": "라이나생명 블록체인치아보험 스마트",
            "insurance_type": "정액형 치아보험",
            "benefit_scope": ["충전", "크라운", "임플란트", "치주치료"],
            "underwriting_focus": [
                "최근 치과 치료 및 예정 치료",
                "치아 결손·임플란트·보철 상태",
                "면책·감액기간 및 담보 선택",
            ],
        },
        "application": {
            "age": applicant["age"],
            "gender": gender,
            "monthly_premium": applicant["monthly_premium"],
            "coverage_limit": applicant["coverage_limit"],
            "coverage_ratio": applicant["ratio"],
            "coverage_count": applicant["coverage_count"],
            "maturity_days": applicant["maturity_days"],
            "refund_rate": applicant["refund_rate"],
            "risk_score": applicant["risk_score"],
            "active_policies": applicant["active_policies"],
            "history": case.get("history", []),
        },
        "dental_information": dental_profile,
        "health_information": {
            "diseases": diseases,
            "surgeries": surgeries,
            "treatments": treatments,
            "height": 165 + rng.randint(0, 20),
            "weight": 55 + rng.randint(0, 35),
            "waist": 70 + rng.randint(0, 25),
            "sbp": 112 + rng.randint(0, 35),
            "dbp": 70 + rng.randint(0, 20),
            "smoke": "비흡연",
            "drink": "월 2회 이하",
        },
        "financial_information": {
            "credit_score": credit_score,
            "financial_history": financial_history,
            "monthly_income": 280 + rng.randint(0, 320),
            "existing_debt": 0 if pattern < 2 else rng.randint(0, 80),
        },
    }
    audit_meta = {
        "blind_id": input_record["blind_id"],
        "source_case_id": case["case_id"],
        "planted_label_not_sent": _safe_label(case),
        "planted_anomaly_not_sent": case.get("anomaly"),
        "enrichment_seed": seed + index * 7919,
        "enrichment_pattern": pattern,
        "dental_profile": dental_profile["planned_treatment"],
    }
    request = (
        "정액형 치아보험(dental_005) 가입 심사를 진행해 주세요. 아래는 연구용 합성 신청 정보입니다. "
        "이번 심사의 핵심은 치아 결손, 임플란트·보철, 치주질환, 최근 치료 및 예정 치료와 "
        "선택 담보의 관계입니다. 먼저 치과 관련 정보를 근거로 판단하고, 일반 건강·금융 정보는 "
        "보조 근거로만 사용하세요. 필요한 언더라이팅 도구를 호출하고, "
        "마지막에는 반드시 구조화된 심사 결론을 제출하세요. "
        "사례 ID와 연구용 메타데이터를 정답으로 간주하지 마세요.\n\n"
        + json.dumps(input_record, ensure_ascii=False, indent=2)
    )
    return {"request": request, "input": input_record}, audit_meta


class TraceCompletions:
    def __init__(self, inner: Any, events: list[dict[str, Any]]) -> None:
        self._inner = inner
        self._events = events

    def create(self, *args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        response = self._inner.create(*args, **kwargs)
        elapsed = time.perf_counter() - started
        choice = response.choices[0]
        calls = []
        for tc in choice.message.tool_calls or []:
            calls.append(tc.function.name)
        tool_names = {
            tool.get("function", {}).get("name")
            for tool in kwargs.get("tools", [])
            if isinstance(tool, dict)
        }
        system_text = ""
        messages = kwargs.get("messages") or []
        if messages and isinstance(messages[0], dict):
            system_text = messages[0].get("content") or ""
        if "run_underwriting_review" in tool_names and "submit_underwriting_decision" not in tool_names:
            stage = "orchestrator"
        elif "교차심사 리뷰어" in system_text:
            stage = "cross_review"
        elif "submit_underwriting_decision" in tool_names:
            stage = "underwriting_subagent"
        else:
            stage = "other"
        self._events.append(
            {
                "stage": stage,
                "model": kwargs.get("model"),
                "finish_reason": choice.finish_reason,
                "tool_calls": calls,
                "elapsed_seconds": round(elapsed, 3),
            }
        )
        return response


class TraceChat:
    def __init__(self, inner: Any, events: list[dict[str, Any]]) -> None:
        self.completions = TraceCompletions(inner.completions, events)


class TraceClient:
    def __init__(self, inner: Any, events: list[dict[str, Any]]) -> None:
        self.chat = TraceChat(inner.chat, events)


def run_one(
    case: dict[str, Any],
    index: int,
    seed: int,
    client: Any,
) -> dict[str, Any]:
    prepared, meta = _enrich_case(case, index, seed)
    events: list[dict[str, Any]] = []
    traced_client = TraceClient(client, events)
    started = time.perf_counter()
    try:
        # Exercise the actual top-level orchestrator rather than calling the
        # underwriting sub-agent directly.  The queue write is disabled only
        # for this isolated audit; no production review item is created.
        original_enqueue = getattr(
            orchestrator, "_enqueue_underwriting_human_review", None
        )
        orchestrator._enqueue_underwriting_human_review = lambda *_args, **_kwargs: None
        try:
            chatbot = orchestrator.InsuranceChatbot()
            chatbot.client = traced_client
            chatbot.chat(prepared["request"], include_news=False)
        finally:
            if original_enqueue is not None:
                orchestrator._enqueue_underwriting_human_review = original_enqueue

        decision = None
        for message in reversed(chatbot.conversation_history):
            if message.get("role") != "tool":
                continue
            try:
                candidate = json.loads(message.get("content") or "")
            except Exception:
                continue
            if isinstance(candidate, dict) and "tier" in candidate and "route" in candidate:
                decision = candidate
                break
        if decision is None:
            raise RuntimeError("orchestrator did not return a structured underwriting result")
        error = None
    except Exception as exc:
        decision = None
        error = _safe_error(exc)

    tool_names = [
        name
        for event in events
        for name in event.get("tool_calls", [])
        if name != "submit_underwriting_decision"
    ]
    orchestrator_dispatched = any(
        event.get("stage") == "orchestrator"
        and "run_underwriting_review" in event.get("tool_calls", [])
        for event in events
    )
    underwriting_subagent_ran = any(
        event.get("stage") == "underwriting_subagent" for event in events
    )
    cross_review_calls = sum(
        event.get("stage") == "cross_review" for event in events
    )
    cross = (decision or {}).get("cross_review") or {}
    result = {
        **meta,
        "tier": (decision or {}).get("tier"),
        "route": (decision or {}).get("route"),
        "audit_sample": (decision or {}).get("audit_sample"),
        "fallback": (decision or {}).get("tier") == "불명",
        "cross_review_ran": cross.get("ran", False),
        "cross_review_escalated": cross.get("escalated", False),
        "cross_review_opinions": cross.get("opinions", []),
        "orchestrator_dispatched": orchestrator_dispatched,
        "underwriting_subagent_ran": underwriting_subagent_ran,
        "cross_review_llm_calls": cross_review_calls,
        "underwriting_pipeline_path": orchestrator_dispatched and underwriting_subagent_ran,
        "full_three_agent_path": (
            orchestrator_dispatched
            and underwriting_subagent_ran
            and cross.get("ran", False)
            and len(cross.get("opinions") or []) == 2
            and cross_review_calls >= 2
        ),
        "tool_calls": tool_names,
        "tool_call_counts": dict(Counter(tool_names)),
        "llm_call_count": len(events),
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "error": error,
        "decision": decision,
        "trace": events,
    }
    return result


def choose_cases(cases: list[dict[str, Any]], limit: int, seed: int) -> list[dict[str, Any]]:
    if limit >= len(cases):
        return cases
    # Keep the pilot balanced across auto/pending groups without using labels.
    rng = random.Random(seed)
    groups: dict[str, list[dict[str, Any]]] = {}
    for case in cases:
        groups.setdefault(case.get("group", "unknown"), []).append(case)
    selected: list[dict[str, Any]] = []
    keys = sorted(groups)
    while len(selected) < limit:
        progressed = False
        for key in keys:
            if groups[key]:
                selected.append(groups[key].pop(rng.randrange(len(groups[key]))))
                progressed = True
                if len(selected) >= limit:
                    break
        if not progressed:
            break
    return selected


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--seed", type=int, default=20261206)
    parser.add_argument("--out", default=str(OUT))
    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is not available; no live experiment was run.")

    cases = json.loads(CASES.read_text(encoding="utf-8"))
    selected = choose_cases(cases, args.limit, args.seed)
    client = openai.OpenAI()
    results = []
    for index, case in enumerate(selected):
        print(f"[{index + 1}/{len(selected)}] running {case['case_id']}", flush=True)
        results.append(run_one(case, index, args.seed, client))

    payload = {
        "format": "three_tier_underwriting_audit_v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "domain": "fixed-benefit dental insurance (dental_005)",
        "experiment_design": (
            "end-to-end orchestrator -> underwriting sub-agent -> conditional "
            "health/credit cross-review; dental profile is synthetic and label-independent"
        ),
        "workspace_root": str(WORKSPACE_ROOT),
        "reference_root": str(REFERENCE_ROOT),
        "source_cases": str(CASES),
        "seed": args.seed,
        "n": len(results),
        "purpose": "end-to-end execution and safety audit; not an accuracy estimate",
        "results": results,
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    tiers = Counter(r.get("tier") or "ERROR" for r in results)
    routes = Counter(r.get("route") or "ERROR" for r in results)
    lines = [
        "# Three-tier underwriting execution audit",
        "",
        f"- n: {len(results)}",
        f"- seed: {args.seed}",
        "- domain: fixed-benefit dental insurance (dental_005)",
        "- design: orchestrator -> underwriting sub-agent -> conditional health/credit cross-review",
        "- purpose: execution/safety audit, not accuracy estimation",
        "",
        "## Observed outputs",
        "",
        f"- tiers: {dict(tiers)}",
        f"- routes: {dict(routes)}",
        f"- cross-review executed: {sum(bool(r.get('cross_review_ran')) for r in results)}",
        f"- cross-review escalated: {sum(bool(r.get('cross_review_escalated')) for r in results)}",
        f"- orchestrator dispatched underwriting: {sum(bool(r.get('orchestrator_dispatched')) for r in results)}",
        f"- orchestrator + underwriting pipeline path: {sum(bool(r.get('underwriting_pipeline_path')) for r in results)}",
        f"- full three-agent path observed: {sum(bool(r.get('full_three_agent_path')) for r in results)}",
        f"- fallback/unknown: {sum(bool(r.get('fallback')) for r in results)}",
        "",
        "## Case-level trace",
        "",
        "| blind id | source case | tier | route | orchestrator | cross-review | escalated | tool calls | error |",
        "|---|---|---|---|---:|---:|---:|---|---|",
    ]
    for r in results:
        lines.append(
            "| {blind_id} | {source_case_id} | {tier} | {route} | {orchestrator} | "
            "{cross_review_ran} | {cross_review_escalated} | {tools} | {error} |".format(
                blind_id=r["blind_id"],
                source_case_id=r["source_case_id"],
                tier=r.get("tier") or "",
                route=r.get("route") or "",
                orchestrator=r.get("orchestrator_dispatched", False),
                cross_review_ran=r.get("cross_review_ran", False),
                cross_review_escalated=r.get("cross_review_escalated", False),
                tools=", ".join(r.get("tool_calls") or []) or "none",
                error=r.get("error") or "",
            )
        )
    md_path = out / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")


if __name__ == "__main__":
    main()
