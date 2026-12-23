import copy
import json
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BUNDLE / "scripts"))

from runtime_evidence import (  # noqa: E402
    AdapterError,
    RuntimeObservation,
    bounded_diagnostics,
    compose_handoff,
    compose_lifecycle_record,
    evaluate_runtime_evidence,
    isolated_diagnostics,
    persist_handoff,
    persist_lifecycle_record,
    resolve_evidence_allowlist,
    validate_path_identity,
)
from subagent_contract import (  # noqa: E402
    bind_final_artifact,
    compute_progress_signature,
    compute_semantic_fingerprint,
    invalidate_attestation,
    main,
    primary_owner_decision,
    sha256_path,
    validate_lifecycle_record,
    validate_payload_schema,
    validate_receipt,
)

ARTIFACT_SHA256 = "c7c5c1d70c5dec4416ab6158afd0b223ef40c29b1dc1f97ed9428b94d4cadb1c"


def _brief(root: Path, mode: str = "write") -> dict:
    output = "out/result.md" if mode != "read" else None
    value_gate = {
        "autonomous": True,
        "verifiable": True,
        "leverage": "Multiple bounded checks.",
    }
    if mode == "plan":
        value_gate.update(
            {
                "local_alternative": "The primary owner can author the same retained plan locally.",
                "off_critical_path": "The bounded worker package is not required to unblock the next handoff.",
            }
        )
    return {
        "schema_version": 1,
        "delegation_id": f"flow-{mode}",
        "mode": mode,
        "objective": "Produce one bounded observable result.",
        "value_gate": value_gate,
        "evidence": [{"ref": "path:inputs", "purpose": "Authorized input root"}],
        "constraints": ["Use only authorized evidence."],
        "write_scope": [] if mode == "read" else ["out"],
        "expected_output": {
            "kind": "analysis" if mode == "read" else "artifact",
            "path": output,
            "format": "markdown",
        },
        "acceptance": [{"id": "A1", "observable": "Caller can verify the result."}],
        "validation": [
            {
                "id": "V1",
                "owner": "worker",
                "command": "true",
                "pass_signal": "exit-code-0",
            }
        ],
        "budgets": {"attempts": 2, "context_refills": 1},
        "result_path": f"handoff/{mode}.result.json",
        "cache": {
            "prefix_version": "internal-subagent-contract/v1",
            "key_class": "worker-role",
        },
    }


def _raw_worker(brief: dict) -> dict:
    artifacts = []
    if brief["mode"] != "read":
        artifacts = [{"path": brief["expected_output"]["path"], "kind": "markdown"}]
    return {
        "schema_version": 1,
        "delegation_id": brief["delegation_id"],
        "status": "completed",
        "value_delivered": True,
        "summary": "Bounded work completed.",
        "artifacts": artifacts,
        "evidence": [{"acceptance_id": "A1", "ref": "V1", "outcome": "pass"}],
        "non_blocking_findings": [],
        "remaining": [],
        "retry": {
            "recommended": False,
            "reason": "No retry needed.",
            "required_new_input": None,
        },
    }


def _setup(tmp_path: Path, mode: str = "write") -> tuple[dict, dict, bytes]:
    (tmp_path / "inputs").mkdir()
    (tmp_path / "inputs/source.md").write_text("source", encoding="utf-8")
    brief = _brief(tmp_path, mode)
    raw = _raw_worker(brief)
    if mode != "read":
        (tmp_path / "out").mkdir()
        (tmp_path / brief["expected_output"]["path"]).write_text(
            "artifact", encoding="utf-8"
        )
    return brief, raw, json.dumps(raw, sort_keys=True).encode()


@pytest.mark.parametrize("mode", ["read", "write", "plan"])
def test_compose_handoff_preserves_worker_semantics_for_all_modes(
    tmp_path: Path, mode: str
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path, mode)
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
        observation=RuntimeObservation(
            attempts=1,
            context_refills=0,
            wall_seconds=2,
            validation_observed=True,
            command="true",
            outcome="pass",
            evidence_ref="runtime:test-output",
        ),
    )

    assert result["summary"] == raw["summary"]
    assert result["budgets_used"] == {
        "attempts": 1,
        "context_refills": 0,
        "wall_seconds": 2,
    }
    assert receipt["attestations"]["validation_execution"]["state"] == "verified"
    assert receipt["caller_decision"]["decision"] == "not_decided"
    assert receipt["value_verified"] is False


def test_compose_handoff_is_deterministic_for_repeated_inputs(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    brief_bytes = json.dumps(brief).encode()
    observation = RuntimeObservation(attempts=1, context_refills=0, wall_seconds=2)

    first = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        raw_worker_bytes=raw_bytes,
        observation=observation,
    )
    second = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        raw_worker_bytes=raw_bytes,
        observation=observation,
    )

    assert first == second


def test_evidence_allowlist_rejects_unlisted_or_escaping_inputs(tmp_path: Path) -> None:
    brief, _, _ = _setup(tmp_path)
    allowed = resolve_evidence_allowlist(brief, repo_root=tmp_path)
    assert allowed == ((tmp_path / "inputs/source.md").resolve(),)

    brief["evidence"] = [{"ref": "path:missing", "purpose": "Not present"}]
    with pytest.raises(AdapterError, match="evidence"):
        resolve_evidence_allowlist(brief, repo_root=tmp_path)

    outside = tmp_path.parent / "outside-evidence.txt"
    outside.write_text("outside", encoding="utf-8")
    (tmp_path / "inputs/escape").symlink_to(outside)
    brief["evidence"] = [{"ref": "path:inputs", "purpose": "Escaping link"}]
    with pytest.raises(AdapterError, match="symlink|allowlist|repository"):
        resolve_evidence_allowlist(brief, repo_root=tmp_path)


def test_compose_handoff_rejects_artifact_hash_scope_and_semantic_mismatches(
    tmp_path: Path,
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    out_of_scope = copy.deepcopy(raw)
    out_of_scope["artifacts"] = [{"path": "inputs/source.md", "kind": "markdown"}]
    with pytest.raises(AdapterError, match="scope"):
        compose_handoff(
            out_of_scope,
            brief,
            repo_root=tmp_path,
            brief_bytes=json.dumps(brief).encode(),
            raw_worker_bytes=raw_bytes,
        )

    bad_hash = copy.deepcopy(raw)
    bad_hash["artifacts"][0]["sha256"] = "sha256:" + "0" * 64
    with pytest.raises(AdapterError, match="hash"):
        compose_handoff(
            bad_hash,
            brief,
            repo_root=tmp_path,
            brief_bytes=json.dumps(brief).encode(),
            raw_worker_bytes=raw_bytes,
        )

    semantic_mutation = copy.deepcopy(raw)
    semantic_mutation["brief_sha256"] = "sha256:" + "0" * 64
    with pytest.raises(AdapterError, match="deterministic"):
        compose_handoff(
            semantic_mutation,
            brief,
            repo_root=tmp_path,
            brief_bytes=json.dumps(brief).encode(),
            raw_worker_bytes=raw_bytes,
        )


@pytest.mark.parametrize("bare", [str.lower, str.upper])
def test_compose_handoff_accepts_a_correct_hash_without_the_prefix(
    tmp_path: Path, bare: Callable[[str], str]
) -> None:
    brief, raw, _ = _setup(tmp_path)
    # SHA-256 of the bytes `artifact`, computed with `shasum -a 256`.
    raw["artifacts"][0]["sha256"] = bare(ARTIFACT_SHA256)

    result, _ = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=json.dumps(raw).encode(),
    )

    assert result["artifacts"][0]["sha256"] == f"sha256:{ARTIFACT_SHA256}"


def test_compose_handoff_rejects_raw_worker_semantic_mutation(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    semantic_mutation = copy.deepcopy(raw)
    semantic_mutation["summary"] = "silently rewritten"

    with pytest.raises(AdapterError, match="deterministic"):
        compose_handoff(
            semantic_mutation,
            brief,
            repo_root=tmp_path,
            brief_bytes=json.dumps(brief).encode(),
            raw_worker_bytes=raw_bytes,
        )


def test_unobserved_validation_and_telemetry_are_not_presented_as_verified(
    tmp_path: Path,
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path, "read")
    result, receipt = compose_handoff(
        raw, brief, repo_root=tmp_path, brief_bytes=json.dumps(brief).encode(), raw_worker_bytes=raw_bytes
    )

    assert result["budgets_used"]["wall_seconds"] is None
    assert receipt["attestations"]["validation_execution"]["state"] == "worker_claim"
    assert receipt["attestations"]["budget_accounting"]["state"] == "unavailable"


def test_runtime_evaluator_distinguishes_claims_observations_and_missing_telemetry() -> (
    None
):
    claim = evaluate_runtime_evidence(RuntimeObservation())
    observed = evaluate_runtime_evidence(
        RuntimeObservation(
            validation_observed=True,
            command="python3 -m pytest -q",
            outcome="pass",
            evidence_ref="runtime:test-output",
        )
    )
    failed = evaluate_runtime_evidence(
        RuntimeObservation(
            validation_observed=True,
            command="python3 -m pytest -q",
            outcome="fail",
            evidence_ref="runtime:test-output",
        )
    )
    unavailable = evaluate_runtime_evidence(
        RuntimeObservation(validation_observed=True, command="python3 -m pytest -q")
    )

    assert claim["state"] == "worker_claim"
    assert observed == {
        "state": "verified",
        "source": "runtime",
        "command": "python3 -m pytest -q",
        "outcome": "pass",
        "evidence_ref": "runtime:test-output",
    }
    assert failed["state"] == "failed"
    assert unavailable["state"] == "unavailable"


@pytest.mark.parametrize(
    ("event", "terminal_state"),
    [
        ("timeout", "stalled"),
        ("interrupted", "stalled"),
        ("unavailable", "unavailable"),
        ("no_terminal_result", "stalled"),
    ],
)
def test_lifecycle_record_does_not_fabricate_worker_result_or_receipt(
    tmp_path: Path, event: str, terminal_state: str
) -> None:
    brief, _, _ = _setup(tmp_path, "read")
    brief_bytes = json.dumps(brief, sort_keys=True).encode()

    record = compose_lifecycle_record(
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        event=event,
        reason=f"worker lifecycle ended with {event}",
    )

    assert record["delegation_id"] == brief["delegation_id"]
    assert record["lifecycle"]["event"] == event
    assert record["terminal"]["state"] == terminal_state
    assert record["terminal"]["output"] is None
    assert record["worker_result"] is None
    assert record["verification_receipt"] is None


def test_persist_lifecycle_record_uses_separate_sibling_without_result_or_receipt(
    tmp_path: Path,
) -> None:
    brief, _, _ = _setup(tmp_path, "read")
    brief_bytes = json.dumps(brief, sort_keys=True).encode()
    record = compose_lifecycle_record(
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        event="timeout",
        reason="worker did not emit terminal output",
    )

    lifecycle_path = persist_lifecycle_record(
        record,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
    )

    assert lifecycle_path == tmp_path / "handoff/read.lifecycle.json"
    assert json.loads(lifecycle_path.read_text()) == record
    assert not (tmp_path / brief["result_path"]).exists()
    assert not (tmp_path / "handoff/read.receipt.json").exists()


@pytest.mark.parametrize(
    ("event", "reason", "evidence_ref", "brief_bytes", "error"),
    [
        ("unknown", "worker stopped", None, None, "unsupported lifecycle event"),
        ("timeout", "   ", None, None, "reason must be non-empty"),
        ("timeout", "worker stopped", "   ", None, "evidence_ref must be non-empty"),
        ("timeout", "worker stopped", None, b"{}", "brief bytes do not match"),
    ],
)
def test_lifecycle_record_rejects_invalid_input(
    tmp_path: Path,
    event: str,
    reason: str,
    evidence_ref: str | None,
    brief_bytes: bytes | None,
    error: str,
) -> None:
    brief, _, _ = _setup(tmp_path, "read")
    supplied_brief_bytes = brief_bytes or json.dumps(brief, sort_keys=True).encode()

    with pytest.raises(AdapterError, match=error):
        compose_lifecycle_record(
            brief,
            repo_root=tmp_path,
            brief_bytes=supplied_brief_bytes,
            event=event,
            reason=reason,
            evidence_ref=evidence_ref,
        )


def test_validate_lifecycle_record_rejects_fabricated_terminal_payload(
    tmp_path: Path,
) -> None:
    brief, _, _ = _setup(tmp_path, "read")
    brief_bytes = json.dumps(brief, sort_keys=True).encode()
    record = compose_lifecycle_record(
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        event="timeout",
        reason="worker did not emit terminal output",
    )
    record["worker_result"] = {"status": "completed"}

    errors = validate_lifecycle_record(
        record,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
    )

    assert "lifecycle_record.worker_result must be null" in errors


@pytest.mark.parametrize(
    ("section", "field"), [("lifecycle", "event"), ("terminal", "state")]
)
def test_validate_lifecycle_record_reports_a_value_of_the_wrong_type(
    tmp_path: Path, section: str, field: str
) -> None:
    brief, _, _ = _setup(tmp_path, "read")
    brief_bytes = json.dumps(brief).encode()
    record = compose_lifecycle_record(
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        event="timeout",
        reason="worker did not emit terminal output",
    )
    record[section][field] = []

    errors = validate_lifecycle_record(
        record, brief, repo_root=tmp_path, brief_bytes=brief_bytes
    )

    assert f"lifecycle_record.{section}.{field} is invalid" in errors


def test_persistence_rejects_result_path_mismatch(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path, "read")
    result, receipt = compose_handoff(
        raw, brief, repo_root=tmp_path, brief_bytes=json.dumps(brief).encode(), raw_worker_bytes=raw_bytes
    )
    receipt["result_path"] = "handoff/other.result.json"

    with pytest.raises(AdapterError, match="result_path"):
        persist_handoff(result, receipt, brief, repo_root=tmp_path)


def test_persist_handoff_writes_caller_owned_result_and_receipt(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
    )

    result_path, receipt_path = persist_handoff(
        result, receipt, brief, repo_root=tmp_path
    )

    assert result_path == tmp_path / "handoff/write.result.json"
    assert receipt_path == tmp_path / "handoff/write.receipt.json"
    assert json.loads(result_path.read_text()) == result
    persisted_receipt = json.loads(receipt_path.read_text())
    assert (
        persisted_receipt["attestations"]["result_persistence"]["state"] == "verified"
    )


def test_bind_final_artifact_binds_final_bytes_and_semantic_fingerprint(
    tmp_path: Path,
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
    )
    manifest = {"plan_id": "T2", "targets": ["out/result.md"]}

    binding = bind_final_artifact(
        result,
        receipt,
        brief["expected_output"]["path"],
        manifest,
        repo_root=tmp_path,
    )

    assert binding.receipt["final_artifact"]["path"] == "out/result.md"
    assert binding.receipt["final_artifact"]["sha256"] == sha256_path(
        tmp_path / "out/result.md"
    )
    assert binding.receipt["final_artifact"][
        "semantic_fingerprint"
    ] == compute_semantic_fingerprint(manifest)


def test_stale_receipt_rejects_material_artifact_edit(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
    )
    binding = bind_final_artifact(
        result,
        receipt,
        brief["expected_output"]["path"],
        {"plan_id": "T2"},
        repo_root=tmp_path,
    )
    (tmp_path / "out/result.md").write_text("material edit", encoding="utf-8")

    errors = validate_receipt(
        binding.receipt,
        brief,
        binding.result,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
        result_path=brief["result_path"],
        manifest={"plan_id": "T2"},
    )

    assert any("final artifact" in error for error in errors)


def test_material_edit_invalidation_marks_attestation_failed() -> None:
    receipt = {
        "attestations": {"artifact_integrity": {"state": "verified"}},
        "value_verified": True,
    }

    invalidated = invalidate_attestation(receipt, "material edit")

    assert invalidated["attestations"]["artifact_integrity"]["state"] == "failed"
    assert invalidated["value_verified"] is False


def test_primary_owner_path_emits_no_worker_chain() -> None:
    decision = primary_owner_decision(False)

    assert decision["owner"] == "primary"
    assert decision["delegated"] is False
    assert decision["worker_chain"] is None


def test_path_identity_checks_type_and_expected_symlink_target(tmp_path: Path) -> None:
    target = tmp_path / "target.md"
    target.write_text("target", encoding="utf-8")
    link = tmp_path / "link.md"
    link.symlink_to(target)

    assert validate_path_identity(target, "file") == []
    assert validate_path_identity(link, "symlink", target) == []
    assert validate_path_identity(link, "file")
    assert validate_path_identity(link, "symlink", tmp_path / "other.md")


def test_isolated_diagnostics_select_only_requested_source() -> None:
    diagnostics = {
        "executor": ["executor failure"],
        "provider": ["provider failure"],
    }

    assert isolated_diagnostics(diagnostics, "executor") == ["executor failure"]
    assert "provider failure" not in isolated_diagnostics(diagnostics, "executor")


def test_bounded_diagnostics_marks_omitted_output() -> None:
    bounded = bounded_diagnostics(["one", "two", "three"], 2)

    assert len(bounded) == 2
    assert bounded[0:1] == ["one"]
    assert "omitted" in bounded[-1]


def test_payload_schema_rejects_unknown_and_malformed_payloads() -> None:
    errors = validate_payload_schema(
        {"id": "brief", "extra": True},
        {"id": str, "items": list},
    )

    assert any("missing" in error for error in errors)
    assert any("unknown" in error for error in errors)


def _write_inputs(tmp_path: Path, brief: dict, raw: dict) -> tuple[str, str]:
    brief_path = tmp_path / "brief.json"
    payload_path = tmp_path / "payload.json"
    brief_path.write_text(json.dumps(brief), encoding="utf-8")
    payload_path.write_text(json.dumps(raw), encoding="utf-8")
    return str(payload_path), str(brief_path)


@pytest.mark.parametrize(
    ("observed", "state"),
    [
        ([], "worker_claim"),
        (["--observed-outcome", "pass"], "unavailable"),
        (
            [
                "--observed-command",
                "true",
                "--observed-outcome",
                "pass",
                "--observed-ref",
                "caller:rerun",
            ],
            "verified",
        ),
    ],
)
def test_compose_cli_persists_only_what_the_caller_observed(
    tmp_path: Path, observed: list[str], state: str
) -> None:
    brief, raw, _ = _setup(tmp_path)
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)

    code = main(
        ["compose", payload_path, brief_path, *observed, "--repo-root", str(tmp_path)]
    )

    receipt = json.loads((tmp_path / "handoff/write.receipt.json").read_text())
    assert code == 0
    assert (tmp_path / "handoff/write.result.json").is_file()
    assert receipt["attestations"]["validation_execution"]["state"] == state
    assert receipt["caller_decision"]["decision"] == "not_decided"


def test_compose_cli_writes_nothing_for_a_rejected_payload(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    brief, raw, _ = _setup(tmp_path)
    raw["brief_sha256"] = "sha256:" + "0" * 64
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)

    code = main(["compose", payload_path, brief_path, "--repo-root", str(tmp_path)])

    assert code == 1
    assert "deterministic fields" in capsys.readouterr().out
    assert not (tmp_path / "handoff").exists()


@pytest.mark.parametrize(
    ("command", "prefix", "expected"),
    [
        ("compose", "invalid brief: ", {"objective", "mode"}),
        ("lifecycle", "invalid brief: ", {"objective", "mode"}),
        ("compose", "invalid composed result: ", {"summary", "status"}),
    ],
)
def test_adapter_cli_prints_one_error_per_line(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
    prefix: str,
    expected: set[str],
) -> None:
    brief, raw, _ = _setup(tmp_path)
    broken = brief if prefix == "invalid brief: " else raw
    broken.update(dict.fromkeys(expected, 7))
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)
    inputs = (
        [payload_path, brief_path]
        if command == "compose"
        else [brief_path, "--event", "timeout", "--reason", "No answer."]
    )

    code = main([command, *inputs, "--repo-root", str(tmp_path)])

    lines = capsys.readouterr().out.splitlines()
    assert code == 1
    assert len(lines) >= len(expected)
    assert all(line.startswith(prefix) for line in lines)
    for field in expected:
        assert sum(field in line for line in lines) == 1


def test_receipt_cli_accepts_a_decision_but_not_unproven_value(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    brief, raw, _ = _setup(tmp_path, "read")
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)
    main(["compose", payload_path, brief_path, "--repo-root", str(tmp_path)])
    receipt_path = tmp_path / "handoff/read.receipt.json"
    receipt = json.loads(receipt_path.read_text())
    receipt["caller_decision"]["decision"] = "accepted"
    command = [
        "receipt",
        str(receipt_path),
        str(tmp_path / "handoff/read.result.json"),
        payload_path,
        brief_path,
        "--repo-root",
        str(tmp_path),
    ]

    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    assert main(command) == 1
    assert "caller_acceptance" in capsys.readouterr().out

    receipt["attestations"]["caller_acceptance"] = {
        "state": "verified",
        "source": "caller",
        "evidence_ref": "caller:rerun",
    }
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    assert main(command) == 0

    capsys.readouterr()
    receipt["value_verified"] = True
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    assert main(command) == 1
    assert "every attestation" in capsys.readouterr().out


def test_lifecycle_cli_records_a_timeout_without_a_result(tmp_path: Path) -> None:
    brief, raw, _ = _setup(tmp_path, "read")
    _, brief_path = _write_inputs(tmp_path, brief, raw)

    code = main(
        [
            "lifecycle",
            brief_path,
            "--event",
            "timeout",
            "--reason",
            "no output after 10 minutes",
            "--repo-root",
            str(tmp_path),
        ]
    )

    record = json.loads((tmp_path / "handoff/read.lifecycle.json").read_text())
    assert code == 0
    assert record["terminal"] == {"state": "stalled", "output": None}
    assert record["lifecycle"]["reason"] == "no output after 10 minutes"
    assert not (tmp_path / "handoff/read.result.json").exists()
    assert not (tmp_path / "handoff/read.receipt.json").exists()


def test_compose_handoff_rejects_bytes_of_another_brief(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    original_bytes = json.dumps(brief).encode()
    brief["objective"] = "A different objective."

    with pytest.raises(AdapterError, match="brief bytes"):
        compose_handoff(
            raw,
            brief,
            repo_root=tmp_path,
            brief_bytes=original_bytes,
            raw_worker_bytes=raw_bytes,
        )


@pytest.mark.parametrize(
    ("commands", "outcome", "expected"),
    [
        (["true"], "pass", "verified"),
        (["true"], "fail", "failed"),
        (["true", "make lint"], "pass", "worker_claim"),
        (["true", "make lint"], "fail", "failed"),
    ],
)
def test_one_observation_verifies_only_a_brief_with_one_command(
    tmp_path: Path, commands: list[str], outcome: str, expected: str
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    brief["validation"] = [
        {"id": f"V{n}", "owner": "worker", "command": c, "pass_signal": "exit-code-0"}
        for n, c in enumerate(commands)
    ]

    _, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=json.dumps(brief).encode(),
        raw_worker_bytes=raw_bytes,
        observation=RuntimeObservation(
            validation_observed=True,
            command="true",
            outcome=outcome,
            evidence_ref="caller:rerun",
        ),
    )

    assert receipt["attestations"]["validation_execution"]["state"] == expected


def test_compose_cli_rejects_a_command_the_brief_does_not_declare(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    brief, raw, _ = _setup(tmp_path)
    brief["validation"][0]["command"] = "make test"
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)

    code = main(
        [
            "compose",
            payload_path,
            brief_path,
            "--observed-command",
            "true",
            "--observed-outcome",
            "pass",
            "--observed-ref",
            "caller:rerun",
            "--repo-root",
            str(tmp_path),
        ]
    )

    assert code == 1
    assert "brief.validation" in capsys.readouterr().out
    assert not (tmp_path / "handoff").exists()


@pytest.mark.parametrize(
    ("name", "field", "value"),
    [
        ("result", "summary", "A better summary."),
        ("result", "non_blocking_findings", ["Added later"]),
        ("brief", "objective", "A different objective."),
        ("payload", "summary", "A better summary."),
    ],
)
def test_receipt_cli_rejects_a_record_edited_after_composition(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    name: str,
    field: str,
    value: object,
) -> None:
    brief, raw, _ = _setup(tmp_path, "read")
    payload_path, brief_path = _write_inputs(tmp_path, brief, raw)
    main(["compose", payload_path, brief_path, "--repo-root", str(tmp_path)])
    files = {
        "receipt": str(tmp_path / "handoff/read.receipt.json"),
        "result": str(tmp_path / "handoff/read.result.json"),
        "payload": payload_path,
        "brief": brief_path,
    }
    command = ["receipt", *files.values(), "--repo-root", str(tmp_path)]
    assert main(command) == 0
    capsys.readouterr()

    edited = json.loads(Path(files[name]).read_text())
    edited[field] = value
    Path(files[name]).write_text(json.dumps(edited), encoding="utf-8")

    assert main(command) == 1
    assert capsys.readouterr().out.strip()


@pytest.mark.parametrize(
    "observation",
    [None, RuntimeObservation(attempts=2, context_refills=1, wall_seconds=30)],
)
def test_receipt_rejects_budgets_edited_after_composition(
    tmp_path: Path, observation: RuntimeObservation | None
) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    brief["budgets"] = {"attempts": 2, "context_refills": 1}
    brief_bytes = json.dumps(brief).encode()
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        raw_worker_bytes=raw_bytes,
        observation=observation,
    )

    def check(candidate: dict) -> list[str]:
        return validate_receipt(
            receipt,
            brief,
            candidate,
            repo_root=tmp_path,
            brief_bytes=brief_bytes,
            raw_worker_bytes=raw_bytes,
        )

    assert check(result) == []
    edited = copy.deepcopy(result)
    edited["budgets_used"]["wall_seconds"] = 5
    assert check(edited) == [
        "result.budgets_used does not match the composed receipt"
    ]


def test_receipt_rejects_an_artifact_the_worker_did_not_report(tmp_path: Path) -> None:
    brief, raw, raw_bytes = _setup(tmp_path)
    brief_bytes = json.dumps(brief).encode()
    result, receipt = compose_handoff(
        raw,
        brief,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        raw_worker_bytes=raw_bytes,
    )
    extra = tmp_path / "out/extra.md"
    extra.write_text("extra", encoding="utf-8")
    result["artifacts"].append(
        {"path": "out/extra.md", "sha256": sha256_path(extra), "kind": "markdown"}
    )
    result["progress_signature"] = compute_progress_signature(result)

    errors = validate_receipt(
        receipt,
        brief,
        result,
        repo_root=tmp_path,
        brief_bytes=brief_bytes,
        raw_worker_bytes=raw_bytes,
    )

    assert len(errors) == 1
    assert "artifacts" in errors[0]
