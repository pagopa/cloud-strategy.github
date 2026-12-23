#!/usr/bin/env python3
"""Validate a skill eval run record against its eval pack. Standard library only."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

RUN_SCHEMA = "skill-eval-run/v1"
RUN_FIELDS = frozenset(
    {"schema", "skill", "date", "host", "model", "configuration", "case_results"}
)
RESULT_FIELDS = frozenset({"case_id", "status", "assertions"})
VERDICT_FIELDS = frozenset({"id", "passed", "evidence"})
ROLES = frozenset({"frontier", "economy"})
CONFIGURATIONS = frozenset({"with-skill", "baseline-none", "baseline-previous"})
RUN_STATUSES = frozenset({"executed", "passed", "failed", "blocked"})
TRANSCRIPT_STATUSES = frozenset({"executed", "passed", "failed"})
UNBACKED = "eval-run-unbacked-result"
MISMATCH = "eval-run-assertion-mismatch"


class DuplicateJSONKey(ValueError):
    """Raised when a JSON object repeats a key."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKey(key)
        result[key] = value
    return result


def parse_json(text: str) -> Any:
    return json.loads(text, object_pairs_hook=_unique_object)


def load_json(path: Path) -> Any:
    return parse_json(path.read_text(encoding="utf-8"))


def _has_fields(
    value: Any, required: frozenset[str], optional: frozenset[str] = frozenset()
) -> bool:
    return (
        isinstance(value, dict)
        and required <= value.keys()
        and value.keys() <= required | optional
    )


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _one_of(value: Any, allowed: Any) -> bool:
    return isinstance(value, str) and value in allowed


def _iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _finding(code: str, message: str) -> dict[str, str]:
    return {"code": code, "message": message, "severity": "blocking"}


def check_run_record(record_path: Path, pack: dict[str, Any]) -> list[dict[str, str]]:
    """Return findings for a record; an empty list means the record is valid."""
    try:
        record = load_json(Path(record_path))
    except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJSONKey) as exc:
        return [_finding(UNBACKED, f"Run record is not valid strict JSON: {exc}")]
    if (
        not _has_fields(record, RUN_FIELDS, frozenset({"role"}))
        or record["schema"] != RUN_SCHEMA
        or record["skill"] != pack.get("skill")
        or not _iso_date(record["date"])
        or not _text(record["host"])
        or not _text(record["model"])
        or ("role" in record and not _one_of(record["role"], ROLES))
        or not _one_of(record["configuration"], CONFIGURATIONS)
        or not isinstance(record["case_results"], list)
    ):
        return [_finding(UNBACKED, "Run record metadata or fields are invalid.")]

    cases = {
        case["id"]: case
        for case in pack.get("cases", [])
        if isinstance(case, dict) and isinstance(case.get("id"), str)
    }
    findings: list[dict[str, str]] = []
    seen: set[str] = set()
    for result in record["case_results"]:
        if not _has_fields(result, RESULT_FIELDS, frozenset({"transcript_ref"})):
            findings.append(_finding(UNBACKED, "Run case result fields are invalid."))
            continue
        case_id, status = result["case_id"], result["status"]
        if not _one_of(case_id, cases) or not _one_of(status, RUN_STATUSES):
            findings.append(
                _finding(UNBACKED, f"Result is not backed by a pack case: {case_id!r}")
            )
            continue
        if case_id in seen:
            findings.append(_finding(UNBACKED, f"Duplicate run result for {case_id}."))
            continue
        seen.add(case_id)
        findings.extend(_check_result(result, cases[case_id]))
    return findings


def _check_result(result: dict[str, Any], case: dict[str, Any]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    case_id, status, verdicts = result["case_id"], result["status"], result["assertions"]
    if status in TRANSCRIPT_STATUSES and not _text(result.get("transcript_ref")):
        findings.append(
            _finding(UNBACKED, f"{status} result for {case_id} has no transcript.")
        )
    if not isinstance(verdicts, list) or not all(
        _has_fields(item, VERDICT_FIELDS)
        and isinstance(item["id"], str)
        and isinstance(item["passed"], bool)
        and isinstance(item["evidence"], str)
        for item in verdicts
    ):
        return [
            *findings,
            _finding(MISMATCH, f"Run assertions for {case_id} are malformed."),
        ]
    critical = {
        item["id"]: item.get("critical") is True
        for item in case.get("assertions", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    ids = [item["id"] for item in verdicts]
    if len(ids) != len(set(ids)) or set(ids) != set(critical):
        return [
            *findings,
            _finding(MISMATCH, f"Run assertions do not match case {case_id}."),
        ]
    if status == "passed" and not all(
        item["passed"] and _text(item["evidence"]) for item in verdicts
    ):
        findings.append(
            _finding(UNBACKED, f"Passed result for {case_id} lacks passing evidence.")
        )
    if status == "executed" and any(
        critical[item["id"]] and not item["passed"] for item in verdicts
    ):
        findings.append(
            _finding(UNBACKED, f"Failed critical assertion needs failed: {case_id}.")
        )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, nargs="+")
    parser.add_argument("--pack", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        pack = load_json(args.pack)
    except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJSONKey) as exc:
        print(f"error: cannot read pack: {exc}", file=sys.stderr)
        return 2
    findings = [
        f"{path}: {item['code']}: {item['message']}"
        for path in args.record
        for item in check_run_record(path, pack)
    ]
    print("\n".join(findings) if findings else "OK: run records are valid.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
