"""No-network structural safety tests for the implemented three-tier pipeline."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(os.environ.get("CAPSTONE_ROOT", r"C:\test_capstone_project_beta"))
sys.path.insert(0, str(ROOT / "insurance_agent"))
from agents import orchestrator

OUT = Path(__file__).resolve().parent / "results" / "three_tier_audit"


def tool_call(call_id: str, name: str, arguments: dict) -> SimpleNamespace:
    return SimpleNamespace(
        id=call_id,
        type="function",
        function=SimpleNamespace(name=name, arguments=json.dumps(arguments, ensure_ascii=False)),
    )


def response(calls, finish_reason="tool_calls", content=None):
    message = SimpleNamespace(content=content, tool_calls=calls)
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason=finish_reason)])


class FakeCompletions:
    def __init__(self):
        self.primary_calls = 0
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        system = kwargs["messages"][0]["content"]
        if "건강·만성질환·치료이력 관점" in system:
            return response(
                [tool_call("health-submit", "submit_underwriting_decision", {
                    "tier": "고위험",
                    "route": "auto_approve",
                    "missing_items": [],
                    "reasons": ["구조 테스트: 건강 리뷰어가 상향"],
                    "customer_message": "구조 테스트",
                })]
            )
        if "신용·행동(역선택) 관점" in system:
            return response(
                [tool_call("credit-submit", "submit_underwriting_decision", {
                    "tier": "중위험",
                    "route": "auto_approve",
                    "missing_items": ["구조 테스트 항목"],
                    "reasons": ["구조 테스트: 신용 리뷰어 의견"],
                    "customer_message": "구조 테스트",
                })]
            )
        if self.primary_calls == 0:
            self.primary_calls += 1
            return response(
                [tool_call("primary-tool", "assess_medical_history", {
                    "age": 42,
                    "gender": "여",
                    "diseases": [{"name": "고혈압", "status": "치료 중"}],
                    "surgeries": [],
                    "treatments": [{"name": "혈압약", "status": "복용 중"}],
                })]
            )
        return response(
            [tool_call("primary-submit", "submit_underwriting_decision", {
                # Deliberately contradictory route: code must ignore it.
                "tier": "경계",
                "route": "human_review",
                "missing_items": [],
                "reasons": ["구조 테스트: 1차 판정"],
                "customer_message": "구조 테스트",
            })]
        )


class StopClient:
    class Chat:
        class Completions:
            @staticmethod
            def create(**kwargs):
                return response([], finish_reason="stop", content="평문 종료")

        completions = Completions()

    chat = Chat()


def main():
    fake = FakeCompletions()
    client = SimpleNamespace(chat=SimpleNamespace(completions=fake))
    raw = orchestrator._run_underwriting_subagent("구조 테스트 입력", client)
    result = json.loads(raw)

    assert result["tier"] == "고위험"
    assert result["route"] == "human_review"
    assert result["cross_review"]["ran"] is True
    assert result["cross_review"]["escalated"] is True
    assert len(fake.calls) == 4  # primary tool + primary submit + two scoped reviews

    fallback = json.loads(
        orchestrator._run_underwriting_subagent("구조 테스트 입력", StopClient())
    )
    assert fallback["tier"] == "불명"
    assert fallback["route"] == "human_review"

    overridden = json.loads(orchestrator._finalize_underwriting_decision({
        "tier": "정상",
        "route": "human_review",
        "missing_items": [],
        "reasons": ["route override test"],
        "customer_message": "test",
    }))
    assert overridden["route"] == "auto_approve"

    resubmission = json.loads(orchestrator._finalize_underwriting_decision({
        "tier": "중위험",
        "route": "auto_approve",
        "missing_items": ["still missing"],
        "reasons": [],
        "customer_message": "test",
    }, is_resubmission=True))
    assert resubmission["route"] == "human_review"
    assert resubmission["missing_items"] == []

    report = {
        "format": "three_tier_structural_audit_v1",
        "network": False,
        "tests": {
            "primary_tool_then_cross_review": "passed",
            "cross_review_conservative_escalation": "passed",
            "route_ignored_and_recomputed_from_tier": "passed",
            "plain_output_safe_fallback": "passed",
            "one_supplement_resubmission_limit": "passed",
        },
        "observed": {
            "primary_and_review_llm_calls": len(fake.calls),
            "final_tier": result["tier"],
            "final_route": result["route"],
            "cross_review_opinions": result["cross_review"]["opinions"],
        },
        "interpretation": (
            "This is a no-network execution/safety test of the implemented pipeline. "
            "It is not an accuracy estimate and does not establish live-model tool-selection quality."
        ),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "structural_audit.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md = OUT / "structural_audit.md"
    md.write_text(
        "# Three-tier structural audit\n\n"
        "- Network: no\n"
        "- Result: all five safety-path tests passed\n"
        f"- Primary + scoped reviewer calls: {len(fake.calls)}\n"
        f"- Final tier/route: {result['tier']} / {result['route']}\n"
        "- Interpretation: implementation safety test only; not a live-model accuracy result.\n",
        encoding="utf-8",
    )
    print(f"Wrote {path}")
    print(f"Wrote {md}")


if __name__ == "__main__":
    main()
