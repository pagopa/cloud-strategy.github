#!/usr/bin/env python3
"""Compare a reworked skill bundle with its frozen baseline. Standard library only.

The check finds lost commands, numbers, links, and skill names. It cannot judge
meaning: the ledger and a second reader cover the rules written as plain prose.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

GROWTH_LIMIT_PERCENT = 20
FRONTMATTER = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n", re.DOTALL)
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)
CODE_SPAN = re.compile(r"(`+)(.+?)\1", re.DOTALL)
URL = re.compile(r"https?://[^\s)>\"'`]+")
SKILL_CALL = re.compile(r"(?<![\w./-])/[a-z][a-z0-9]*(?:-[a-z0-9]+)+")
LINK_TARGET = re.compile(r"\]\(([^)\s]*)[^)]*\)")
LIST_MARKER = re.compile(r"^[ \t]*\d+[.)][ \t]", re.MULTILINE)
HEADING_NUMBER = re.compile(r"^(#{1,6}[ \t]+)\d+[.)][ \t]", re.MULTILINE)
NUMBER = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)*%?(?!\w)")
BINDING = re.compile(
    r"\b(?:must|never|no|do not|don't|cannot|only|always|stop|ask|unless|before|"
    r"require[sd]?|forbid(?:den)?|prohibit(?:ed)?|read-only)\b",
    re.I,
)


def _squash(text: str) -> str:
    return " ".join(text.split())


def literals(text: str) -> set[str]:
    """Return the exact values a rewrite must keep."""
    found: set[str] = set()
    for match in FENCE.finditer(text):
        found |= {_squash(line) for line in match.group(2).splitlines() if line.strip()}
    prose = FENCE.sub("\n", text)
    found |= {_squash(match.group(2)) for match in CODE_SPAN.finditer(prose)}
    prose = CODE_SPAN.sub(" ", prose)
    found |= {url.rstrip(".,;:") for url in URL.findall(prose)}
    prose = URL.sub(" ", prose)
    found |= {link for link in LINK_TARGET.findall(prose) if not link.startswith("#")}
    prose = LINK_TARGET.sub("] ", prose)
    found |= set(SKILL_CALL.findall(prose))
    prose = HEADING_NUMBER.sub(r"\1", LIST_MARKER.sub("", prose))
    return found | set(NUMBER.findall(prose))


def _contains(text: str, literal: str) -> bool:
    text = HEADING_NUMBER.sub(r"\1", LIST_MARKER.sub("", text))
    return re.search(rf"(?<!\w){re.escape(literal)}(?!\w)", _squash(text)) is not None


def _read(bundle: Path) -> tuple[str, str, str]:
    skill = (bundle / "SKILL.md").read_text(encoding="utf-8")
    head = match.group(0) if (match := FRONTMATTER.match(skill)) else ""
    references = "\n".join(
        path.read_text(encoding="utf-8")
        for path in sorted((bundle / "references").rglob("*.md"))
    )
    return head, skill[len(head) :], references


def _case_ids(bundle: Path) -> set[str]:
    path = bundle / "tests/evaluation/evals.json"
    if not path.is_file():
        return set()
    return {case["id"] for case in json.loads(path.read_text("utf-8"))["cases"]}


def check_rework(
    baseline: Path,
    candidate: Path,
    accepted: frozenset[str] = frozenset(),
    growth_case: str | None = None,
) -> dict[str, Any]:
    """Return word counts and findings for a candidate bundle."""
    old_head, old_skill, old_refs = _read(baseline)
    new_head, new_skill, new_refs = _read(candidate)
    findings: list[dict[str, str]] = []

    def add(code: str, blocking: bool, message: str, literal: str = "") -> None:
        severity = "blocking" if blocking else "notice"
        finding = {"code": code, "severity": severity, "message": message}
        findings.append(finding | ({"literal": literal} if literal else {}))

    if old_head != new_head:
        add(
            "rework-frontmatter-changed",
            "frontmatter" not in accepted,
            "Name or description changed; a trigger change needs approval.",
        )

    metadata = "agents/openai.yaml"
    old_meta, new_meta = (
        path.read_bytes() if (path := bundle / metadata).is_file() else b""
        for bundle in (baseline, candidate)
    )
    if old_meta != new_meta:
        add(
            "rework-metadata-changed",
            metadata not in accepted,
            "Invocation policy or interface text changed.",
            metadata,
        )

    new_all = f"{new_skill}\n{new_refs}"
    in_skill = literals(old_skill)
    for literal in sorted(in_skill | literals(old_refs)):
        blocking = literal not in accepted
        if not _contains(new_all, literal):
            message = "Missing from the reworked bundle."
            add("rework-missing-literal", blocking, message, literal)
        elif literal in in_skill and not _contains(new_skill, literal):
            message = "Moved out of SKILL.md; the model may never read it."
            add("rework-moved-to-reference", blocking, message, literal)
    old_all = f"{old_skill}\n{old_refs}"
    for literal in sorted(literals(new_all)):
        if not _contains(old_all, literal):
            add("rework-added-literal", False, "Not in the baseline.", literal)

    for place, old, new in (
        ("SKILL.md", old_skill, new_skill),
        ("the bundle", old_all, new_all),
    ):
        before, after = len(BINDING.findall(old)), len(BINDING.findall(new))
        if after < before:
            message = f"Binding words in {place}: {before} -> {after}; check each rule."
            add("rework-fewer-binding-words", False, message)

    for path in sorted(baseline.rglob("*")):
        relative = path.relative_to(baseline)
        kept = relative.parts[0] not in {"references", "tests"} and path.is_file()
        if kept and "__pycache__" not in relative.parts:
            name = relative.as_posix()
            if not (candidate / relative).exists():
                add("rework-missing-file", name not in accepted, "File removed.", name)

    words = {
        "skill_before": len((old_head + old_skill).split()),
        "skill_after": len((new_head + new_skill).split()),
        "references_before": len(old_refs.split()),
        "references_after": len(new_refs.split()),
    }
    limit = words["skill_before"] * (100 + GROWTH_LIMIT_PERCENT) // 100
    if words["skill_after"] > limit:
        justified = growth_case is not None and growth_case in _case_ids(candidate)
        message = f"SKILL.md has {words['skill_after']} words; the limit is {limit}."
        if growth_case:
            state = "justifies the growth" if justified else "is not in the eval pack"
            message += f" {growth_case} {state}."
        add("rework-word-budget", not justified, message)
    return {"words": words, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument(
        "--accept",
        action="append",
        default=[],
        metavar="LITERAL",
        help="value, file, or the word frontmatter, whose change the report explains",
    )
    parser.add_argument("--growth-case", metavar="CASE_ID")
    parser.add_argument("--format", choices=("text", "compact"), default="text")
    args = parser.parse_args(argv)
    try:
        report = check_rework(
            args.baseline, args.candidate, frozenset(args.accept), args.growth_case
        )
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    blocking = [f for f in report["findings"] if f["severity"] == "blocking"]
    if args.format == "compact":
        print(json.dumps(report, sort_keys=True))
    else:
        words = report["words"]
        print(f"SKILL.md words: {words['skill_before']} -> {words['skill_after']}")
        print(
            f"Reference words: {words['references_before']} -> "
            f"{words['references_after']}"
        )
        for item in report["findings"]:
            literal = f" [{item['literal']}]" if "literal" in item else ""
            print(f"{item['severity']}: {item['code']}:{literal} {item['message']}")
        print("FAILED" if blocking else "OK: no blocking finding.")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
