"""Validate the portable internal subagent brief/result protocol.

This module is deliberately a protocol seam.  It validates structure,
repository-relative paths, hashes, budgets, and progress evidence.  It does
not select a worker, route a task, decide semantic acceptance, or perform a
retry.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any


CONTRACT_VERSION = "internal-subagent-contract/v1"
MAX_ATTEMPTS = 2
MAX_CONTEXT_REFILLS = 1
MAX_CORRECTIVE_RETRIES = 1

BRIEF_FIELDS = frozenset(
    {
        "schema_version",
        "delegation_id",
        "mode",
        "objective",
        "value_gate",
        "evidence",
        "constraints",
        "write_scope",
        "expected_output",
        "acceptance",
        "validation",
        "budgets",
        "result_path",
        "cache",
    }
)
RESULT_FIELDS = frozenset(
    {
        "schema_version",
        "delegation_id",
        "brief_sha256",
        "status",
        "value_delivered",
        "summary",
        "artifacts",
        "evidence",
        "non_blocking_findings",
        "remaining",
        "progress_signature",
        "retry",
        "budgets_used",
    }
)
DETERMINISTIC_RESULT_FIELDS = frozenset(
    {"brief_sha256", "progress_signature", "budgets_used"}
)
SEMANTIC_RESULT_FIELDS = RESULT_FIELDS - DETERMINISTIC_RESULT_FIELDS
LIFECYCLE_RECORD_FIELDS = frozenset(
    {
        "schema_version",
        "delegation_id",
        "brief_sha256",
        "lifecycle",
        "terminal",
        "worker_result",
        "verification_receipt",
    }
)
LIFECYCLE_FIELDS = frozenset(
    {"event", "source", "reason", "evidence_ref"}
)
TERMINAL_FIELDS = frozenset({"state", "output"})

MODES = frozenset({"read", "write", "plan"})
STATUSES = frozenset(
    {"completed", "partial", "blocked", "stalled", "invalid_input", "failed"}
)
LIFECYCLE_EVENTS = frozenset(
    {"timeout", "interrupted", "unavailable", "no_terminal_result"}
)
LIFECYCLE_TERMINAL_STATES = frozenset({"stalled", "unavailable"})
OUTPUT_KINDS = frozenset({"artifact", "analysis", "patch", "validation"})
OUTPUT_FORMATS = frozenset({"json", "markdown", "patch", "text"})
VALIDATION_OWNERS = frozenset({"worker", "caller"})
EVIDENCE_OUTCOMES = frozenset({"pass", "fail", "not_run"})
ATTESTATION_NAMES = (
    "brief_binding",
    "artifact_integrity",
    "declared_scope",
    "execution_confinement",
    "validation_execution",
    "budget_accounting",
    "result_persistence",
    "caller_acceptance",
)
ATTESTATION_STATES = frozenset({"verified", "worker_claim", "unavailable", "failed"})
CALLER_DECISIONS = frozenset({"accepted", "rejected", "not_decided"})
PROMPT_PREFIX_ORDER = (
    "role",
    "protocol",
    "schemas",
    "mode",
    "breakpoint",
    "brief",
    "retry",
)
RECEIPT_FIELDS = frozenset(
    {
        "schema_version",
        "delegation_id",
        "brief_sha256",
        "result_path",
        "raw_worker",
        "attestations",
        "caller_decision",
        "value_verified",
        "final_artifact",
    }
)
FINAL_ARTIFACT_FIELDS = frozenset({"path", "sha256", "semantic_fingerprint"})
RAW_WORKER_FIELDS = frozenset({"sha256", "ref"})
ATTESTATION_FIELDS = frozenset({"state", "source", "evidence_ref"})
CALLER_DECISION_FIELDS = frozenset({"decision", "source", "evidence_ref"})
INLINE_FACT_PREFIX = "fact:"
BUDGET_REF_PREFIX = "adapter:budget_accounting:"
PATH_REF_PREFIX = "path:"
_GLOB_MAGIC = re.compile(r"[*?\[\]{},]")

_DELEGATION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SHA256 = re.compile(r"^(?:sha256:)?[0-9a-fA-F]{64}$")


class ContractError(ValueError):
    """Raised by the assertion helpers when a payload is not valid."""

    def __init__(self, errors: Sequence[str]):
        self.errors = tuple(errors)
        super().__init__("; ".join(self.errors))


@dataclass(frozen=True)
class BindingResult:
    result: dict[str, object]
    receipt: dict[str, object]
    artifact_path: str
    artifact_sha256: str
    semantic_fingerprint: str


def canonical_json(value: Any) -> bytes:
    """Return the compact, key-sorted UTF-8 JSON used by protocol hashes.

    The progress projection contains only JSON strings, booleans, arrays, and
    objects.  Those values are serialized with the RFC 8785-compatible
    compact/key-order rules needed by this protocol without adding a runtime
    dependency.
    """

    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def sha256_bytes(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return f"sha256:{hashlib.sha256(value).hexdigest()}"


def sha256_path(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def compute_semantic_fingerprint(manifest: Mapping[str, object]) -> str:
    """Hash the canonical manifest bytes used for caller acceptance binding."""

    if not isinstance(manifest, Mapping):
        raise ContractError(("manifest must be an object",))
    return sha256_bytes(canonical_json(manifest))


def _record_path_for(result_path: str | Path, record: str) -> str:
    path = Path(result_path)
    if not str(result_path).strip() or not path.name:
        raise ValueError("result_path must name a result file")
    stem = path.name.removesuffix(".result.json")
    return path.with_name(f"{stem}.{record}.json").as_posix()


def receipt_path_for(result_path: str | Path) -> str:
    """Return the deterministic caller-owned receipt sibling for a result path."""

    return _record_path_for(result_path, "receipt")


def lifecycle_path_for(result_path: str | Path) -> str:
    """Return the deterministic caller-owned lifecycle sibling for a result path."""

    return _record_path_for(result_path, "lifecycle")


def _normal_hash(value: object, label: str) -> str | None:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        return None
    return value.removeprefix("sha256:").lower()


def _hash_matches(actual: object, expected: object) -> bool:
    actual_hash = _normal_hash(actual, "actual")
    expected_hash = _normal_hash(expected, "expected")
    return actual_hash is not None and expected_hash is not None and actual_hash == expected_hash


def _is_bool(value: object) -> bool:
    return isinstance(value, bool)


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _non_empty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _one_of(value: object, allowed: Collection[str]) -> bool:
    """Test membership without hashing a list or an object read from JSON."""

    return isinstance(value, str) and value in allowed


def _field_errors(value: object, expected: set[str] | frozenset[str], label: str) -> list[str]:
    if not isinstance(value, Mapping):
        return [f"{label} must be an object"]
    present = set(value)
    errors: list[str] = []
    for field in sorted(set(expected) - present):
        errors.append(f"{label} missing required field: {field}")
    for field in sorted(present - set(expected)):
        errors.append(f"{label} has unknown field: {field}")
    return errors


def validate_payload_schema(
    payload: object, schema: Mapping[str, object], label: str = "payload"
) -> list[str]:
    """Validate exact payload keys and recursively declared Python types."""

    if not isinstance(payload, Mapping):
        return [f"{label} must be an object"]
    if not isinstance(schema, Mapping):
        return ["schema must be an object"]
    errors: list[str] = []
    for field in sorted(set(schema) - set(payload)):
        errors.append(f"{label} missing required field: {field}")
    for field in sorted(set(payload) - set(schema)):
        errors.append(f"{label} has unknown field: {field}")

    def matches(value: object, expected: object, field_label: str) -> bool:
        if isinstance(expected, Mapping):
            nested = validate_payload_schema(value, expected, field_label)
            errors.extend(nested)
            return not nested
        if isinstance(expected, tuple):
            return isinstance(value, expected)
        if isinstance(expected, type):
            return isinstance(value, expected)
        if expected is None:
            return value is None
        raise ValueError(f"unsupported schema declaration for {field_label}")

    for field, expected in schema.items():
        if field in payload and not matches(payload[field], expected, f"{label}.{field}"):
            errors.append(f"{label}.{field} has an invalid type")
    return errors


def _relative_path(value: object, label: str, repo_root: Path) -> list[str]:
    if not isinstance(value, str) or not value.strip():
        return [f"{label} must be a non-empty repository-relative path"]
    if "\\" in value:
        return [f"{label} must use repository-relative POSIX separators"]
    path = Path(value)
    if path.is_absolute() or value.startswith("//"):
        return [f"{label} must be repository-relative"]
    if ".." in path.parts:
        return [f"{label} must not traverse outside the repository"]
    try:
        resolved = (repo_root / path).resolve()
        resolved.relative_to(repo_root.resolve())
    except ValueError:
        return [f"{label} must remain inside the repository"]
    return []


def resolve_evidence_refs(
    brief: Mapping[str, object], *, repo_root: Path | None = None
) -> list[dict[str, str]]:
    """Resolve caller-authorized evidence using the v1 explicit fact/path convention."""

    root = (repo_root or Path.cwd()).resolve()
    evidence = brief.get("evidence")
    if not isinstance(evidence, list):
        raise ContractError(("brief.evidence must be a list",))

    resolved: list[dict[str, str]] = []
    seen_paths: set[str] = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, Mapping) or not isinstance(item.get("ref"), str):
            raise ContractError((f"brief.evidence[{index}].ref must be a non-empty string",))
        ref = item["ref"]
        if not ref.strip():
            raise ContractError((f"brief.evidence[{index}].ref must be a non-empty string",))
        if ref.startswith(INLINE_FACT_PREFIX):
            fact = ref[len(INLINE_FACT_PREFIX) :].strip()
            if not fact:
                raise ContractError((f"brief.evidence[{index}] inline fact must be non-empty",))
            resolved.append({"kind": "fact", "ref": ref, "value": fact})
            continue

        path_ref = ref[len(PATH_REF_PREFIX) :] if ref.startswith(PATH_REF_PREFIX) else ref
        if not path_ref.strip():
            raise ContractError((f"brief.evidence[{index}] path must be non-empty",))
        if _GLOB_MAGIC.search(path_ref):
            raise ContractError((f"brief.evidence[{index}] must not contain an unresolved glob",))
        path_errors = _relative_path(path_ref, f"brief.evidence[{index}].ref", root)
        if path_errors:
            raise ContractError(tuple(path_errors))
        candidate = root / path_ref
        if not candidate.exists():
            raise ContractError((f"brief.evidence[{index}] path does not resolve: {path_ref}",))
        resolved_path = candidate.resolve()
        if resolved_path.as_posix() in seen_paths:
            raise ContractError((f"brief.evidence contains ambiguous duplicate path: {path_ref}",))
        seen_paths.add(resolved_path.as_posix())
        resolved.append({"kind": "path", "ref": ref, "path": resolved_path.as_posix()})
    return resolved


def evidence_path_allowed(candidate: Path | str, resolved_evidence: Sequence[Mapping[str, str]]) -> bool:
    """Return whether a candidate remains inside a caller-authorized evidence path."""

    candidate_path = Path(candidate).resolve()
    for item in resolved_evidence:
        if item.get("kind") != "path" or not isinstance(item.get("path"), str):
            continue
        authorized = Path(item["path"]).resolve()
        if candidate_path == authorized:
            return True
        if authorized.is_dir():
            try:
                candidate_path.relative_to(authorized)
            except ValueError:
                continue
            return True
    return False


def _scope_allows(path: str, scopes: Sequence[str]) -> bool:
    candidate = PurePosixPath(path).parts
    for scope in scopes:
        if not isinstance(scope, str):
            continue
        root = PurePosixPath(scope).parts
        if candidate[: len(root)] == root:
            return True
    return False


def _list_of_strings(value: object, label: str, *, allow_empty: bool = True) -> list[str]:
    if not isinstance(value, list):
        return [f"{label} must be a list"]
    errors = [f"{label} entries must be non-empty strings" for item in value if not _non_empty(item)]
    if not allow_empty and not value:
        errors.append(f"{label} must not be empty")
    return errors


def _unique_ids(items: Sequence[object], label: str) -> list[str]:
    ids: list[str] = []
    errors: list[str] = []
    for index, item in enumerate(items):
        if not isinstance(item, Mapping) or not _non_empty(item.get("id")):
            errors.append(f"{label}[{index}].id must be a non-empty string")
            continue
        item_id = item["id"]
        assert isinstance(item_id, str)
        if item_id in ids:
            errors.append(f"{label} contains duplicate id: {item_id}")
        ids.append(item_id)
    return errors


def validate_value_gate(
    value: object, *, require_plan_admission: bool = False
) -> list[str]:
    expected = {"autonomous", "verifiable", "leverage"}
    if require_plan_admission:
        expected.update({"local_alternative", "off_critical_path"})
    errors = _field_errors(value, expected, "value_gate")
    if errors:
        return errors
    assert isinstance(value, Mapping)
    if not _is_bool(value["autonomous"]) or not value["autonomous"]:
        errors.append("value_gate.autonomous must be true")
    if not _is_bool(value["verifiable"]) or not value["verifiable"]:
        errors.append("value_gate.verifiable must be true")
    if not _non_empty(value["leverage"]):
        errors.append("value_gate.leverage must explain material leverage")
    if require_plan_admission:
        for field in ("local_alternative", "off_critical_path"):
            if not _non_empty(value[field]):
                errors.append(f"value_gate.{field} must be non-empty")
    return errors


def validate_brief(brief: Mapping[str, object], *, repo_root: Path | None = None) -> list[str]:
    """Return structural and scope findings for a DelegationBrief v1."""

    root = (repo_root or Path.cwd()).resolve()
    errors = _field_errors(brief, BRIEF_FIELDS, "brief")
    if errors:
        return errors

    if brief["schema_version"] != 1 or not _is_int(brief["schema_version"]):
        errors.append("brief.schema_version must be integer 1")
    if not isinstance(brief["delegation_id"], str) or not _DELEGATION_ID.fullmatch(brief["delegation_id"]):
        errors.append("brief.delegation_id must be a stable identifier")
    if not _one_of(brief["mode"], MODES):
        errors.append(f"brief.mode must be one of: {', '.join(sorted(MODES))}")
    if not _non_empty(brief["objective"]):
        errors.append("brief.objective must be a non-empty measurable outcome")
    errors.extend(
        validate_value_gate(
            brief["value_gate"], require_plan_admission=brief["mode"] == "plan"
        )
    )

    evidence = brief["evidence"]
    if not isinstance(evidence, list) or not evidence:
        errors.append("brief.evidence must be a non-empty list")
    else:
        for index, item in enumerate(evidence):
            errors.extend(_field_errors(item, {"ref", "purpose"}, f"brief.evidence[{index}]"))
            if isinstance(item, Mapping):
                if not _non_empty(item.get("ref")):
                    errors.append(f"brief.evidence[{index}].ref must be non-empty")
                if not _non_empty(item.get("purpose")):
                    errors.append(f"brief.evidence[{index}].purpose must be non-empty")

    errors.extend(_list_of_strings(brief["constraints"], "brief.constraints"))
    write_scope = brief["write_scope"]
    if not isinstance(write_scope, list):
        errors.append("brief.write_scope must be a list")
        write_scope = []
    for index, path in enumerate(write_scope):
        errors.extend(_relative_path(path, f"brief.write_scope[{index}]", root))
    if brief["mode"] == "read" and write_scope:
        errors.append("brief.write_scope must be empty for read mode")
    if _one_of(brief["mode"], {"write", "plan"}) and not write_scope:
        errors.append("brief.write_scope must not be empty for write and plan modes")

    expected = brief["expected_output"]
    errors.extend(_field_errors(expected, {"kind", "path", "format"}, "brief.expected_output"))
    if isinstance(expected, Mapping):
        if not _one_of(expected.get("kind"), OUTPUT_KINDS):
            errors.append("brief.expected_output.kind is invalid")
        if not _one_of(expected.get("format"), OUTPUT_FORMATS):
            errors.append("brief.expected_output.format is invalid")
        output_path = expected.get("path")
        if output_path is not None:
            errors.extend(_relative_path(output_path, "brief.expected_output.path", root))
            if brief["mode"] == "read":
                errors.append("brief.expected_output.path must be null for read mode")
            if isinstance(output_path, str) and write_scope and not _scope_allows(output_path, write_scope):
                errors.append("brief.expected_output.path is outside write_scope")
        elif brief["mode"] != "read":
            errors.append("brief.expected_output.path is required for write and plan modes")
    elif isinstance(expected, Mapping):
        pass

    acceptance = brief["acceptance"]
    if not isinstance(acceptance, list) or not acceptance:
        errors.append("brief.acceptance must be a non-empty list")
    else:
        for index, item in enumerate(acceptance):
            errors.extend(_field_errors(item, {"id", "observable"}, f"brief.acceptance[{index}]"))
            if isinstance(item, Mapping) and not _non_empty(item.get("observable")):
                errors.append(f"brief.acceptance[{index}].observable must be non-empty")
        errors.extend(_unique_ids(acceptance, "brief.acceptance"))

    validation = brief["validation"]
    if not isinstance(validation, list) or not validation:
        errors.append("brief.validation must be a non-empty list")
    else:
        for index, item in enumerate(validation):
            errors.extend(
                _field_errors(
                    item,
                    {"id", "owner", "command", "pass_signal"},
                    f"brief.validation[{index}]",
                )
            )
            if isinstance(item, Mapping):
                if not _one_of(item.get("owner"), VALIDATION_OWNERS):
                    errors.append(f"brief.validation[{index}].owner must be worker or caller")
                for field in ("id", "command", "pass_signal"):
                    if not _non_empty(item.get(field)):
                        errors.append(f"brief.validation[{index}].{field} must be non-empty")
        errors.extend(_unique_ids(validation, "brief.validation"))

    budgets = brief["budgets"]
    errors.extend(_field_errors(budgets, {"attempts", "context_refills"}, "brief.budgets"))
    if isinstance(budgets, Mapping):
        attempts = budgets.get("attempts")
        refills = budgets.get("context_refills")
        if not _is_int(attempts) or not 1 <= attempts <= MAX_ATTEMPTS:
            errors.append(f"brief.budgets.attempts must be between 1 and {MAX_ATTEMPTS}")
        if not _is_int(refills) or not 0 <= refills <= MAX_CONTEXT_REFILLS:
            errors.append(
                f"brief.budgets.context_refills must be between 0 and {MAX_CONTEXT_REFILLS}"
            )

    result_path = brief["result_path"]
    result_path_errors = _relative_path(result_path, "brief.result_path", root)
    if not result_path_errors and not PurePosixPath(result_path).name:
        result_path_errors.append("brief.result_path must name a file")
    errors.extend(result_path_errors)
    if not result_path_errors:
        records = (
            result_path,
            receipt_path_for(result_path),
            lifecycle_path_for(result_path),
        )
        exposed = [record for record in records if _scope_allows(record, write_scope)]
        if exposed:
            errors.append(
                "brief.result_path and its receipt and lifecycle siblings must remain "
                f"outside write_scope: {', '.join(exposed)}"
            )
    cache = brief["cache"]
    errors.extend(_field_errors(cache, {"prefix_version", "key_class"}, "brief.cache"))
    if isinstance(cache, Mapping):
        if cache.get("prefix_version") != CONTRACT_VERSION:
            errors.append(f"brief.cache.prefix_version must be {CONTRACT_VERSION}")
        if not _non_empty(cache.get("key_class")):
            errors.append("brief.cache.key_class must be non-empty")
    if isinstance(evidence, list) and evidence:
        try:
            resolve_evidence_refs(brief, repo_root=root)
        except ContractError as exc:
            errors.extend(exc.errors)
    return errors


def _evidence_errors(
    evidence: object,
    acceptance_ids: set[str],
    label: str = "result.evidence",
) -> tuple[list[str], bool]:
    if not isinstance(evidence, list):
        return [f"{label} must be a list"], False
    errors: list[str] = []
    acceptance_pass = False
    for index, item in enumerate(evidence):
        if not isinstance(item, Mapping):
            errors.append(f"{label}[{index}] must be an object")
            continue
        keys = set(item)
        accepted_shapes = ({"acceptance_id", "ref", "outcome"}, {"kind", "ref", "outcome"})
        if keys not in accepted_shapes:
            errors.append(f"{label}[{index}] must use one exact evidence shape")
        if not _non_empty(item.get("ref")):
            errors.append(f"{label}[{index}].ref must be non-empty")
        if not _one_of(item.get("outcome"), EVIDENCE_OUTCOMES):
            errors.append(f"{label}[{index}].outcome is invalid")
        if "acceptance_id" in item:
            if not _one_of(item.get("acceptance_id"), acceptance_ids):
                errors.append(f"{label}[{index}].acceptance_id is not declared by the brief")
            if item.get("outcome") == "pass":
                acceptance_pass = True
    return errors, acceptance_pass


def _progress_projection(result: Mapping[str, object]) -> dict[str, object]:
    artifacts: list[dict[str, str]] = []
    for item in result.get("artifacts", []) if isinstance(result.get("artifacts", []), list) else []:
        if isinstance(item, Mapping):
            digest = item.get("sha256")
            artifacts.append(
                {
                    "path": str(item.get("path", "")),
                    "sha256": str(digest).lower(),
                }
            )
    artifacts.sort(key=lambda item: (item["path"], item["sha256"]))

    evidence: list[dict[str, str]] = []
    for item in result.get("evidence", []) if isinstance(result.get("evidence", []), list) else []:
        if not isinstance(item, Mapping):
            continue
        projection = {
            "ref": str(item.get("ref", "")),
            "outcome": str(item.get("outcome", "")),
        }
        if "acceptance_id" in item:
            projection["acceptance_id"] = str(item.get("acceptance_id", ""))
        elif "kind" in item:
            projection["kind"] = str(item.get("kind", ""))
        evidence.append(projection)
    evidence.sort(key=lambda item: canonical_json(item))

    remaining = result.get("remaining", [])
    remaining_values = sorted(str(item) for item in remaining) if isinstance(remaining, list) else []
    retry = result.get("retry", {})
    required_new_input = retry.get("required_new_input") if isinstance(retry, Mapping) else None
    return {
        "status": result.get("status"),
        "artifacts": artifacts,
        "evidence": evidence,
        "remaining": remaining_values,
        "required_new_input": required_new_input,
    }


def compute_progress_signature(result: Mapping[str, object]) -> str:
    """Hash the canonical material-progress projection of a WorkerResult."""

    return sha256_bytes(canonical_json(_progress_projection(result)))


def compare_progress(previous: Mapping[str, object], current: Mapping[str, object]) -> str:
    return "stalled" if _progress_projection(previous) == _progress_projection(current) else "progressed"


def _acceptance_ids(brief: Mapping[str, object]) -> set[str]:
    acceptance = brief.get("acceptance", [])
    return {
        item["id"]
        for item in acceptance
        if isinstance(item, Mapping) and isinstance(item.get("id"), str)
    }


def _acceptance_ids_with(evidence: object, outcome: str) -> set[str]:
    if not isinstance(evidence, list):
        return set()
    return {
        item["acceptance_id"]
        for item in evidence
        if isinstance(item, Mapping)
        and isinstance(item.get("acceptance_id"), str)
        and item.get("outcome") == outcome
    }


def budget_evidence_ref(budgets_used: object) -> str:
    """Return the reference that binds a receipt to the composed budgets."""
    return f"{BUDGET_REF_PREFIX}{sha256_bytes(canonical_json(budgets_used))}"


def _brief_bytes_errors(
    brief: Mapping[str, object], brief_bytes: bytes | None
) -> list[str]:
    if brief_bytes is None:
        return []
    try:
        matches = json.loads(brief_bytes) == dict(brief)
    except ValueError:
        matches = False
    return [] if matches else ["brief bytes do not match the brief"]


def _payload_binding_errors(
    result: Mapping[str, object], raw_worker_bytes: bytes
) -> list[str]:
    """Compare the worker-owned result fields with the raw worker payload."""

    try:
        payload = json.loads(raw_worker_bytes)
    except ValueError:
        return ["raw worker payload is not valid JSON"]
    if not isinstance(payload, dict):
        return ["raw worker payload must be one JSON object"]

    def claim(source: Mapping[str, object], field: str) -> object:
        value = source.get(field)
        if field != "artifacts" or not isinstance(value, list):
            return value
        # The adapter adds sha256, and validate_result checks it against the file.
        return [
            {key: item[key] for key in item if key != "sha256"}
            if isinstance(item, Mapping)
            else item
            for item in value
        ]

    return [
        f"result.{field} does not match the raw worker payload"
        for field in sorted(SEMANTIC_RESULT_FIELDS)
        if claim(result, field) != claim(payload, field)
    ]


def validate_result(
    result: Mapping[str, object],
    brief: Mapping[str, object],
    *,
    repo_root: Path | None = None,
    brief_bytes: bytes | None = None,
    result_path: Path | str | None = None,
) -> list[str]:
    """Return binding and invariant findings for a WorkerResult v1."""

    root = (repo_root or Path.cwd()).resolve()
    errors = _field_errors(result, RESULT_FIELDS, "result")
    if errors:
        return errors
    errors.extend(validate_brief(brief, repo_root=root))
    if errors:
        return errors
    errors.extend(_brief_bytes_errors(brief, brief_bytes))

    if result["schema_version"] != 1 or not _is_int(result["schema_version"]):
        errors.append("result.schema_version must be integer 1")
    if result["delegation_id"] != brief.get("delegation_id"):
        errors.append("result.delegation_id must match brief.delegation_id")
    expected_brief_hash = sha256_bytes(brief_bytes) if brief_bytes is not None else sha256_bytes(canonical_json(brief))
    if not _hash_matches(result["brief_sha256"], expected_brief_hash):
        errors.append("result.brief_sha256 does not match the exact brief bytes")
    if not _one_of(result["status"], STATUSES):
        errors.append("result.status is invalid")
    if not _is_bool(result["value_delivered"]):
        errors.append("result.value_delivered must be boolean")
    if not _non_empty(result["summary"]):
        errors.append("result.summary must be non-empty")

    artifacts = result["artifacts"]
    if not isinstance(artifacts, list):
        errors.append("result.artifacts must be a list")
        artifacts = []
    seen_paths: set[str] = set()
    write_scope = brief.get("write_scope", [])
    for index, item in enumerate(artifacts):
        errors.extend(_field_errors(item, {"path", "sha256", "kind"}, f"result.artifacts[{index}]"))
        if not isinstance(item, Mapping):
            continue
        path = item.get("path")
        if isinstance(path, str):
            errors.extend(_relative_path(path, f"result.artifacts[{index}].path", root))
            if path in seen_paths:
                errors.append(f"result.artifacts contains duplicate path: {path}")
            seen_paths.add(path)
            if not isinstance(write_scope, list) or not _scope_allows(path, write_scope):
                errors.append(f"result.artifacts[{index}].path is outside brief.write_scope")
            artifact_path = root / path
            if not artifact_path.is_file():
                errors.append(f"result.artifacts[{index}] is missing: {path}")
            elif not _hash_matches(item.get("sha256"), sha256_path(artifact_path)):
                errors.append(f"result.artifacts[{index}] hash does not match file bytes")
        else:
            errors.append(f"result.artifacts[{index}].path must be a string")
        if not _non_empty(item.get("kind")):
            errors.append(f"result.artifacts[{index}].kind must be non-empty")

    evidence_errors, acceptance_pass = _evidence_errors(
        result["evidence"], _acceptance_ids(brief)
    )
    errors.extend(evidence_errors)
    errors.extend(_list_of_strings(result["non_blocking_findings"], "result.non_blocking_findings"))
    errors.extend(_list_of_strings(result["remaining"], "result.remaining"))
    if result["status"] == "completed":
        passed = _acceptance_ids_with(result["evidence"], "pass")
        for acceptance_id in sorted(_acceptance_ids(brief) - passed):
            errors.append(
                f"completed result needs pass evidence for acceptance {acceptance_id}"
            )
        failed = _acceptance_ids_with(result["evidence"], "fail")
        for acceptance_id in sorted(passed & failed):
            errors.append(
                "completed result has both pass and fail evidence for acceptance "
                f"{acceptance_id}"
            )
        if result["remaining"]:
            errors.append("completed result must have an empty result.remaining")
        expected_output = brief.get("expected_output")
        output_path = (
            expected_output.get("path") if isinstance(expected_output, Mapping) else None
        )
        if isinstance(output_path, str) and not any(
            _scope_allows(path, [output_path]) for path in seen_paths
        ):
            errors.append(
                "completed result must list brief.expected_output.path in "
                f"result.artifacts: {output_path}"
            )
    if result["status"] == "partial" and not result["remaining"]:
        errors.append("partial result must list each gap in result.remaining")

    signature = _normal_hash(result["progress_signature"], "result.progress_signature")
    if signature is None:
        errors.append("result.progress_signature must be a SHA-256 value")
    elif not _hash_matches(result["progress_signature"], compute_progress_signature(result)):
        errors.append("result.progress_signature does not match the canonical progress projection")

    retry = result["retry"]
    errors.extend(_field_errors(retry, {"recommended", "reason", "required_new_input"}, "result.retry"))
    if isinstance(retry, Mapping):
        if not _is_bool(retry.get("recommended")):
            errors.append("result.retry.recommended must be boolean")
        if not _non_empty(retry.get("reason")):
            errors.append("result.retry.reason must be non-empty")
        if retry.get("required_new_input") is not None and not _non_empty(retry.get("required_new_input")):
            errors.append("result.retry.required_new_input must be null or non-empty")
        if retry.get("recommended") and _one_of(
            result["status"], {"completed", "blocked", "stalled", "invalid_input"}
        ):
            errors.append("result.retry cannot reopen a terminal status")
        if retry.get("recommended") and retry.get("required_new_input") is None:
            errors.append("result.retry.recommended needs a concrete required_new_input")
            if result.get("non_blocking_findings"):
                errors.append("Minor or cosmetic non-blocking findings cannot reopen retry")
        if (
            _one_of(result["status"], {"blocked", "invalid_input"})
            and not result["remaining"]
            and retry.get("required_new_input") is None
        ):
            errors.append(
                f"{result['status']} result must name what is missing in "
                "result.remaining or result.retry.required_new_input"
            )

    budgets_used = result["budgets_used"]
    if not isinstance(budgets_used, Mapping):
        errors.append("result.budgets_used must be an object")
    else:
        allowed_budget_fields = {"wall_seconds", "attempts", "context_refills"}
        errors.extend(_field_errors(budgets_used, allowed_budget_fields, "result.budgets_used"))
        attempts = budgets_used.get("attempts")
        refills = budgets_used.get("context_refills")
        brief_budgets = brief.get("budgets", {})
        max_attempts = brief_budgets.get("attempts", MAX_ATTEMPTS) if isinstance(brief_budgets, Mapping) else MAX_ATTEMPTS
        max_refills = brief_budgets.get("context_refills", MAX_CONTEXT_REFILLS) if isinstance(brief_budgets, Mapping) else MAX_CONTEXT_REFILLS
        if not _is_int(attempts) or not 1 <= attempts <= max_attempts:
            errors.append("result.budgets_used.attempts exceeds brief budget")
        if not _is_int(refills) or not 0 <= refills <= min(max_refills, MAX_CONTEXT_REFILLS):
            errors.append("result.budgets_used.context_refills exceeds brief budget")
        if budgets_used.get("wall_seconds") is not None and (
            not _is_int(budgets_used["wall_seconds"]) or budgets_used["wall_seconds"] < 0
        ):
            errors.append("result.budgets_used.wall_seconds must be null or a non-negative integer")

    if result["value_delivered"] and not artifacts and not acceptance_pass:
        errors.append("result.value_delivered requires an artifact or acceptance-bound pass evidence")
    if result["status"] == "blocked" and isinstance(retry, Mapping) and retry.get("recommended"):
        errors.append("blocked results cannot recommend retry")
    if result_path is not None:
        supplied = Path(result_path)
        errors.extend(_relative_path(str(supplied), "result_path", root))
        if str(supplied) != str(brief.get("result_path")):
            errors.append("result_path must match brief.result_path")
    return errors


def validate_lifecycle_record(
    record: Mapping[str, object],
    brief: Mapping[str, object],
    *,
    repo_root: Path | None = None,
    brief_bytes: bytes | None = None,
) -> list[str]:
    """Return binding and invariant findings for a caller-owned lifecycle record."""

    root = (repo_root or Path.cwd()).resolve()
    errors = _field_errors(record, LIFECYCLE_RECORD_FIELDS, "lifecycle_record")
    if errors:
        return errors
    errors.extend(validate_brief(brief, repo_root=root))
    errors.extend(_brief_bytes_errors(brief, brief_bytes))

    if record["schema_version"] != 1 or not _is_int(record["schema_version"]):
        errors.append("lifecycle_record.schema_version must be integer 1")
    if record["delegation_id"] != brief.get("delegation_id"):
        errors.append("lifecycle_record.delegation_id must match brief.delegation_id")
    expected_brief_hash = (
        sha256_bytes(brief_bytes)
        if brief_bytes is not None
        else sha256_bytes(canonical_json(brief))
    )
    if not _hash_matches(record["brief_sha256"], expected_brief_hash):
        errors.append("lifecycle_record.brief_sha256 does not match the exact brief bytes")

    lifecycle = record["lifecycle"]
    errors.extend(_field_errors(lifecycle, LIFECYCLE_FIELDS, "lifecycle_record.lifecycle"))
    if isinstance(lifecycle, Mapping):
        if not _one_of(lifecycle.get("event"), LIFECYCLE_EVENTS):
            errors.append("lifecycle_record.lifecycle.event is invalid")
        if lifecycle.get("source") != "caller":
            errors.append("lifecycle_record.lifecycle.source must be caller")
        if not _non_empty(lifecycle.get("reason")):
            errors.append("lifecycle_record.lifecycle.reason must be non-empty")
        if not _non_empty(lifecycle.get("evidence_ref")):
            errors.append("lifecycle_record.lifecycle.evidence_ref must be non-empty")

    terminal = record["terminal"]
    errors.extend(_field_errors(terminal, TERMINAL_FIELDS, "lifecycle_record.terminal"))
    if isinstance(terminal, Mapping):
        state = terminal.get("state")
        if not _one_of(state, LIFECYCLE_TERMINAL_STATES):
            errors.append("lifecycle_record.terminal.state is invalid")
        if terminal.get("output") is not None:
            errors.append("lifecycle_record.terminal.output must be null")
        if isinstance(lifecycle, Mapping) and _one_of(
            lifecycle.get("event"), LIFECYCLE_EVENTS
        ):
            expected_state = "unavailable" if lifecycle["event"] == "unavailable" else "stalled"
            if state != expected_state:
                errors.append("lifecycle_record.terminal.state does not match event")

    if record["worker_result"] is not None:
        errors.append("lifecycle_record.worker_result must be null")
    if record["verification_receipt"] is not None:
        errors.append("lifecycle_record.verification_receipt must be null")
    return errors


def _receipt_attestation_errors(value: object, label: str) -> list[str]:
    errors = _field_errors(value, ATTESTATION_FIELDS, label)
    if errors:
        return errors
    assert isinstance(value, Mapping)
    if not _one_of(value["state"], ATTESTATION_STATES):
        errors.append(f"{label}.state is invalid")
    if not _non_empty(value["source"]):
        errors.append(f"{label}.source must be non-empty")
    if not _non_empty(value["evidence_ref"]):
        errors.append(f"{label}.evidence_ref must be non-empty")
    return errors


def _attestation_value(attestations: object, name: str, field: str) -> object:
    item = attestations.get(name) if isinstance(attestations, Mapping) else None
    return item.get(field) if isinstance(item, Mapping) else None


def validate_receipt(
    receipt: Mapping[str, object],
    brief: Mapping[str, object],
    result: Mapping[str, object],
    *,
    repo_root: Path | None = None,
    brief_bytes: bytes | None = None,
    raw_worker_bytes: bytes | None = None,
    result_path: Path | str | None = None,
    receipt_path: Path | str | None = None,
    manifest: Mapping[str, object] | None = None,
) -> list[str]:
    """Return caller-owned VerificationReceipt v1 binding and attestation findings."""

    root = (repo_root or Path.cwd()).resolve()
    errors = _field_errors(receipt, RECEIPT_FIELDS, "receipt")
    if errors:
        return errors
    errors.extend(validate_brief(brief, repo_root=root))
    if errors:
        return errors

    bound_result_path = result_path if result_path is not None else brief.get("result_path")
    bound_result_path_text = (
        bound_result_path.as_posix()
        if isinstance(bound_result_path, Path)
        else bound_result_path
    )
    errors.extend(
        validate_result(
            result,
            brief,
            repo_root=root,
            brief_bytes=brief_bytes,
            result_path=bound_result_path,
        )
    )

    if receipt["schema_version"] != 1 or not _is_int(receipt["schema_version"]):
        errors.append("receipt.schema_version must be integer 1")
    if receipt["delegation_id"] != brief.get("delegation_id"):
        errors.append("receipt.delegation_id must match brief.delegation_id")
    if receipt["delegation_id"] != result.get("delegation_id"):
        errors.append("receipt.delegation_id must match result.delegation_id")
    expected_brief_hash = (
        sha256_bytes(brief_bytes)
        if brief_bytes is not None
        else sha256_bytes(canonical_json(brief))
    )
    if not _hash_matches(receipt["brief_sha256"], expected_brief_hash):
        errors.append("receipt.brief_sha256 does not match the exact brief bytes")

    errors.extend(_relative_path(receipt["result_path"], "receipt.result_path", root))
    if receipt["result_path"] != bound_result_path_text:
        errors.append("receipt.result_path must match the bound result_path")
    if receipt["result_path"] != brief.get("result_path"):
        errors.append("receipt.result_path must match brief.result_path")
    if isinstance(receipt["result_path"], str) and isinstance(brief.get("write_scope"), list):
        if _scope_allows(receipt["result_path"], brief["write_scope"]):
            errors.append("receipt.result_path must remain outside brief.write_scope")

    final_artifact = receipt["final_artifact"]
    artifact_attestation = (
        receipt.get("attestations", {}).get("artifact_integrity")
        if isinstance(receipt.get("attestations"), Mapping)
        else None
    )
    invalidated = (
        isinstance(artifact_attestation, Mapping)
        and artifact_attestation.get("state") == "failed"
        and str(artifact_attestation.get("evidence_ref", "")).startswith("invalidation:")
    )
    if final_artifact is None:
        if receipt["value_verified"] and result.get("artifacts"):
            errors.append("receipt.final_artifact is required for verified artifact acceptance")
    else:
        errors.extend(_field_errors(final_artifact, FINAL_ARTIFACT_FIELDS, "receipt.final_artifact"))
        if isinstance(final_artifact, Mapping) and not _field_errors(
            final_artifact, FINAL_ARTIFACT_FIELDS, "receipt.final_artifact"
        ):
            final_path = final_artifact["path"]
            errors.extend(_relative_path(final_path, "receipt.final_artifact.path", root))
            if isinstance(final_path, str):
                artifact_path = root / final_path
                if not artifact_path.is_file():
                    errors.append(f"receipt.final_artifact is missing: {final_path}")
                elif not invalidated and not _hash_matches(
                    final_artifact["sha256"], sha256_path(artifact_path)
                ):
                    errors.append("receipt final artifact hash does not match current bytes")
                result_artifacts = result.get("artifacts", [])
                if isinstance(result_artifacts, list):
                    matching = [
                        item
                        for item in result_artifacts
                        if isinstance(item, Mapping) and item.get("path") == final_path
                    ]
                    if not matching:
                        errors.append("receipt.final_artifact.path is not bound by result.artifacts")
                    elif not _hash_matches(matching[0].get("sha256"), final_artifact["sha256"]):
                        errors.append("receipt.final_artifact hash does not match result artifact")
            if not _hash_matches(
                final_artifact["semantic_fingerprint"],
                final_artifact["semantic_fingerprint"],
            ):
                errors.append("receipt.final_artifact.semantic_fingerprint must be a SHA-256 value")
            if manifest is not None and not _hash_matches(
                final_artifact["semantic_fingerprint"], compute_semantic_fingerprint(manifest)
            ):
                errors.append("receipt.final_artifact semantic fingerprint does not match manifest")

    if receipt_path is not None:
        receipt_path_text = receipt_path.as_posix() if isinstance(receipt_path, Path) else receipt_path
        errors.extend(_relative_path(receipt_path_text, "receipt_path", root))
        if isinstance(receipt["result_path"], str) and receipt_path_text != receipt_path_for(receipt["result_path"]):
            errors.append("receipt_path must be the deterministic result sibling")

    raw_worker = receipt["raw_worker"]
    errors.extend(_field_errors(raw_worker, RAW_WORKER_FIELDS, "receipt.raw_worker"))
    if isinstance(raw_worker, Mapping) and not _field_errors(raw_worker, RAW_WORKER_FIELDS, "receipt.raw_worker"):
        if not _hash_matches(
            raw_worker["sha256"],
            sha256_bytes(raw_worker_bytes) if raw_worker_bytes is not None else raw_worker["sha256"],
        ):
            errors.append("receipt.raw_worker.sha256 does not match raw worker bytes")
        if raw_worker_bytes is not None:
            errors.extend(_payload_binding_errors(result, raw_worker_bytes))
        raw_ref = raw_worker["ref"]
        if raw_ref is not None:
            errors.extend(_relative_path(raw_ref, "receipt.raw_worker.ref", root))

    attestations = receipt["attestations"]
    errors.extend(_field_errors(attestations, set(ATTESTATION_NAMES), "receipt.attestations"))
    if isinstance(attestations, Mapping):
        for name in ATTESTATION_NAMES:
            if name in attestations:
                errors.extend(_receipt_attestation_errors(attestations[name], f"receipt.attestations.{name}"))
        budget_ref = _attestation_value(attestations, "budget_accounting", "evidence_ref")
        if (
            isinstance(budget_ref, str)
            and budget_ref.startswith(BUDGET_REF_PREFIX)
            and budget_ref != budget_evidence_ref(result.get("budgets_used"))
        ):
            errors.append("result.budgets_used does not match the composed receipt")

    caller_decision = receipt["caller_decision"]
    errors.extend(_field_errors(caller_decision, CALLER_DECISION_FIELDS, "receipt.caller_decision"))
    if isinstance(caller_decision, Mapping) and not _field_errors(
        caller_decision, CALLER_DECISION_FIELDS, "receipt.caller_decision"
    ):
        if not _one_of(caller_decision["decision"], CALLER_DECISIONS):
            errors.append("receipt.caller_decision.decision is invalid")
        if not _non_empty(caller_decision["source"]):
            errors.append("receipt.caller_decision.source must be non-empty")
        if not _non_empty(caller_decision["evidence_ref"]):
            errors.append("receipt.caller_decision.evidence_ref must be non-empty")
        if caller_decision["decision"] == "accepted" and (
            _attestation_value(attestations, "caller_acceptance", "state") != "verified"
            or _attestation_value(attestations, "caller_acceptance", "source") != "caller"
        ):
            errors.append(
                "receipt.caller_decision accepted requires the caller_acceptance "
                "attestation to be verified with source caller"
            )

    if not _is_bool(receipt["value_verified"]):
        errors.append("receipt.value_verified must be boolean")
    elif receipt["value_verified"]:
        if not isinstance(caller_decision, Mapping) or caller_decision.get("decision") != "accepted":
            errors.append("receipt.value_verified requires caller_decision.accepted")
        if not isinstance(attestations, Mapping) or any(
            attestations.get(name, {}).get("state") != "verified"
            for name in ATTESTATION_NAMES
            if isinstance(attestations.get(name), Mapping)
        ):
            errors.append("receipt.value_verified requires every attestation to be verified")
    return errors


def bind_final_artifact(
    result: Mapping[str, object],
    receipt: Mapping[str, object],
    artifact_path: Path | str,
    manifest: Mapping[str, object],
    *,
    repo_root: Path | None = None,
) -> BindingResult:
    """Bind caller verification to the current final artifact bytes and manifest."""

    root = (repo_root or Path.cwd()).resolve()
    candidate = Path(artifact_path)
    resolved = (candidate if candidate.is_absolute() else root / candidate).resolve()
    try:
        relative = resolved.relative_to(root).as_posix()
    except ValueError as exc:
        raise ContractError(("final artifact must remain inside repo_root",)) from exc
    if not resolved.is_file():
        raise ContractError((f"final artifact is missing: {relative}",))

    artifacts = result.get("artifacts")
    if not isinstance(artifacts, list):
        raise ContractError(("result.artifacts must be a list",))
    matching = []
    for item in artifacts:
        if not isinstance(item, Mapping) or not isinstance(item.get("path"), str):
            continue
        item_path = (root / item["path"]).resolve()
        if item_path == resolved:
            matching.append(item)
    if len(matching) != 1:
        raise ContractError(("final artifact must match exactly one result artifact",))
    digest = sha256_path(resolved)
    if not _hash_matches(matching[0].get("sha256"), digest):
        raise ContractError(("final artifact bytes do not match result artifact hash",))

    fingerprint = compute_semantic_fingerprint(manifest)
    bound_receipt = copy.deepcopy(dict(receipt))
    bound_receipt["final_artifact"] = {
        "path": relative,
        "sha256": digest,
        "semantic_fingerprint": fingerprint,
    }
    return BindingResult(
        result=copy.deepcopy(dict(result)),
        receipt=bound_receipt,
        artifact_path=relative,
        artifact_sha256=digest,
        semantic_fingerprint=fingerprint,
    )


def invalidate_attestation(receipt: Mapping[str, object], reason: str) -> dict[str, object]:
    """Mark a prior artifact attestation unusable after a material edit."""

    if not _non_empty(reason):
        raise ValueError("invalidation reason must be non-empty")
    invalidated = copy.deepcopy(dict(receipt))
    attestations = invalidated.setdefault("attestations", {})
    if not isinstance(attestations, dict):
        raise ValueError("receipt.attestations must be an object")
    attestations["artifact_integrity"] = {
        "state": "failed",
        "source": "caller",
        "evidence_ref": f"invalidation:{reason.strip()}",
    }
    invalidated["value_verified"] = False
    decision = invalidated.get("caller_decision")
    if isinstance(decision, dict):
        decision["decision"] = "rejected"
        decision["source"] = "caller"
        decision["evidence_ref"] = f"invalidation:{reason.strip()}"
    return invalidated


def primary_owner_decision(provenance_adds_value: bool) -> dict[str, object]:
    """Choose the primary-owner path when delegation would add no provenance."""

    if provenance_adds_value:
        return {
            "owner": "caller",
            "delegated": True,
            "worker_chain": "caller-selected",
            "reason": "Delegation adds provenance value",
        }
    return {
        "owner": "primary",
        "delegated": False,
        "worker_chain": None,
        "reason": "Primary owner retains the work because delegation adds no provenance value",
    }


def retry_eligible(
    previous_brief: Mapping[str, object],
    next_brief: Mapping[str, object],
    previous_result: Mapping[str, object],
    next_result: Mapping[str, object],
) -> bool:
    """Check one caller-requested corrective transition without performing it."""

    if previous_result.get("status") in {"completed", "blocked", "stalled", "invalid_input"}:
        return False
    if previous_result.get("budgets_used", {}).get("attempts", 1) >= MAX_ATTEMPTS:
        return False
    if canonical_json(previous_brief) == canonical_json(next_brief):
        return False
    return compare_progress(previous_result, next_result) == "progressed"


def validate_prompt_order(labels: Sequence[str]) -> list[str]:
    """Validate the stable-before-dynamic prompt section order."""

    errors: list[str] = []
    if not isinstance(labels, Sequence) or isinstance(labels, (str, bytes)):
        return ["prompt sections must be a sequence"]
    unknown = [label for label in labels if label not in PROMPT_PREFIX_ORDER]
    if unknown:
        errors.append(f"unknown prompt sections: {', '.join(map(str, unknown))}")
    duplicates = {label for label in labels if labels.count(label) > 1}
    if duplicates:
        errors.append(f"prompt sections duplicated: {', '.join(sorted(duplicates))}")
    positions = [PROMPT_PREFIX_ORDER.index(label) for label in labels if label in PROMPT_PREFIX_ORDER]
    if positions != sorted(positions):
        errors.append("prompt sections must keep stable protocol content before dynamic brief/retry data")
    required = {"role", "protocol", "schemas", "mode", "brief"}
    missing = required - set(labels)
    if missing:
        errors.append(f"prompt sections missing required entries: {', '.join(sorted(missing))}")
    if "retry" in labels and "brief" in labels and labels.index("retry") < labels.index("brief"):
        errors.append("retry evidence must follow the dynamic brief")
    return errors


def _load_json(path: Path) -> object:
    def reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicates)


def _load_object(path: Path) -> dict[str, object]:
    try:
        value = _load_json(path)
        # Reject NaN and lone surrogates here: no protocol hash can encode them.
        canonical_json(value)
    except OSError as exc:
        raise ContractError((f"{path}: cannot read file: {exc.strerror}",)) from exc
    except ValueError as exc:
        raise ContractError((f"{path}: invalid JSON: {exc}",)) from exc
    if not isinstance(value, dict):
        raise ContractError((f"{path}: must contain one JSON object",))
    return value


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate internal-subagent-contract v1 payloads.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    brief = subparsers.add_parser("brief", help="Validate a DelegationBrief JSON file.")
    brief.add_argument("path", type=Path)
    brief.add_argument("--repo-root", type=Path, default=Path.cwd())
    result = subparsers.add_parser("result", help="Validate a WorkerResult JSON file against a brief.")
    result.add_argument("path", type=Path)
    result.add_argument("brief", type=Path)
    result.add_argument("--repo-root", type=Path, default=Path.cwd())
    worker = subparsers.add_parser(
        "worker-payload",
        help="Check that a raw worker semantic payload composes into a valid WorkerResult.",
    )
    worker.add_argument("path", type=Path)
    worker.add_argument("brief", type=Path)
    worker.add_argument("--repo-root", type=Path, default=Path.cwd())
    compose = subparsers.add_parser(
        "compose",
        help="Compose and persist the WorkerResult and VerificationReceipt.",
    )
    compose.add_argument("path", type=Path)
    compose.add_argument("brief", type=Path)
    compose.add_argument("--observed-command", help="Validation command the caller ran.")
    compose.add_argument("--observed-outcome", choices=("pass", "fail"))
    compose.add_argument("--observed-ref", help="Where the observed output is recorded.")
    compose.add_argument("--repo-root", type=Path, default=Path.cwd())
    receipt = subparsers.add_parser(
        "receipt",
        help="Validate a VerificationReceipt against its result, payload, and brief.",
    )
    receipt.add_argument("path", type=Path)
    receipt.add_argument("result", type=Path)
    receipt.add_argument("payload", type=Path)
    receipt.add_argument("brief", type=Path)
    receipt.add_argument("--repo-root", type=Path, default=Path.cwd())
    lifecycle = subparsers.add_parser(
        "lifecycle", help="Persist a LifecycleRecord when no worker payload exists."
    )
    lifecycle.add_argument("brief", type=Path)
    lifecycle.add_argument("--event", choices=sorted(LIFECYCLE_EVENTS), required=True)
    lifecycle.add_argument("--reason", required=True)
    lifecycle.add_argument("--evidence-ref")
    lifecycle.add_argument("--repo-root", type=Path, default=Path.cwd())
    progress = subparsers.add_parser("progress-signature", help="Print a result progress signature.")
    progress.add_argument("path", type=Path)
    return parser


def _run(args: argparse.Namespace, adapter: Any) -> list[str]:
    """Run one command, print its output, and return validation errors."""

    if args.command == "progress-signature":
        print(compute_progress_signature(_load_object(args.path)))
        return []

    root = args.repo_root
    if args.command == "brief":
        errors = validate_brief(_load_object(args.path), repo_root=root)
    elif args.command == "lifecycle":
        brief = _load_object(args.brief)
        brief_bytes = args.brief.read_bytes()
        record = adapter.compose_lifecycle_record(
            brief,
            repo_root=root,
            brief_bytes=brief_bytes,
            event=args.event,
            reason=args.reason,
            evidence_ref=args.evidence_ref,
        )
        print(
            adapter.persist_lifecycle_record(
                record, brief, repo_root=root, brief_bytes=brief_bytes
            )
        )
        return []
    elif args.command == "receipt":
        _load_object(args.payload)
        errors = validate_receipt(
            _load_object(args.path),
            _load_object(args.brief),
            _load_object(args.result),
            repo_root=root,
            brief_bytes=args.brief.read_bytes(),
            raw_worker_bytes=args.payload.read_bytes(),
        )
    elif args.command == "result":
        errors = validate_result(
            _load_object(args.path),
            _load_object(args.brief),
            repo_root=root,
            brief_bytes=args.brief.read_bytes(),
        )
    else:
        payload = _load_object(args.path)
        brief = _load_object(args.brief)
        observation = None
        if args.command == "compose" and args.observed_outcome is not None:
            observation = adapter.RuntimeObservation(
                validation_observed=True,
                command=args.observed_command,
                outcome=args.observed_outcome,
                evidence_ref=args.observed_ref,
            )
        result, receipt = adapter.compose_handoff(
            payload,
            brief,
            repo_root=root,
            brief_bytes=args.brief.read_bytes(),
            raw_worker_bytes=args.path.read_bytes(),
            observation=observation,
        )
        if args.command == "compose":
            for path in adapter.persist_handoff(result, receipt, brief, repo_root=root):
                print(path)
            return []
        errors = []
    if not errors:
        print("valid")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    # Lazy import: runtime_evidence imports this module.
    import runtime_evidence as adapter

    try:
        errors = _run(_parser().parse_args(argv), adapter)
    except (ContractError, adapter.AdapterError) as exc:
        errors = list(exc.errors)
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
