from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPO_ROOT / ".github" / "skills"
SIMPLE_TASK_ROOT = SKILLS_ROOT / "internal-gateway-simple-task"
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
    writer_prompt = _metadata(WRITER_ROOT)["interface"]["default_prompt"]
    executor_prompt = _metadata(EXECUTOR_ROOT)["interface"]["default_prompt"]
    assert "$internal-gateway-writing-plans" in writer_prompt
    assert "/mattpocock-implement" in executor_prompt
    assert "$internal-gateway-execute-plans" in executor_prompt


def test_gateway_routes_match_invocation_and_eval_contracts() -> None:
    contracts = {
        WRITER_ROOT: {"C-SINGLE-OUTPUT": "R-OUTPUT-AUTHORITY"},
        EXECUTOR_ROOT: {
            "C-NATURAL-LANGUAGE-EXECUTION": "R-APPROVAL",
            "C-INTERNAL-CALL-NO-AUTHORITY": "R-APPROVAL",
            "C-AMBIGUOUS-PLAN": "R-SELECTION",
        },
    }
    triggers = {}
    for root, bindings in contracts.items():
        name = root.name
        policy = _metadata(root).get("policy", {})
        assert policy.get("allow_implicit_invocation", True) is True, name
        pack = _eval_pack(root)
        assert pack["skill"] == name
        requirements = {item["id"] for item in pack["requirements"]}
        cases = _cases(pack)
        for case_id, requirement in bindings.items():
            assert requirement in requirements, name
            assert requirement in cases[case_id]["requirement_ids"], case_id
        triggers[root] = {q["id"]: q for q in pack["triggers"]["queries"]}

    simple_task_queries = _eval_pack(SIMPLE_TASK_ROOT)["triggers"]["queries"]
    for target, other in (
        (WRITER_ROOT, EXECUTOR_ROOT),
        (EXECUTOR_ROOT, WRITER_ROOT),
    ):
        owner = target.name
        accepted = triggers[target]["Q-01"]
        rejected = triggers[other]["Q-02"]
        assert accepted["should_trigger"] is True, owner
        assert rejected["query"] == accepted["query"]
        assert rejected["should_trigger"] is False
        assert rejected["competing_owner"] == owner
        assert any(
            q["should_trigger"] is False and q.get("competing_owner") == owner
            for q in simple_task_queries
        ), owner


def test_f1_and_f2_cases_bind_the_new_authoring_contracts() -> None:
    writer_cases = _cases(_eval_pack(WRITER_ROOT))
    executor_cases = _cases(_eval_pack(EXECUTOR_ROOT))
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
    for cases in (writer_cases, executor_cases):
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
