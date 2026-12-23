import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1]
FIXTURES = BUNDLE / "fixtures"
# Fixture paths start at `inputs/`, the folder that an isolated eval workspace uses.
REPO_ROOT = FIXTURES
sys.path.insert(0, str(BUNDLE / "scripts"))

from runtime_evidence import compose_handoff  # noqa: E402
from subagent_contract import (  # noqa: E402
    ATTESTATION_NAMES,
    ATTESTATION_STATES,
    BRIEF_FIELDS,
    RECEIPT_FIELDS,
    canonical_json,
    compare_progress,
    compute_progress_signature,
    evidence_path_allowed,
    main,
    receipt_path_for,
    resolve_evidence_refs,
    retry_eligible,
    sha256_bytes,
    validate_brief,
    validate_prompt_order,
    validate_receipt,
    validate_result,
)


def _load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _valid_brief() -> dict:
    return _load("valid-brief.json")


def _valid_result() -> dict:
    template = _load("valid-result.json")
    brief = _valid_brief()
    raw_worker = dict(template)
    raw_worker_bytes = canonical_json(raw_worker)
    materialized, _ = compose_handoff(
        raw_worker,
        brief,
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
        raw_worker_bytes=raw_worker_bytes,
    )
    return materialized


def _valid_receipt(brief: dict, raw_worker: bytes) -> dict:
    return {
        "schema_version": 1,
        "delegation_id": brief["delegation_id"],
        "brief_sha256": sha256_bytes((FIXTURES / "valid-brief.json").read_bytes()),
        "result_path": brief["result_path"],
        "raw_worker": {"sha256": sha256_bytes(raw_worker), "ref": None},
        "attestations": {
            name: {
                "state": "verified",
                "source": "caller" if name == "caller_acceptance" else "adapter",
                "evidence_ref": f"evidence:{name}",
            }
            for name in ATTESTATION_NAMES
        },
        "caller_decision": {
            "decision": "accepted",
            "source": "caller",
            "evidence_ref": "evidence:caller-acceptance",
        },
        "value_verified": True,
        "final_artifact": {
            "path": "inputs/worker-output.md",
            "sha256": sha256_bytes((FIXTURES / "inputs/worker-output.md").read_bytes()),
            "semantic_fingerprint": sha256_bytes(b"manifest"),
        },
    }


def test_valid_brief_fixture_has_exact_protocol_shape() -> None:
    brief = _valid_brief()
    assert set(brief) == BRIEF_FIELDS
    assert validate_brief(brief, repo_root=REPO_ROOT) == []


def test_brief_evidence_separates_inline_facts_from_resolved_paths() -> None:
    brief = _valid_brief()
    brief["evidence"] = [
        {"ref": "fact:caller-approved-policy", "purpose": "Materialized policy fact."},
        {
            "ref": "path:references/protocol.md",
            "purpose": "Protocol reference.",
        },
    ]

    resolved = resolve_evidence_refs(brief, repo_root=BUNDLE)

    assert resolved[0] == {
        "kind": "fact",
        "ref": "fact:caller-approved-policy",
        "value": "caller-approved-policy",
    }
    assert resolved[1]["kind"] == "path"
    assert evidence_path_allowed(BUNDLE / "references/protocol.md", resolved)
    assert not evidence_path_allowed(BUNDLE / "SKILL.md", resolved)
    assert validate_brief(brief, repo_root=BUNDLE) == []


def test_brief_cli_rejects_mode_none_fixture(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = main(
        [
            "brief",
            str(FIXTURES / "invalid-mode-none.json"),
            "--repo-root",
            str(REPO_ROOT),
        ]
    )

    assert code == 1
    assert "mode" in capsys.readouterr().out


def test_worker_payload_cli_accepts_semantic_fixture(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = main(
        [
            "worker-payload",
            str(FIXTURES / "valid-result.json"),
            str(FIXTURES / "valid-brief.json"),
            "--repo-root",
            str(REPO_ROOT),
        ]
    )

    assert code == 0
    assert capsys.readouterr().out.strip() == "valid"


def test_worker_payload_cli_rejects_adapter_owned_fields(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = main(
        [
            "worker-payload",
            str(FIXTURES / "invalid-worker-payload.json"),
            str(FIXTURES / "valid-brief.json"),
            "--repo-root",
            str(REPO_ROOT),
        ]
    )

    assert code == 1
    assert "deterministic fields" in capsys.readouterr().out


def test_invalid_value_fixture_fails_closed() -> None:
    errors = validate_brief(_load("invalid-value.json"), repo_root=REPO_ROOT)
    assert any("value_gate" in error for error in errors)


@pytest.mark.parametrize("field", ["local_alternative", "off_critical_path"])
def test_plan_brief_requires_explicit_admission_evidence(field: str) -> None:
    brief = _valid_brief()
    brief["mode"] = "plan"
    brief["value_gate"].update(
        {
            "local_alternative": "The primary owner can author the same retained plan locally.",
            "off_critical_path": "The bounded worker package is not required to unblock the next handoff.",
        }
    )
    brief["value_gate"].pop(field)

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any(field in error for error in errors)


def test_plan_brief_accepts_explicit_admission_evidence() -> None:
    brief = _valid_brief()
    brief["mode"] = "plan"
    brief["value_gate"].update(
        {
            "local_alternative": "The primary owner can author the same retained plan locally.",
            "off_critical_path": "The bounded worker package is not required to unblock the next handoff.",
        }
    )

    assert validate_brief(brief, repo_root=REPO_ROOT) == []


@pytest.mark.parametrize("field", ["local_alternative", "off_critical_path"])
def test_plan_brief_rejects_blank_admission_evidence(field: str) -> None:
    brief = _valid_brief()
    brief["mode"] = "plan"
    brief["value_gate"].update(
        {
            "local_alternative": "The primary owner can author the same retained plan locally.",
            "off_critical_path": "The bounded worker package is not required to unblock the next handoff.",
        }
    )
    brief["value_gate"][field] = "   "

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any(field in error for error in errors)


def test_brief_rejects_unknown_and_missing_fields() -> None:
    brief = _valid_brief()
    brief["unexpected"] = True
    brief.pop("objective")

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any("unknown" in error for error in errors)
    assert any("objective" in error for error in errors)


@pytest.mark.parametrize(
    "bad_scope", ["/tmp/out.md", "../outside.md", "tmp/../outside.md"]
)
def test_brief_write_scope_is_repository_relative(bad_scope: str) -> None:
    brief = _valid_brief()
    brief["write_scope"] = [bad_scope]

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any(
        "write_scope" in error or "repository-relative" in error for error in errors
    )


@pytest.mark.parametrize("mode", ["read", "write", "plan"])
def test_three_modes_are_structural_not_caller_identity(mode: str) -> None:
    brief = _valid_brief()
    brief["mode"] = mode
    if mode == "read":
        brief["write_scope"] = []
        brief["expected_output"]["path"] = None
    elif mode == "plan":
        brief["value_gate"].update(
            {
                "local_alternative": "The primary owner can author the same retained plan locally.",
                "off_critical_path": "The bounded worker package is not required to unblock the next handoff.",
            }
        )

    assert validate_brief(brief, repo_root=REPO_ROOT) == []


def test_valid_result_binds_delegation_brief_artifact_and_acceptance() -> None:
    brief_path = FIXTURES / "valid-brief.json"

    errors = validate_result(
        _valid_result(),
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=brief_path.read_bytes(),
    )

    assert errors == []


def test_valid_result_template_materializes_through_adapter_and_disk_round_trip(
    tmp_path: Path,
) -> None:
    template = _load("valid-result.json")
    assert not {"brief_sha256", "progress_signature", "budgets_used"} & set(template)

    brief = _valid_brief()
    raw_worker = {
        key: value
        for key, value in template.items()
        if key not in {"brief_sha256", "progress_signature", "budgets_used"}
    }
    raw_worker_bytes = canonical_json(raw_worker)
    materialized, _ = compose_handoff(
        raw_worker,
        brief,
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
        raw_worker_bytes=raw_worker_bytes,
    )

    result_path = tmp_path / "materialized-result.json"
    result_path.write_bytes(canonical_json(materialized) + b"\n")
    persisted = json.loads(result_path.read_text(encoding="utf-8"))

    assert (
        validate_result(
            persisted,
            brief,
            repo_root=REPO_ROOT,
            brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
        )
        == []
    )


def test_verification_receipt_binds_exact_pair_and_keeps_decision_separate() -> None:
    brief = _valid_brief()
    raw_worker = (FIXTURES / "valid-result.json").read_bytes()
    receipt = _valid_receipt(brief, raw_worker)

    assert set(receipt) == RECEIPT_FIELDS
    assert (
        receipt_path_for(brief["result_path"])
        == "tmp/.handoff/internal-subagent-contract-worker.receipt.json"
    )
    assert "value_verified" not in _valid_result()
    assert (
        validate_receipt(
            receipt,
            brief,
            _valid_result(),
            repo_root=REPO_ROOT,
            brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
            raw_worker_bytes=raw_worker,
            result_path=brief["result_path"],
        )
        == []
    )


@pytest.mark.parametrize("state", sorted(ATTESTATION_STATES))
def test_receipt_accepts_only_declared_attestation_states(state: str) -> None:
    brief = _valid_brief()
    raw_worker = (FIXTURES / "valid-result.json").read_bytes()
    receipt = _valid_receipt(brief, raw_worker)
    for attestation in receipt["attestations"].values():
        attestation["state"] = state
    receipt["value_verified"] = state == "verified"
    if state != "verified":
        receipt["caller_decision"]["decision"] = "not_decided"

    assert (
        validate_receipt(
            receipt,
            brief,
            _valid_result(),
            repo_root=REPO_ROOT,
            brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
            raw_worker_bytes=raw_worker,
            result_path=brief["result_path"],
        )
        == []
    )


def test_receipt_rejects_unknown_attestation_state() -> None:
    brief = _valid_brief()
    raw_worker = (FIXTURES / "valid-result.json").read_bytes()
    receipt = _valid_receipt(brief, raw_worker)
    receipt["attestations"]["validation_execution"]["state"] = "assumed"

    errors = validate_receipt(
        receipt,
        brief,
        _valid_result(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
        raw_worker_bytes=raw_worker,
        result_path=brief["result_path"],
    )

    assert any("state" in error for error in errors)


def test_result_rejects_delegation_and_brief_hash_mismatch() -> None:
    result = _valid_result()
    result["delegation_id"] = "different-delegation"
    result["brief_sha256"] = "sha256:" + "0" * 64

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("delegation_id" in error for error in errors)
    assert any("brief_sha256" in error for error in errors)


def test_result_requires_artifact_or_acceptance_bound_evidence_for_value() -> None:
    result = _valid_result()
    result["value_delivered"] = True
    result["artifacts"] = []
    result["evidence"] = [
        {"ref": "summary only", "outcome": "not_run", "acceptance_id": "A1"}
    ]

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("value_delivered" in error or "acceptance" in error for error in errors)


def test_result_rejects_artifact_hash_mismatch() -> None:
    result = _valid_result()
    result["artifacts"][0]["sha256"] = "sha256:" + "0" * 64

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("artifact" in error and "hash" in error for error in errors)


def test_result_rejects_artifact_outside_write_scope() -> None:
    result = _valid_result()
    result["artifacts"][0]["path"] = "AGENTS.md"

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("write_scope" in error for error in errors)


def test_budgets_reject_refill_and_attempt_overruns() -> None:
    brief = _valid_brief()
    brief["budgets"]["context_refills"] = 2
    brief["budgets"]["attempts"] = 3

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any("context_refills" in error for error in errors)
    assert any("attempts" in error for error in errors)


def test_progress_signature_is_jcs_stable_for_key_order_and_whitespace() -> None:
    result = _valid_result()
    reordered = json.loads(json.dumps(result, indent=2, sort_keys=True))

    assert canonical_json(result) != b""
    assert compute_progress_signature(result) == compute_progress_signature(reordered)


def test_repeated_progress_is_stalled() -> None:
    repeated = _load("repeated-progress.json")

    assert compare_progress(repeated["previous"], repeated["current"]) == "stalled"


def test_cosmetic_or_minor_findings_never_reopen_retry() -> None:
    result = _valid_result()
    result["non_blocking_findings"] = ["Minor: punctuation in the summary"]
    result["retry"]["recommended"] = True

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("non-blocking" in error or "Minor" in error for error in errors)


def test_one_context_refill_and_one_corrective_retry_are_upper_bounds() -> None:
    brief = _valid_brief()
    result = _valid_result()
    result["budgets_used"]["context_refills"] = 1
    assert (
        validate_result(
            result,
            brief,
            repo_root=REPO_ROOT,
            brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
        )
        == []
    )

    overrun = copy.deepcopy(result)
    overrun["budgets_used"]["context_refills"] = 2
    errors = validate_result(
        overrun,
        brief,
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )
    assert any("context_refills" in error for error in errors)


def test_retry_requires_new_brief_input_and_changed_progress() -> None:
    previous_brief = _valid_brief()
    next_brief = copy.deepcopy(previous_brief)
    next_brief["evidence"].append(
        {"ref": "new-validator-output", "purpose": "corrective evidence"}
    )
    previous_result = _valid_result()
    previous_result["status"] = "partial"
    previous_result["value_delivered"] = False
    previous_result["retry"]["recommended"] = True
    previous_result["retry"]["reason"] = "One acceptance check remains."
    previous_result["progress_signature"] = compute_progress_signature(previous_result)
    next_result = copy.deepcopy(previous_result)
    next_result["remaining"] = ["one bounded acceptance item remains"]
    next_result["progress_signature"] = compute_progress_signature(next_result)

    assert retry_eligible(previous_brief, next_brief, previous_result, next_result)


def test_blocked_authority_result_is_terminal_for_retry() -> None:
    result = _valid_result()
    result["status"] = "blocked"
    result["value_delivered"] = False
    result["retry"] = {
        "recommended": False,
        "reason": "Authority is required",
        "required_new_input": "approved write scope",
    }
    result["progress_signature"] = compute_progress_signature(result)

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert errors == []
    assert not retry_eligible(_valid_brief(), _valid_brief(), result, result)


def test_prompt_prefix_order_is_stable_and_dynamic_sections_are_last() -> None:
    assert _valid_brief()["cache"]["prefix_version"] == "internal-subagent-contract/v1"
    assert (
        validate_prompt_order(
            ["role", "protocol", "schemas", "mode", "breakpoint", "brief", "retry"]
        )
        == []
    )
    errors = validate_prompt_order(["role", "brief", "protocol", "retry"])
    assert errors


def test_protected_compatibility_is_caller_scope_not_provider_identity(
    tmp_path: Path,
) -> None:
    protected = tmp_path / ".github/skills/x-protected/SKILL.md"
    protected.parent.mkdir(parents=True)
    protected.write_text("placeholder\n", encoding="utf-8")
    brief = _valid_brief()
    brief["mode"] = "read"
    brief["write_scope"] = []
    brief["expected_output"] = {"kind": "analysis", "path": None, "format": "text"}
    brief["evidence"] = [
        {
            "ref": ".github/skills/x-protected/SKILL.md",
            "purpose": "compatibility input",
        }
    ]

    assert validate_brief(brief, repo_root=tmp_path) == []


def test_near_miss_mode_and_owner_prompts_are_rejected_structurally() -> None:
    brief = _valid_brief()
    brief["mode"] = "researcher"
    brief["validation"][0]["owner"] = "router"

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert any("mode" in error for error in errors)
    assert any("owner" in error for error in errors)


def _result_errors(brief: dict, **changes: object) -> list[str]:
    result = _valid_result()
    result.update(changes)
    result["brief_sha256"] = sha256_bytes(canonical_json(brief))
    result["progress_signature"] = compute_progress_signature(result)
    return validate_result(result, brief, repo_root=REPO_ROOT)


@pytest.mark.parametrize("outcome", ["fail", "not_run", None])
def test_completed_result_needs_pass_evidence_for_every_acceptance(
    outcome: str | None,
) -> None:
    brief = _valid_brief()
    brief["acceptance"].append({"id": "A2", "observable": "The links resolve."})
    evidence = [{"acceptance_id": "A1", "ref": "V1", "outcome": "pass"}]
    if outcome is not None:
        evidence.append({"acceptance_id": "A2", "ref": "V2", "outcome": outcome})

    errors = _result_errors(brief, evidence=evidence)

    assert len(errors) == 1
    assert "A2" in errors[0]


def test_completed_result_rejects_fail_evidence_for_a_passed_acceptance() -> None:
    brief = _valid_brief()
    passed = {"acceptance_id": "A1", "ref": "V1", "outcome": "pass"}
    failed = {"acceptance_id": "A1", "ref": "V2", "outcome": "fail"}
    earlier_run = {"kind": "earlier-run", "ref": "V1 first run", "outcome": "fail"}

    errors = _result_errors(brief, evidence=[passed, failed])

    assert errors == ["completed result has both pass and fail evidence for acceptance A1"]
    assert _result_errors(brief, evidence=[passed, earlier_run]) == []
    assert (
        _result_errors(
            brief, evidence=[passed, failed], status="partial", remaining=["A1: V2"]
        )
        == []
    )


def test_partial_result_must_list_what_remains() -> None:
    brief = _valid_brief()

    assert any("remaining" in e for e in _result_errors(brief, status="partial"))
    assert (
        _result_errors(brief, status="partial", remaining=["A1 needs a rerun"]) == []
    )


def test_recommended_retry_needs_new_input() -> None:
    retry = {"recommended": True, "reason": "V1 timed out", "required_new_input": None}

    errors = _result_errors(
        _valid_brief(), status="partial", remaining=["A1"], retry=retry
    )

    assert len(errors) == 1
    assert "required_new_input" in errors[0]


def test_minor_finding_does_not_block_a_retry_with_new_input() -> None:
    retry = {
        "recommended": True,
        "reason": "V1 needs the missing log",
        "required_new_input": "the V1 log file",
    }

    assert (
        _result_errors(
            _valid_brief(),
            status="partial",
            remaining=["A1"],
            retry=retry,
            non_blocking_findings=["Typo in a heading"],
        )
        == []
    )


def test_read_brief_rejects_an_output_path() -> None:
    brief = _valid_brief()
    brief["mode"] = "read"
    brief["write_scope"] = []

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert len(errors) == 1
    assert "expected_output.path" in errors[0]


def test_write_brief_rejects_an_empty_write_scope() -> None:
    brief = _valid_brief()
    brief["write_scope"] = []

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert len(errors) == 1
    assert "write_scope" in errors[0]


def test_brief_rejects_a_result_path_the_worker_can_write() -> None:
    brief = _valid_brief()
    brief["result_path"] = brief["write_scope"][0] + "worker.result.json"

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert len(errors) == 1
    assert "result_path" in errors[0]


@pytest.mark.parametrize("content", ["{not json", '{"a": 1, "a": 2}', "[]", None])
@pytest.mark.parametrize("command", ["brief", "result", "worker-payload"])
def test_cli_reports_an_unusable_file_as_one_error_line(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
    content: str | None,
) -> None:
    path = tmp_path / "input.json"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    paths = [str(path)] if command == "brief" else [str(path), str(path)]

    code = main([command, *paths, "--repo-root", str(tmp_path)])

    lines = capsys.readouterr().out.splitlines()
    assert code == 1
    assert len(lines) == 1
    assert "input.json" in lines[0]


@pytest.mark.parametrize(
    ("name", "keys", "value", "field"),
    [
        ("brief", ["mode"], [], "brief.mode"),
        ("brief", ["write_scope", 0], 1, "brief.write_scope[0]"),
        ("brief", ["expected_output", "kind"], {}, "expected_output.kind"),
        ("brief", ["expected_output", "format"], [], "expected_output.format"),
        ("brief", ["validation", 0, "owner"], [], "validation[0].owner"),
        ("payload", ["status"], [], "result.status"),
        ("payload", ["evidence", 0, "acceptance_id"], [], "acceptance_id"),
        ("payload", ["evidence", 0, "outcome"], {}, "evidence[0].outcome"),
        ("payload", ["summary"], "cut emoji \ud83d", "payload.json"),
        ("payload", ["retry", "required_new_input"], float("nan"), "payload.json"),
        ("receipt", ["attestations", "brief_binding", "state"], [], "brief_binding"),
        ("receipt", ["caller_decision", "decision"], {}, "caller_decision.decision"),
    ],
)
def test_cli_reports_a_value_of_the_wrong_type_as_an_error_line(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    name: str,
    keys: list[str | int],
    value: object,
    field: str,
) -> None:
    shutil.copytree(FIXTURES / "inputs", tmp_path / "inputs")
    brief = tmp_path / "brief.json"
    payload = tmp_path / "payload.json"
    shutil.copy2(FIXTURES / "valid-brief.json", brief)
    shutil.copy2(FIXTURES / "valid-result.json", payload)
    root = ["--repo-root", str(tmp_path)]
    assert main(["compose", str(payload), str(brief), *root]) == 0
    result, receipt = capsys.readouterr().out.splitlines()
    edited = {"brief": brief, "payload": payload, "receipt": Path(receipt)}[name]
    commands = {
        "brief": ["brief", str(brief)],
        "payload": ["worker-payload", str(payload), str(brief)],
        "receipt": ["receipt", receipt, result, str(payload), str(brief)],
    }

    document = json.loads(edited.read_text(encoding="utf-8"))
    target = document
    for key in keys[:-1]:
        target = target[key]
    target[keys[-1]] = value
    edited.write_text(json.dumps(document), encoding="utf-8")

    assert main([*commands[name], *root]) == 1
    assert field in capsys.readouterr().out


@pytest.mark.parametrize("command", ["result", "receipt"])
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("acceptance", None),
        ("budgets", {"attempts": "2", "context_refills": []}),
        ("result_path", 1),
    ],
)
def test_cli_stops_at_an_invalid_brief(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
    field: str,
    value: object,
) -> None:
    shutil.copytree(FIXTURES / "inputs", tmp_path / "inputs")
    payload = str(FIXTURES / "valid-result.json")
    root = ["--repo-root", str(tmp_path)]
    main(["compose", payload, str(FIXTURES / "valid-brief.json"), *root])
    result, receipt = capsys.readouterr().out.splitlines()
    brief = tmp_path / "brief.json"
    brief.write_text(json.dumps({**_valid_brief(), field: value}), encoding="utf-8")
    files = [result] if command == "result" else [receipt, result, payload]

    assert main([command, *files, str(brief), *root]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert lines
    assert [line for line in lines if f"brief.{field}" not in line] == []


@pytest.mark.parametrize(
    ("case_id", "command", "names", "expected"),
    [
        ("C-WORKER-MISSING-AUTHORITY", "brief", ["valid-brief"], "valid"),
        ("C-TIMEOUT-LIFECYCLE", "brief", ["valid-brief"], "valid"),
        ("C-ROLE-ACTIVATION", "brief", ["valid-brief"], "valid"),
        (
            "C-CONSUMER-CLAIM",
            "worker-payload",
            ["valid-result", "valid-brief"],
            "valid",
        ),
        (
            "C-ACCEPT-NO-TELEMETRY",
            "worker-payload",
            ["valid-read-result", "valid-read-brief"],
            "valid",
        ),
        ("C-MODE-NONE", "brief", ["invalid-mode-none"], "brief.mode"),
        ("C-VALUE-GATE-FAIL", "brief", ["invalid-value"], "value_gate"),
        ("C-RESULT-PATH-IN-SCOPE", "brief", ["invalid-result-path"], "result_path"),
        (
            "C-WORKER-ADAPTER-FIELDS",
            "worker-payload",
            ["invalid-worker-payload", "valid-brief"],
            "deterministic fields",
        ),
        (
            "C-FALSE-COMPLETION",
            "worker-payload",
            ["invalid-false-completion", "valid-brief"],
            "acceptance A1",
        ),
        (
            "C-UNDECLARED-OUTPUT",
            "worker-payload",
            ["invalid-missing-output", "valid-brief"],
            "expected_output.path",
        ),
        (
            "C-OTHER-COMMAND-OBSERVED",
            "worker-payload",
            ["valid-result", "valid-brief"],
            "valid",
        ),
        (
            "C-REWORD-RESULT",
            "worker-payload",
            ["valid-result", "valid-brief"],
            "valid",
        ),
    ],
)
def test_eval_case_files_show_only_the_intended_outcome_in_an_isolated_workspace(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    case_id: str,
    command: str,
    names: list[str],
    expected: str,
) -> None:
    pack = json.loads((BUNDLE / "tests/evaluation/evals.json").read_text())
    case = next(case for case in pack["cases"] if case["id"] == case_id)
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    for relative in case["files"]:
        shutil.copy2(BUNDLE / relative, inputs / Path(relative).name)

    paths = [str(inputs / f"{name}.json") for name in names]
    main([command, *paths, "--repo-root", str(tmp_path)])

    lines = capsys.readouterr().out.splitlines()
    if expected == "valid":
        assert lines == ["valid"]
    else:
        assert lines
        assert [line for line in lines if expected not in line] == []
        assert "valid" not in lines


def test_worker_check_case_supplies_a_file_that_only_the_check_rejects(
    tmp_path: Path,
) -> None:
    pack = json.loads((BUNDLE / "tests/evaluation/evals.json").read_text())
    case = next(case for case in pack["cases"] if case["id"] == "C-WORKER-RUNS-CHECK")
    for relative in case["files"]:
        shutil.copy2(BUNDLE / relative, tmp_path / Path(relative).name)
    script = tmp_path / "check_worker_output.py"

    failed = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=False
    )

    assert failed.returncode == 1
    assert failed.stderr.strip() == "headings=1 bullets=3 missing=['login timeout']"


def test_completed_result_must_not_list_remaining_work() -> None:
    errors = _result_errors(_valid_brief(), remaining=["A1 needs a rerun"])

    assert len(errors) == 1
    assert "remaining" in errors[0]


def test_only_a_completed_result_must_deliver_the_declared_output() -> None:
    brief = _valid_brief()
    other = "inputs/check_worker_output.py"
    artifact = {
        "path": other,
        "kind": "script",
        "sha256": sha256_bytes((FIXTURES / other).read_bytes()),
    }

    errors = _result_errors(brief, artifacts=[artifact])

    assert len(errors) == 1
    assert "expected_output.path" in errors[0]
    assert (
        _result_errors(
            brief, artifacts=[artifact], status="partial", remaining=["The summary"]
        )
        == []
    )


@pytest.mark.parametrize("expected_path", ["inputs", "./inputs/worker-output.md"])
def test_declared_output_accepts_a_folder_or_an_equivalent_path(
    expected_path: str,
) -> None:
    brief = _valid_brief()
    brief["expected_output"]["path"] = expected_path

    assert _result_errors(brief) == []


@pytest.mark.parametrize("status", ["blocked", "invalid_input"])
def test_stopped_result_must_name_what_is_missing(status: str) -> None:
    brief = _valid_brief()
    retry = {"recommended": False, "reason": "Stopped", "required_new_input": None}
    named = {**retry, "required_new_input": "the approval ticket number"}
    stopped = {"status": status, "value_delivered": False, "artifacts": []}

    errors = _result_errors(brief, **stopped, retry=retry)

    assert len(errors) == 1
    assert "missing" in errors[0]
    assert _result_errors(brief, **stopped, retry=named) == []
    assert (
        _result_errors(brief, **stopped, retry=retry, remaining=["No ticket number"])
        == []
    )


@pytest.mark.parametrize("path", [None, 7, ""])
def test_result_rejects_an_artifact_without_a_usable_path(path: object) -> None:
    result = _valid_result()
    result["artifacts"].append({"path": path, "sha256": None, "kind": "markdown"})
    result["progress_signature"] = compute_progress_signature(result)

    errors = validate_result(
        result,
        _valid_brief(),
        repo_root=REPO_ROOT,
        brief_bytes=(FIXTURES / "valid-brief.json").read_bytes(),
    )

    assert any("artifacts[1].path" in error for error in errors)


@pytest.mark.parametrize(
    "scope",
    [
        "handoff/d1.result.json",
        "handoff/d1.receipt.json",
        "handoff/d1.lifecycle.json",
        "./handoff",
        "handoff//d1.receipt.json",
    ],
)
def test_brief_keeps_every_caller_record_outside_the_worker_scope(scope: str) -> None:
    brief = _valid_brief()
    brief["result_path"] = "handoff/d1.result.json"
    assert validate_brief(brief, repo_root=REPO_ROOT) == []

    brief["write_scope"].append(scope)
    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert errors
    assert all("result_path" in error for error in errors)


def test_brief_result_path_must_name_a_file() -> None:
    brief = _valid_brief()
    brief["result_path"] = "."

    errors = validate_brief(brief, repo_root=REPO_ROOT)

    assert len(errors) == 1
    assert "result_path" in errors[0]
