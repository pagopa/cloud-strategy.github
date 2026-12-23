from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPO_ROOT / ".github" / "skills"
IDEA_ROOT = SKILLS_ROOT / "internal-gateway-idea"
WRITER_ROOT = SKILLS_ROOT / "internal-gateway-writing-plans"
EXECUTOR_ROOT = SKILLS_ROOT / "internal-gateway-execute-plans"


def _metadata(skill_root: Path) -> dict[str, object]:
    return yaml.safe_load(
        (skill_root / "agents" / "openai.yaml").read_text(encoding="utf-8")
    )


def _eval_pack(skill_root: Path) -> dict[str, object]:
    return json.loads(
        (skill_root / "tests" / "evaluation" / "evals.json").read_text(encoding="utf-8")
    )


def _cases(pack: dict[str, object]) -> dict[str, dict[str, object]]:
    return {case["id"]: case for case in pack["cases"]}


def test_public_route_metadata_has_one_explicit_owner_per_handoff() -> None:
    assert _metadata(IDEA_ROOT)["route_contract"] == {
        "owner": "/internal-gateway-idea",
        "mode": "analysis-only",
        "spec_handoff": "/mattpocock-to-spec",
        "plan_handoff": "/internal-gateway-writing-plans",
        "execution_handoff": "/internal-gateway-execute-plans",
        "forbidden_pre_acceptance_routes": [
            "/internal-tdd",
            "/internal-gateway-writing-plans",
            "/internal-gateway-execute-plans",
        ],
    }
    writer_prompt = _metadata(WRITER_ROOT)["interface"]["default_prompt"]
    executor_prompt = _metadata(EXECUTOR_ROOT)["interface"]["default_prompt"]
    assert "$internal-gateway-writing-plans" in writer_prompt
    assert "/mattpocock-implement" in executor_prompt
    assert "$internal-gateway-execute-plans" in executor_prompt


def test_gateway_routes_match_invocation_and_eval_contracts() -> None:
    routes = _metadata(IDEA_ROOT)["route_contract"]
    contracts = {
        "owner": (
            False,
            {"C-SETUP-GRILL": "R-EXPLICIT", "C-PLAN-ROUTE": "R-PLAN-ROUTE"},
        ),
        "plan_handoff": (True, {"C-SINGLE-OUTPUT": "R-OUTPUT-AUTHORITY"}),
        "execution_handoff": (
            True,
            {
                "C-NATURAL-LANGUAGE-EXECUTION": "R-APPROVAL",
                "C-INTERNAL-CALL-NO-AUTHORITY": "R-APPROVAL",
                "C-AMBIGUOUS-PLAN": "R-SELECTION",
            },
        ),
    }
    triggers = {}
    for route, (implicit, bindings) in contracts.items():
        name = routes[route].removeprefix("/")
        root = SKILLS_ROOT / name
        policy = _metadata(root).get("policy", {})
        assert policy.get("allow_implicit_invocation", True) is implicit, name
        pack = _eval_pack(root)
        assert pack["skill"] == name
        requirements = {item["id"] for item in pack["requirements"]}
        cases = _cases(pack)
        for case_id, requirement in bindings.items():
            assert requirement in requirements, name
            assert requirement in cases[case_id]["requirement_ids"], case_id
        triggers[route] = {q["id"]: q for q in pack["triggers"]["queries"]}

    for target, other in (
        ("plan_handoff", "execution_handoff"),
        ("execution_handoff", "plan_handoff"),
    ):
        owner = routes[target].removeprefix("/")
        accepted = triggers[target]["Q-01"]
        rejected = triggers[other]["Q-02"]
        assert accepted["should_trigger"] is True, owner
        assert rejected["query"] == accepted["query"]
        assert rejected["should_trigger"] is False
        assert rejected["competing_owner"] == owner
        assert any(
            q["should_trigger"] is False and q.get("competing_owner") == owner
            for q in triggers["owner"].values()
        ), owner


def test_f1_and_f2_cases_bind_the_new_authoring_contracts() -> None:
    idea_cases = _cases(_eval_pack(IDEA_ROOT))
    writer_cases = _cases(_eval_pack(WRITER_ROOT))
    executor_cases = _cases(_eval_pack(EXECUTOR_ROOT))
    assert {
        "C-SPEC-DIRECT",
        "C-SPEC-COHERENCE",
        "C-SPEC-CONTENT-COMPARISON",
        "C-SPEC-NEW-TEST-DECISION",
        "C-PLAN-ROUTE",
    } <= idea_cases.keys()
    assert {
        "C-F1-CONTENT-COMPARISON",
        "C-F2-MULTI-TARGET",
        "C-F2-UNRESOLVED",
        "C-F2-SOURCE-DRIFT",
    } <= writer_cases.keys()
    assert {
        "C-F2-MULTI-TARGET",
        "C-F2-UNRESOLVED",
        "C-F2-STALE-APPROVAL",
        "C-HISTORICAL-RUN",
        "C-CURRENT-RESUME",
    } <= executor_cases.keys()
    for cases in (idea_cases, writer_cases, executor_cases):
        for case in cases.values():
            assert case["kind"] == "rubric"
            assert case["status"] == "not-run"
            assert case["assertions"]
            assert any(assertion["critical"] for assertion in case["assertions"])


def test_retired_gateway_protocol_files_and_routes_are_absent() -> None:
    retired_paths = (
        WRITER_ROOT / "references" / "plan-contract.md",
        EXECUTOR_ROOT / "references" / "run-protocol.md",
        EXECUTOR_ROOT / "references" / "chat-templates.md",
        EXECUTOR_ROOT / "tests" / "test_run_commands.py",
    )
    assert all(not path.exists() for path in retired_paths)
