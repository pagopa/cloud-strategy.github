#!/usr/bin/env python3

import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Iterable, Optional

LLM_WARNING = (
    "WARNING: Running Graphify on Markdown notes sends note text to a language "
    "model. Review the effective file list below before running Graphify manually. "
    "Never use Obsidian export."
)

BASELINE_EXCLUSIONS = ("generated/", "archive/", "graphify-out/", "tmp/")
FORBIDDEN_FOLDERS = {
    "generated",
    "archive",
    "graphify-out",
    "tmp",
    "data",
    ".obsidian",
}
CONFIDENTIAL_FOLDERS = {"confidential", "private", "secrets"}
RAW_DATA_SUFFIXES = {
    ".csv",
    ".toml",
    ".xlsx",
    ".xls",
    ".parquet",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".tsv",
}


class IgnoreRule:
    def __init__(
        self,
        pattern: str,
        base_dir: Path,
        source: Path,
        line_number: int,
        negated: bool,
    ):
        self.pattern = pattern
        self.base_dir = base_dir.resolve()
        self.source = source.resolve()
        self.line_number = line_number
        self.negated = negated
        self.original = pattern

        stripped = pattern
        self.directory_only = stripped.endswith("/")
        if self.directory_only:
            stripped = stripped[:-1]

        self.anchored = stripped.startswith("/")
        if self.anchored:
            stripped = stripped[1:]
        elif "/" in stripped:
            self.anchored = True

        self.regex = re.compile("^" + glob_regex(stripped) + "$")

    def match(self, file_path: Path) -> bool:
        try:
            rel = file_path.resolve().relative_to(self.base_dir).as_posix()
        except (ValueError, RuntimeError):
            return False

        if rel in ("", "."):
            return False

        if self.anchored:
            if self.directory_only:
                if self.regex.fullmatch(rel):
                    return True
                parts = rel.split("/")
                if len(parts) > 1:
                    for length in range(1, len(parts)):
                        ancestor = "/".join(parts[:length])
                        if self.regex.fullmatch(ancestor):
                            return True
                return False
            return bool(self.regex.fullmatch(rel))

        if "/" not in self.original.strip("/"):
            parts = rel.split("/")
            if self.directory_only:
                for part in parts[:-1]:
                    if self.regex.fullmatch(part):
                        return True
            else:
                if self.regex.fullmatch(parts[-1]):
                    return True
                for part in parts[:-1]:
                    if self.regex.fullmatch(part):
                        return True
            return False

        return bool(self.regex.fullmatch(rel))

    def debug_label(self) -> str:
        return (
            f"rule={self.original!r} negation={str(self.negated).lower()} "
            f"source={self.source}:{self.line_number}"
        )


def glob_regex(pattern: str) -> str:
    result: list[str] = []
    index = 0
    while index < len(pattern):
        char = pattern[index]
        if char == "*":
            if index + 1 < len(pattern) and pattern[index + 1] == "*":
                if index + 2 < len(pattern) and pattern[index + 2] == "/":
                    result.append("(?:[^/]+/)*")
                    index += 3
                else:
                    result.append(".*")
                    index += 2
            else:
                result.append("[^/]*")
                index += 1
        elif char == "?":
            result.append("[^/]")
            index += 1
        elif char == "[":
            end = pattern.find("]", index + 1)
            if end != -1:
                content = pattern[index + 1:end]
                result.append("[" + content.replace("\\", "\\\\") + "]")
                index = end + 1
            else:
                result.append("\\[")
                index += 1
        else:
            result.append(re.escape(char))
            index += 1
    return "".join(result)


def parse_ignore_file(path: Path, base_dir: Optional[Path] = None) -> list[IgnoreRule]:
    if base_dir is None:
        base_dir = path.parent
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []

    rules: list[IgnoreRule] = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        negated = line.startswith("!")
        if negated:
            line = line[1:].strip()
            if not line:
                continue
        rules.append(IgnoreRule(line, base_dir, path, line_number, negated))
    return rules


def is_unreadable(path: Path) -> bool:
    if not path.is_file():
        return True
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
        if mode & 0o444 == 0:
            return True
        path.read_text(encoding="utf-8")
        return False
    except (OSError, UnicodeDecodeError):
        return True


def nearest_vault_root(target: Path) -> Optional[Path]:
    current = target if target.is_dir() else target.parent
    for candidate in (current, *current.parents):
        if (candidate / "domains").is_dir():
            return candidate
        if (candidate / ".git").exists():
            return candidate
        if (candidate / "AGENTS.md").is_file():
            return candidate
    return None


def classify_work_unit(target: Path, vault_root: Optional[Path]):
    if not target.is_dir():
        return "invalid"

    if vault_root is None:
        return "invalid"

    try:
        rel = target.resolve().relative_to(vault_root.resolve())
    except ValueError:
        return "invalid"

    if rel == Path(".") or target.resolve() == vault_root.resolve():
        return "invalid"

    parts = rel.parts
    if len(parts) == 2 and parts[0] == "domains":
        if (target / "projects").is_dir():
            return "invalid"
        return "domain-work-unit"

    if len(parts) == 4 and parts[0] == "domains" and parts[2] == "projects":
        return "project"

    return "invalid"


def work_unit_payload_path(target: Path, vault_root: Optional[Path]) -> str:
    if vault_root is not None:
        try:
            rel = target.resolve().relative_to(vault_root.resolve())
            return "." if rel == Path(".") else rel.as_posix()
        except ValueError:
            pass
    return str(target.resolve())


def dirs_from_ceiling_to_target(ceiling: Path, target: Path) -> list[Path]:
    try:
        target_rel = target.resolve().relative_to(ceiling.resolve())
    except ValueError:
        return []

    dirs: list[Path] = []
    current = ceiling.resolve()
    dirs.append(current)
    for part in target_rel.parts:
        current = current / part
        dirs.append(current)
    return dirs


def nested_dirs_under_work_unit(work_unit: Path) -> list[Path]:
    dirs: list[Path] = []
    if not work_unit.is_dir():
        return dirs
    for current, dirnames, _filenames in os.walk(work_unit, topdown=True, followlinks=False):
        dirnames[:] = sorted(
            name for name in dirnames
            if name != ".git"
        )
        dirs.append(Path(current))
    return dirs


def load_ignore_rules(
    ceiling: Path,
    work_unit: Path,
    debug: bool,
) -> tuple[list[IgnoreRule], list[tuple[Path, str]], list[str]]:
    rules: list[IgnoreRule] = []
    ignore_loads: list[tuple[Path, str]] = []
    debug_lines: list[str] = []

    dirs: list[Path] = []
    if ceiling.is_dir():
        dirs.extend(dirs_from_ceiling_to_target(ceiling, work_unit))
    if work_unit.is_dir():
        for nested in nested_dirs_under_work_unit(work_unit):
            if nested not in dirs:
                dirs.append(nested)

    dirs = sorted(set(dirs), key=lambda path: (len(path.parts), str(path)))

    for directory in dirs:
        for filename in (".gitignore", ".graphifyignore"):
            path = directory / filename
            if not path.is_file():
                continue
            if is_unreadable(path):
                ignore_loads.append((path, "unreadable"))
                debug_lines.append(f"IGNORE UNREADABLE {path}")
                continue
            ignore_loads.append((path, "loaded"))
            parsed = parse_ignore_file(path, directory)
            rules.extend(parsed)
            debug_lines.append(
                f"IGNORE LOADED outer_to_inner={len(rules) - len(parsed) + 1} "
                f"path={path}"
            )

    return rules, ignore_loads, debug_lines


def evaluate_rules(
    file_path: Path,
    rules: Iterable[IgnoreRule],
) -> tuple[bool, Optional[IgnoreRule], list[IgnoreRule]]:
    included = True
    final_rule: Optional[IgnoreRule] = None
    matches: list[IgnoreRule] = []
    for rule in rules:
        if rule.match(file_path):
            matches.append(rule)
            final_rule = rule
            included = rule.negated
    return included, final_rule, matches


def is_regular_file(path: Path) -> bool:
    try:
        return path.is_file()
    except OSError:
        return False


def scan_work_unit(work_unit: Path, rules: list[IgnoreRule]):
    selected: list[str] = []
    trace: list[tuple[str, str, Optional[IgnoreRule], list[IgnoreRule]]] = []

    if not work_unit.is_dir():
        return selected, trace

    for current, dirnames, filenames in os.walk(
        work_unit,
        topdown=True,
        followlinks=False,
    ):
        dirnames[:] = sorted(name for name in dirnames if name != ".git")
        current_path = Path(current)

        for filename in sorted(filenames):
            path = current_path / filename
            if not is_regular_file(path):
                continue
            try:
                rel = path.resolve().relative_to(work_unit.resolve()).as_posix()
            except ValueError:
                continue

            if filename in {".gitignore", ".graphifyignore"}:
                trace.append((rel, "EXCLUDED", None, []))
                continue

            included, final_rule, matches = evaluate_rules(path, rules)
            status = "INCLUDED" if included else "EXCLUDED"
            trace.append((rel, status, final_rule, matches))
            if included:
                selected.append(rel)

    return sorted(selected), trace


def custom_pattern_match(file_rel: str, pattern: str) -> bool:
    pattern = pattern.strip()
    if not pattern:
        return False

    negated = pattern.startswith("!")
    if negated:
        pattern = pattern[1:]

    directory_only = pattern.endswith("/")
    if directory_only:
        pattern = pattern[:-1]

    pattern = pattern.lstrip("/")
    regex = re.compile("^" + glob_regex(pattern) + "$")

    if "/" not in pattern:
        parts = file_rel.split("/")
        if directory_only:
            return any(bool(regex.match(part)) for part in parts[:-1])
        return bool(regex.match(parts[-1]))

    if directory_only:
        if regex.match(file_rel):
            return True
        return file_rel.startswith(pattern.rstrip("/") + "/")

    return bool(regex.match(file_rel))


def effective_baseline_coverage(
    graphifyignore_path: Path,
    work_unit: Path,
) -> dict[str, bool]:
    coverage: dict[str, bool] = {}
    if not graphifyignore_path.is_file() or is_unreadable(graphifyignore_path):
        return {name: False for name in BASELINE_EXCLUSIONS}

    rules = parse_ignore_file(graphifyignore_path, work_unit)
    for folder in BASELINE_EXCLUSIONS:
        probe = work_unit / folder.rstrip("/") / "preflight-probe"
        included, final_rule, _matches = evaluate_rules(probe, rules)
        coverage[folder] = not included and final_rule is not None
    return coverage


def selected_by_directory(selected_files: Iterable[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for relative in selected_files:
        if "/" in relative:
            directory = relative.rsplit("/", 1)[0]
        else:
            directory = "."
        counts[directory] = counts.get(directory, 0) + 1
    return dict(sorted(counts.items()))


def blocker(code: str, message: str, paths: Iterable[str]) -> dict:
    return {
        "code": code,
        "message": message,
        "paths": sorted(set(paths)),
    }


def warning(code: str, message: str, paths: Iterable[str]) -> dict:
    return {
        "code": code,
        "message": message,
        "paths": sorted(set(paths)),
    }


def nonnegative_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a non-negative integer") from error
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be a non-negative integer")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only Graphify work-unit preflight check",
    )
    parser.add_argument("work_unit", help="path to the target work unit directory")
    parser.add_argument(
        "--vault-root",
        help="vault root; auto-detected when omitted",
    )
    parser.add_argument(
        "--confidential",
        action="append",
        default=[],
        metavar="PATTERN",
        help="repeatable confidential folder/file pattern",
    )
    parser.add_argument(
        "--format",
        choices=("compact", "json", "text"),
        default="compact",
    )
    parser.add_argument(
        "--max-files",
        type=nonnegative_int,
        default=100,
        help="maximum selected files to display",
    )
    parser.add_argument(
        "--list-all",
        action="store_true",
        help="include every effective selected file",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="write diagnostic trace to stderr",
    )
    return parser


def render_text(payload: dict) -> str:
    lines = [
        "GRAPHIFY PREFLIGHT",
        f"STATUS: {payload['status'].upper()}",
        LLM_WARNING,
        f"Work unit: {payload['work_unit']}",
        f"Work-unit kind: {payload['work_unit_kind']}",
        f"Graphify ignore: {payload['graphifyignore_path']} "
        f"(exists: {str(payload['graphifyignore_exists']).lower()})",
        "",
        "BLOCKERS:",
    ]

    if payload["blockers"]:
        for item in payload["blockers"]:
            lines.append(f"- [{item['code']}] {item['message']}")
            if item["paths"]:
                lines.append("  Paths:")
                for path in item["paths"]:
                    lines.append(f"  - {path}")
    else:
        lines.append("- None")

    lines.extend(["", "WARNINGS:"])
    if payload["warnings"]:
        for item in payload["warnings"]:
            lines.append(f"- [{item['code']}] {item['message']}")
            if item["paths"]:
                lines.append("  Paths:")
                for path in item["paths"]:
                    lines.append(f"  - {path}")
    else:
        lines.append("- None")

    lines.extend(
        [
            "",
            (
                f"SELECTED FILES: {payload['shown_selected']} shown "
                f"of {payload['total_selected']} total "
                f"(truncated: {str(payload['truncated']).lower()}):"
            ),
        ]
    )
    if payload["selected_files"]:
        for path in payload["selected_files"]:
            lines.append(f"- {path}")
    else:
        lines.append("- None")

    lines.extend(["", "SELECTED BY DIRECTORY:"])
    if payload["selected_by_dir"]:
        for directory, count in payload["selected_by_dir"].items():
            lines.append(f"- {directory}: {count}")
    else:
        lines.append("- None")

    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    target = Path(args.work_unit).expanduser().resolve()

    if args.vault_root:
        vault_root = Path(args.vault_root).expanduser().resolve()
    else:
        vault_root = nearest_vault_root(target)

    if args.vault_root:
        vcs_ceiling = vault_root
    elif vault_root is not None:
        vcs_ceiling = vault_root
    else:
        vcs_ceiling = target.parent.resolve()

    kind = classify_work_unit(target, vault_root)
    work_unit_rel = work_unit_payload_path(target, vault_root)
    graphifyignore_path = target / ".graphifyignore"
    graphifyignore_exists = graphifyignore_path.is_file()

    blockers: list[dict] = []
    warnings: list[dict] = []

    if kind == "invalid":
        if not target.is_dir():
            invalid_message = "Target does not exist or is not a directory."
        elif vault_root is not None and target.resolve() == vault_root.resolve():
            invalid_message = "The vault or repository root is not a work unit."
        elif vault_root is not None:
            try:
                rel = target.resolve().relative_to(vault_root.resolve())
            except ValueError:
                rel = None
            if rel is not None and len(rel.parts) == 2 and rel.parts[0] == "domains" and (target / "projects").is_dir():
                invalid_message = "A domain containing projects/ is not a work unit."
            else:
                invalid_message = (
                    "Target is not a valid domain work unit or domain project work unit."
                )
        else:
            invalid_message = "Target is outside a detected vault and is not a valid work unit."
        blockers.append(blocker("invalid-work-unit", invalid_message, [str(target)]))
    elif not graphifyignore_path.is_file():
        blockers.append(
            blocker(
                "missing-graphifyignore",
                "The work unit has no .graphifyignore file.",
                [str(graphifyignore_path)],
            )
        )
    elif is_unreadable(graphifyignore_path):
        blockers.append(
            blocker(
                "missing-graphifyignore",
                "The work unit .graphifyignore file is unreadable.",
                [str(graphifyignore_path)],
            )
        )

    selected_files: list[str] = []
    trace: list[tuple[str, str, Optional[IgnoreRule], list[IgnoreRule]]] = []
    ignore_load_lines: list[str] = []

    if kind != "invalid":
        rules, _ignore_loads, ignore_load_lines = load_ignore_rules(
            vcs_ceiling,
            target,
            args.debug,
        )
        selected_files, trace = scan_work_unit(target, rules)

        if graphifyignore_path.is_file() and not is_unreadable(graphifyignore_path):
            coverage = effective_baseline_coverage(graphifyignore_path, target)
            missing = [
                folder
                for folder, covered in coverage.items()
                if not covered
            ]
            if missing:
                blockers.append(
                    blocker(
                        "incomplete-graphifyignore",
                        "The work-unit .graphifyignore does not effectively exclude all baseline folders.",
                        missing,
                    )
                )

        leaked_excluded: list[str] = []
        leaked_confidential: list[str] = []
        leaked_raw: list[str] = []

        for relative in selected_files:
            path_parts = set(Path(relative).parts[:-1])
            if path_parts & FORBIDDEN_FOLDERS:
                leaked_excluded.append(relative)

            if path_parts & CONFIDENTIAL_FOLDERS:
                leaked_confidential.append(relative)

            for pattern in args.confidential:
                if custom_pattern_match(relative, pattern):
                    leaked_confidential.append(relative)
                    break

            if Path(relative).suffix.lower() in RAW_DATA_SUFFIXES:
                leaked_raw.append(relative)

        if leaked_excluded:
            blockers.append(
                blocker(
                    "excluded-folder-leaked",
                    "A generated, archive, graphify-output, temporary, data, or Obsidian file is selected.",
                    leaked_excluded,
                )
            )
        if leaked_confidential:
            blockers.append(
                blocker(
                    "confidential-leaked",
                    "A confidential, private, secrets, or user-pattern-matched file is selected.",
                    leaked_confidential,
                )
            )
        if leaked_raw:
            blockers.append(
                blocker(
                    "raw-data-file-leaked",
                    "A raw data file is selected.",
                    leaked_raw,
                )
            )

        if vault_root is not None:
            md_hidden: list[str] = []
            for relative, status, final_rule, matches in trace:
                if not relative.lower().endswith(".md") or status != "EXCLUDED":
                    continue
                if final_rule is not None:
                    try:
                        final_rule.source.resolve().relative_to(target.resolve())
                        source_is_ancestor = False
                    except ValueError:
                        source_is_ancestor = True
                    if source_is_ancestor:
                        md_hidden.append(relative)
            if md_hidden:
                warnings.append(
                    warning(
                        "ancestor-ignore-hides-files",
                        "An ancestor ignore rule hides regular Markdown files inside the work unit.",
                        md_hidden,
                    )
                )

    total_selected = len(selected_files)
    if args.list_all:
        shown_files = selected_files
    else:
        shown_files = selected_files[: args.max_files]
    shown_selected = len(shown_files)
    truncated = shown_selected < total_selected

    payload = {
        "status": "blocked" if blockers else "ready",
        "llm_warning": LLM_WARNING,
        "work_unit": work_unit_rel,
        "work_unit_kind": kind,
        "graphifyignore_path": str(graphifyignore_path.resolve()),
        "graphifyignore_exists": graphifyignore_exists,
        "blockers": blockers,
        "warnings": warnings,
        "total_selected": total_selected,
        "shown_selected": shown_selected,
        "truncated": truncated,
        "selected_by_dir": selected_by_directory(selected_files),
        "selected_files": shown_files,
    }

    if args.debug:
        print("GRAPHIFY PREFLIGHT DEBUG", file=sys.stderr)
        print(f"detected vault root: {vault_root}", file=sys.stderr)
        print(f"VCS ceiling: {vcs_ceiling}", file=sys.stderr)
        print(
            f"work-unit classification result: kind={kind} "
            f"valid={str(kind != 'invalid').lower()}",
            file=sys.stderr,
        )
        if ignore_load_lines:
            for line in ignore_load_lines:
                print(line, file=sys.stderr)
        else:
            print("IGNORE LOADED: none", file=sys.stderr)
        for relative, status, final_rule, matches in trace:
            if final_rule is None:
                if status == "EXCLUDED":
                    print(
                        f"FILE {status} {relative} rule=METADATA "
                        "source=none negation=false",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"FILE {status} {relative} rule=NONE "
                        "source=none negation=false",
                        file=sys.stderr,
                    )
            else:
                prior = len(matches) > 1
                print(
                    f"FILE {status} {relative} "
                    f"{final_rule.debug_label()} "
                    f"overrides_prior_match={str(prior).lower()}",
                    file=sys.stderr,
                )

    if args.format == "compact":
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    elif args.format == "json":
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(render_text(payload))
    sys.stdout.write("\n")

    return 0 if payload["status"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
