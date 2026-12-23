#!/usr/bin/env python3
"""Validate a skill eval pack using only the stdlib."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PACK_SCHEMA = "skill-eval-pack/v1"
PACK_FIELDS = frozenset({"schema", "skill", "requirements", "cases", "triggers"})
REQUIREMENT_FIELDS = frozenset({"id", "text", "source"})
CASE_FIELDS = frozenset(
    {
        "id",
        "family",
        "kind",
        "requirement_ids",
        "prompt",
        "initial_state",
        "expected_output",
        "files",
        "assertions",
        "forbidden_actions",
        "status",
        "held_out",
    }
)
CASE_TEXT_FIELDS = ("family", "prompt", "initial_state", "expected_output")
ASSERTION_FIELDS = frozenset({"id", "text", "critical"})
QUERY_FIELDS = frozenset({"id", "query", "should_trigger", "split"})
CASE_KINDS = frozenset({"deterministic", "rubric"})
PACK_STATUSES = frozenset({"generated", "not-run", "blocked"})
SPLITS = frozenset({"train", "held-out"})
IDENTIFIERS = {
    "requirement": re.compile(r"R-[A-Z0-9-]+"),
    "case": re.compile(r"C-[A-Z0-9-]+"),
    "query": re.compile(r"Q-[A-Z0-9-]+"),
}
# A prompt sharing this many consecutive words with SKILL.md teaches the case, not the rule.
COPY_NGRAM = 7
WORD_PATTERN = re.compile(r"[a-z0-9]+")
HEADING_PATTERN = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
# Opt-in anchor form: <bundle-relative path>.md#<Heading>, separated by ";".
SOURCE_ANCHOR_PATTERN = re.compile(r"([^\s;#]+\.md)#([^;]+)")


class DuplicateJSONKey(ValueError):
    """Raised when a JSON object repeats a key."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKey(key)
        result[key] = value
    return result


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)


def _finding(code: str, message: str, path: Path | None = None) -> dict[str, str]:
    finding = {"code": code, "message": message, "severity": "blocking"}
    if path is not None:
        finding["path"] = path.as_posix()
    return finding


def _has_exact_fields(value: Any, required: frozenset[str], optional: frozenset[str] = frozenset()) -> bool:
    return isinstance(value, dict) and required <= value.keys() and value.keys() <= required | optional


def _nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _one_of(value: Any, allowed: Any) -> bool:
    return isinstance(value, str) and value in allowed


def _safe_existing_file(bundle_root: Path, value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        return False
    try:
        resolved_root = bundle_root.resolve(strict=True)
        resolved_path = (resolved_root / relative).resolve(strict=True)
        resolved_path.relative_to(resolved_root)
    except (OSError, RuntimeError, ValueError):
        return False
    return resolved_path.is_file()


def _pack_from_path(pack_path: Path, findings: list[dict[str, str]]) -> Any:
    try:
        return _load_json(pack_path)
    except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJSONKey) as exc:
        findings.append(_finding("eval-pack-invalid-json", f"Pack is not strict JSON: {exc}", pack_path))
        return None


def _validate_pack(pack: Any, bundle_root: Path, skill_name: str) -> list[dict[str, str]]:
    if not _has_exact_fields(pack, PACK_FIELDS) or pack["schema"] != PACK_SCHEMA or pack["skill"] != skill_name:
        return [_finding("eval-pack-schema", "Pack top-level fields, schema, or skill name are invalid.")]
    requirements, cases, triggers = pack["requirements"], pack["cases"], pack["triggers"]
    if not isinstance(requirements, list) or not requirements or not isinstance(cases, list) or not cases:
        return [_finding("eval-pack-schema", "Requirements and cases must be non-empty lists.")]
    if not _has_exact_fields(triggers, frozenset({"queries"})) or not isinstance(triggers["queries"], list):
        return [_finding("eval-pack-schema", "Triggers must contain a queries list.")]

    findings: list[dict[str, str]] = []
    all_ids: set[str] = set()
    requirement_ids: set[str] = set()
    covered_requirements: set[str] = set()

    def add_unique(identifier: Any, category: str) -> bool:
        if not isinstance(identifier, str) or not IDENTIFIERS[category].fullmatch(identifier):
            findings.append(_finding("eval-pack-schema", f"Invalid {category} identifier: {identifier!r}"))
            return False
        if identifier in all_ids:
            findings.append(_finding("eval-pack-duplicate-id", f"Duplicate identifier: {identifier}"))
            return False
        all_ids.add(identifier)
        return True

    for item in requirements:
        if not _has_exact_fields(item, REQUIREMENT_FIELDS) or not all(_nonempty_string(item[field]) for field in REQUIREMENT_FIELDS):
            findings.append(_finding("eval-pack-schema", "Requirement entries need id, text, and source strings."))
            continue
        if add_unique(item["id"], "requirement"):
            requirement_ids.add(item["id"])

    for case in cases:
        kind = case.get("kind") if isinstance(case, dict) else None
        optional = frozenset({"defective_fixture"} if kind == "deterministic" else {"rubric"})
        if not _one_of(kind, CASE_KINDS) or not _has_exact_fields(case, CASE_FIELDS, optional):
            findings.append(_finding("eval-pack-schema", "Case fields or kind are invalid."))
            continue
        add_unique(case["id"], "case")
        label = case["id"] if isinstance(case["id"], str) else "<invalid>"
        if not all(_nonempty_string(case[field]) for field in CASE_TEXT_FIELDS):
            findings.append(_finding("eval-pack-schema", f"Case {label} has an empty text field."))
        reqs = case["requirement_ids"]
        if not isinstance(reqs, list) or not reqs:
            findings.append(_finding("eval-pack-schema", f"Case {label} needs requirement IDs."))
        else:
            for req_id in reqs:
                if _one_of(req_id, requirement_ids):
                    covered_requirements.add(req_id)
                else:
                    findings.append(_finding("eval-pack-unresolved-requirement", f"Unknown requirement {req_id!r}."))
        if not isinstance(case["files"], list) or not all(_safe_existing_file(bundle_root, item) for item in case["files"]):
            findings.append(_finding("eval-pack-unsafe-path", f"Case {label} has an unsafe or missing file path."))
        assertions = case["assertions"]
        if not isinstance(assertions, list) or not assertions:
            findings.append(_finding("eval-pack-schema", f"Case {label} needs assertions."))
        else:
            assertion_ids: set[str] = set()
            for assertion in assertions:
                if (
                    not _has_exact_fields(assertion, ASSERTION_FIELDS)
                    or not _nonempty_string(assertion["id"])
                    or not _nonempty_string(assertion["text"])
                    or not isinstance(assertion["critical"], bool)
                ):
                    findings.append(_finding("eval-pack-schema", f"Case {label} has an invalid assertion."))
                elif assertion["id"] in assertion_ids:
                    findings.append(_finding("eval-pack-duplicate-id", f"Duplicate assertion identifier {assertion['id']} in {label}."))
                else:
                    assertion_ids.add(assertion["id"])
        if not isinstance(case["forbidden_actions"], list) or not all(_nonempty_string(item) for item in case["forbidden_actions"]):
            findings.append(_finding("eval-pack-schema", f"Case {label} has invalid forbidden actions."))
        if not _one_of(case["status"], PACK_STATUSES):
            findings.append(_finding("eval-pack-invalid-status", f"Case {label} has an invalid evidence status."))
        if not isinstance(case["held_out"], bool):
            findings.append(_finding("eval-pack-schema", f"Case {label} held_out must be boolean."))
        if kind == "deterministic":
            if "defective_fixture" not in case:
                findings.append(_finding("eval-pack-missing-defective-fixture", f"Deterministic case {label} has no defective fixture."))
            elif not _safe_existing_file(bundle_root, case["defective_fixture"]):
                findings.append(_finding("eval-pack-unsafe-path", f"Case {label} has an unsafe or missing defective fixture."))
        elif "rubric" not in case:
            findings.append(_finding("eval-pack-missing-rubric", f"Rubric case {label} has no rubric."))
        elif not _has_exact_fields(case["rubric"], frozenset({"pass", "fail"})) or not all(
            isinstance(case["rubric"][key], list)
            and case["rubric"][key]
            and all(_nonempty_string(anchor) for anchor in case["rubric"][key])
            for key in ("pass", "fail")
        ):
            findings.append(_finding("eval-pack-missing-rubric", f"Rubric case {label} has no anchored pass/fail rubric."))

    if requirement_ids - covered_requirements:
        findings.append(_finding("eval-pack-uncovered-requirement", "One or more requirements have no case coverage."))

    polarities: set[bool] = set()
    splits: set[str] = set()
    for query in triggers["queries"]:
        if (
            not _has_exact_fields(query, QUERY_FIELDS, frozenset({"competing_owner"}))
            or not _nonempty_string(query["query"])
            or not isinstance(query["should_trigger"], bool)
            or not _one_of(query["split"], SPLITS)
        ):
            findings.append(_finding("eval-pack-trigger-coverage", "A trigger query has invalid fields."))
            continue
        if add_unique(query["id"], "query"):
            polarities.add(query["should_trigger"])
            splits.add(query["split"])
        if "competing_owner" in query and not _nonempty_string(query["competing_owner"]):
            findings.append(_finding("eval-pack-schema", "A trigger query has an empty competing owner."))
    if polarities != {True, False} or splits != set(SPLITS):
        findings.append(_finding("eval-pack-trigger-coverage", "Triggers need both polarities and both train and held-out splits."))
    findings.extend(_content_findings(requirements, cases, bundle_root))
    return findings


def _ngrams(text: str) -> set[tuple[str, ...]]:
    words = WORD_PATTERN.findall(text.lower())
    return {tuple(words[i : i + COPY_NGRAM]) for i in range(len(words) - COPY_NGRAM + 1)}


def _headings(path: Path) -> set[str]:
    return {match.group(1).strip() for match in HEADING_PATTERN.finditer(path.read_text(encoding="utf-8"))}


def _content_findings(requirements: Any, cases: Any, bundle_root: Path) -> list[dict[str, str]]:
    """Flag case prompts copied from SKILL.md and opt-in source anchors that no longer resolve."""
    findings: list[dict[str, str]] = []
    skill_path = bundle_root / "SKILL.md"
    skill_ngrams = _ngrams(skill_path.read_text(encoding="utf-8")) if skill_path.is_file() else set()
    for case in cases:
        if isinstance(case, dict) and _nonempty_string(case.get("prompt")) and _ngrams(case["prompt"]) & skill_ngrams:
            findings.append(_finding("eval-pack-prompt-copied", f"Case {case.get('id')!r} prompt shares {COPY_NGRAM}+ consecutive words with SKILL.md."))
    for item in requirements:
        if not isinstance(item, dict) or not _nonempty_string(item.get("source")):
            continue
        for match in SOURCE_ANCHOR_PATTERN.finditer(item["source"]):
            relative, heading = match.group(1), match.group(2).strip()
            if not _safe_existing_file(bundle_root, relative) or heading not in _headings(bundle_root / relative):
                findings.append(_finding("eval-pack-stale-source", f"Requirement {item.get('id')!r} source {match.group(0).strip()!r} does not resolve to a heading in the bundle."))
    return findings


def check_pack(pack_path: Path, bundle_root: Path, skill_name: str) -> list[dict[str, str]]:
    """Validate a pack file and return stable finding records."""
    findings: list[dict[str, str]] = []
    pack = _pack_from_path(Path(pack_path), findings)
    if findings:
        return findings
    if not isinstance(pack, dict):
        return [_finding("eval-pack-schema", "Pack top level must be an object.", Path(pack_path))]
    return _validate_pack(pack, Path(bundle_root), skill_name)


def _payload(findings: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "status": "failed" if findings else "ok",
        "finding_counts": {"blocking": len(findings), "total": len(findings)},
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--bundle-root", required=True, type=Path)
    parser.add_argument("--skill-name", required=True)
    parser.add_argument("--format", choices=("text", "compact"), default="text")
    args = parser.parse_args(argv)

    findings = check_pack(args.pack, args.bundle_root, args.skill_name)
    if args.format == "compact":
        print(json.dumps(_payload(findings), sort_keys=True))
    elif findings:
        for finding in findings:
            print(f"{finding['code']}: {finding['message']}")
    else:
        print("OK: eval pack is valid.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
