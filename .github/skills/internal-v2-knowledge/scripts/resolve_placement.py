#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable

LAYOUT_SIGNALS = (
    "internal-v2-knowledge",
    "artifact placement",
    "domains/<domain>/projects/<project>",
    "domains/ layout",
    "domains layout",
)

NEGATION_CUES = (
    "does not",
    "do not",
    "doesn't",
    "don't",
    "not yet",
    "without",
    "never",
    "excluded",
    "disabled",
)

TRACKER_PATTERNS = (
    (re.compile(r"github\s+issues?", re.I), "GitHub Issues"),
    (re.compile(r"\bjira\b", re.I), "Jira"),
    (re.compile(r"\blinear\b", re.I), "Linear"),
    (re.compile(r"docs/agents/issue-tracker\.md", re.I), "docs/agents/issue-tracker.md"),
    (re.compile(r"\b(?:issue[- ]tracker|tracker)\b\s*[:=]", re.I), "explicit tracker override"),
)


class InputError(Exception):
    pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Resolve internal-v2-knowledge artifact placement without writing files."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument(
        "--artifact",
        required=True,
        choices=("spec", "issue", "ticket", "glossary", "adr"),
    )
    parser.add_argument("--slug")
    parser.add_argument("--feature")
    parser.add_argument("--domain")
    parser.add_argument("--project")
    parser.add_argument("--scope", choices=("root", "domain", "project"))
    parser.add_argument("--format", choices=("compact", "json", "text"), default="compact")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--assume-adopted", action="store_true")
    return parser


def validate_path_component(value: str, name: str) -> str:
    if not value:
        raise InputError(f"invalid {name}: value must not be empty")
    if ".." in value or "/" in value or "\\" in value:
        raise InputError(f"invalid {name}: path traversal or separator is not allowed")
    return value


def sanitize_record_slug(value: str, name: str) -> str:
    validate_path_component(value, name)
    slug = value.strip().lower()
    slug = re.sub(r"\s+", "-", slug)
    slug = re.sub(r"[^a-z0-9-]", "-", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug:
        raise InputError(f"invalid {name}: value does not contain a usable slug")
    return slug


def is_adoption_declared(text: str) -> tuple[bool, list[str]]:
    lowered = text.lower()
    matched: list[str] = []
    sentences = re.split(r"[.\n;]+|\b(?:but|however)\b", lowered)
    for sentence in sentences:
        negation_context = False
        clauses = re.split(r",\s*", sentence)
        for clause in clauses:
            negated = negation_context or any(cue in clause for cue in NEGATION_CUES)
            negated = negated or re.search(r"\b(?:not|no)\b", clause) is not None
            if negated:
                negation_context = True
            else:
                positive_adoption = re.search(
                    r"\b(?:adopt(?:s|ed|ion|ing)?|declar(?:e|es|ed))\b",
                    clause,
                )
                if positive_adoption:
                    negation_context = False
            if negated:
                continue
            for signal in LAYOUT_SIGNALS:
                if signal.lower() in clause:
                    matched.append(signal)
            if "domains/" in clause and "projects/" in clause:
                if "domains/<domain>/projects/<project>" not in matched:
                    matched.append("domains/<domain>/projects/<project>")
            if re.search(r"domain(?:s)?(?:-|\\s)and(?:-|\\s)projects|domain-with-projects", clause):
                matched.append("domains-and-projects layout")
    matched = list(dict.fromkeys(matched))
    return bool(matched), matched


def find_tracker_hints(text: str) -> list[str]:
    hints: list[str] = []
    for pattern, label in TRACKER_PATTERNS:
        if pattern.search(text):
            if label not in hints:
                hints.append(label)
    for line in text.splitlines():
        if re.search(r"\b(?:tracker|issue tracker)\b.*(?:github|jira|linear|docs/)", line, re.I):
            stripped = line.strip()
            if stripped and stripped not in hints:
                hints.append(stripped)
    return hints


def discover_layout(repo_root: Path) -> tuple[
    list[str],
    list[str],
    dict[str, list[str]],
    dict[str, bool],
    list[str],
]:
    domains_dir = repo_root / "domains"
    domain_work_units: list[str] = []
    domains_with_projects: list[str] = []
    projects: dict[str, list[str]] = {}
    domain_types: dict[str, bool] = {}
    if not domains_dir.is_dir():
        return domain_work_units, domains_with_projects, projects, domain_types, []

    for domain_dir in sorted((path for path in domains_dir.iterdir() if path.is_dir()), key=lambda p: p.name):
        domain = domain_dir.name
        projects_dir = domain_dir / "projects"
        project_names: list[str] = []
        if projects_dir.is_dir():
            project_names = sorted(
                path.name for path in projects_dir.iterdir() if path.is_dir()
            )
        if project_names:
            domains_with_projects.append(domain)
            domain_types[domain] = True
            for project in project_names:
                projects.setdefault(project, []).append(domain)
        else:
            domain_work_units.append(domain)
            domain_types[domain] = False

    duplicate_project_names = sorted(
        project for project, domain_names in projects.items() if len(set(domain_names)) >= 2
    )
    return domain_work_units, domains_with_projects, projects, domain_types, duplicate_project_names


def compact_json(payload: dict) -> str:
    allowed = (
        "status",
        "destination",
        "scope_kind",
        "owner_evidence",
        "policy_file",
        "warnings",
        "next_action",
    )
    compact = {key: payload[key] for key in allowed if key in payload}
    if "candidates" in payload:
        compact["candidates"] = payload["candidates"]
    return json.dumps(compact, ensure_ascii=False, separators=(",", ":"))


def text_output(payload: dict) -> str:
    status = payload["status"]
    destination = payload.get("destination")
    lines = [f"{status}" + (f"\tdestination={destination}" if destination else "")]
    if payload.get("scope_kind"):
        lines.append(f"scope_kind={payload['scope_kind']}")
    if payload.get("owner_evidence"):
        lines.append(f"owner_evidence={payload['owner_evidence']}")
    if payload.get("candidates"):
        lines.append("candidates=" + ", ".join(payload["candidates"]))
    if payload.get("next_action"):
        lines.append(f"next_action={payload['next_action']}")
    if payload.get("warnings"):
        lines.append("warnings=" + "; ".join(payload["warnings"]))
    return "\n".join(lines)


def adr_number(repo_root: Path, target_dir: Path) -> tuple[str, dict]:
    best_number = 0
    width = 4
    prefix = ""
    pattern = re.compile(r"^(ADR-)?(\d+)-.*\.md$", re.I)
    existing_widths: list[int] = []
    has_adr_prefix = False

    if target_dir.is_dir():
        for path in target_dir.iterdir():
            if not path.is_file():
                continue
            match = pattern.match(path.name)
            if not match:
                continue
            existing_prefix = match.group(1) or ""
            digits = match.group(2)
            number = int(digits)
            existing_widths.append(len(digits))
            best_number = max(best_number, number)
            if existing_prefix:
                has_adr_prefix = True

    if existing_widths:
        width = max(existing_widths)
    prefix = "ADR-" if has_adr_prefix else ""

    if not best_number:
        filename_number = f"{1:0{width}d}"
    else:
        filename_number = f"{best_number + 1:0{width}d}"

    return filename_number, {
        "kind": "adr",
        "prefix": prefix,
        "width": width,
        "number": filename_number,
        "existing_prefix": bool(prefix),
    }


def ticket_number(target_dir: Path) -> tuple[str, dict]:
    best_number = 0
    width = 2
    pattern = re.compile(r"^(\d+)-.*\.md$")

    if target_dir.is_dir():
        for path in target_dir.iterdir():
            if not path.is_file():
                continue
            match = pattern.match(path.name)
            if not match:
                continue
            digits = match.group(1)
            best_number = max(best_number, int(digits))
            if len(digits) >= 2:
                width = max(width, len(digits))

    filename_number = f"{best_number + 1:0{width}d}"
    return filename_number, {
        "kind": "ticket",
        "width": width,
        "number": filename_number,
    }


def result_payload(
    *,
    status: str,
    destination: str | None,
    scope_kind: str,
    owner_evidence: str,
    policy_file: str | None,
    warnings: Iterable[str],
    next_action: str,
    layout_declared: bool,
    explicit_tracker_hints: Iterable[str],
    numbering: dict | None = None,
    candidates: list[str] | None = None,
) -> dict:
    payload = {
        "status": status,
        "destination": destination,
        "scope_kind": scope_kind,
        "owner_evidence": owner_evidence,
        "policy_file": policy_file,
        "warnings": list(warnings),
        "next_action": next_action,
        "layout_declared": layout_declared,
        "explicit_tracker_hints": list(explicit_tracker_hints),
        "numbering": numbering,
    }
    if candidates is not None:
        payload["candidates"] = candidates
    return payload


def resolve(args: argparse.Namespace) -> tuple[dict, list[str]]:
    repo_root = Path(args.repo_root).expanduser()
    if not repo_root.exists():
        raise InputError(f"repo root does not exist: {repo_root}")
    if not repo_root.is_dir():
        raise InputError(f"repo root is not a directory: {repo_root}")

    local_policy = repo_root / "AGENTS.local.md"
    agents_policy = repo_root / "AGENTS.md"
    if local_policy.is_file():
        selected_policy = local_policy
        policy_name = "AGENTS.local.md"
    elif agents_policy.is_file():
        selected_policy = agents_policy
        policy_name = "AGENTS.md"
    else:
        selected_policy = None
        policy_name = None

    policy_text = ""
    if selected_policy is not None:
        try:
            policy_text = selected_policy.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise InputError(f"could not read selected policy file {policy_name}: {exc}") from exc

    layout_declared, layout_signals = is_adoption_declared(policy_text)
    explicit_tracker_hints = find_tracker_hints(policy_text)
    warnings = []
    if explicit_tracker_hints:
        warnings.append(
            "Explicit tracker hints take precedence: "
            + ", ".join(explicit_tracker_hints)
        )

    debug_lines: list[str] = []
    if args.debug:
        checked = policy_name or "no policy file"
        debug_lines.append(f"policy file selected: {checked}")
        debug_lines.append(
            "layout adoption signals matched: " + (
                ", ".join(layout_signals) if layout_signals else "none"
            )
        )
        debug_lines.append(
            "explicit tracker mentions found: " + (
                ", ".join(explicit_tracker_hints) if explicit_tracker_hints else "none"
            )
        )

    if args.scope == "root" and (args.domain or args.project):
        payload = result_payload(
            status="invalid",
            destination=None,
            scope_kind="root",
            owner_evidence="Root scope conflicts with explicit domain or project scope.",
            policy_file=policy_name,
            warnings=warnings,
            next_action="Remove --domain and --project when --scope root is used.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
        )
        return payload, debug_lines

    if not layout_declared and not args.assume_adopted:
        checked = policy_name or "neither AGENTS.local.md nor AGENTS.md"
        payload = result_payload(
            status="not-adopted",
            destination=None,
            scope_kind="unknown",
            owner_evidence=(
                f"Checked {checked}; adoption was not inferred from folders alone "
                "because no internal-v2-knowledge/domains-and-projects layout declaration was found."
            ),
            policy_file=policy_name,
            warnings=warnings,
            next_action="Add the internal-v2-knowledge Artifact placement declaration to the selected policy file.",
            layout_declared=False,
            explicit_tracker_hints=explicit_tracker_hints,
        )
        return payload, debug_lines

    if args.assume_adopted and not layout_declared:
        warnings.append(
            "Assume-adopted preview only; no layout declaration was found."
        )

    for name, value in (
        ("domain", args.domain),
        ("project", args.project),
        ("feature", args.feature),
        ("slug", args.slug),
    ):
        if value is not None:
            validate_path_component(value, name)

    if args.artifact == "spec":
        if args.feature:
            feature = sanitize_record_slug(args.feature, "feature")
        elif args.slug:
            feature = sanitize_record_slug(args.slug, "slug")
        else:
            raise InputError("missing required argument: --feature is required for spec (or --slug may be used as --feature)")
        slug = None
    elif args.artifact == "issue":
        if not args.slug:
            raise InputError("missing required argument: --slug is required for issue")
        slug = sanitize_record_slug(args.slug, "slug")
        feature = None
    elif args.artifact == "ticket":
        if not args.feature:
            raise InputError("missing required argument: --feature is required for ticket")
        if not args.slug:
            raise InputError("missing required argument: --slug is required for ticket")
        feature = sanitize_record_slug(args.feature, "feature")
        slug = sanitize_record_slug(args.slug, "slug")
    elif args.artifact in ("glossary", "adr"):
        feature = None
        if args.artifact == "adr":
            if not args.slug:
                raise InputError("missing required argument: --slug is required for adr")
            slug = sanitize_record_slug(args.slug, "slug")
        else:
            slug = None
    else:
        raise InputError(f"unsupported artifact: {args.artifact}")

    domain_work_units, domains_with_projects, projects, domain_types, duplicate_project_names = discover_layout(repo_root)

    if args.debug:
        debug_lines.append(
            "discovered domains/projects: " + (
                ", ".join(
                    [f"{domain}/work-unit" for domain in domain_work_units]
                    + [
                        f"{domain}/projects/{project}"
                        for domain in domains_with_projects
                        for project in sorted(
                            path.name
                            for path in (repo_root / "domains" / domain / "projects").iterdir()
                            if path.is_dir()
                        )
                    ]
                ) or "none"
            )
        )
        debug_lines.append(
            "duplicate project names: " + (
                ", ".join(duplicate_project_names) if duplicate_project_names else "none"
            )
        )

    if args.scope == "project" and args.domain and not args.project:
        candidates = [
            f"domains/{args.domain}/projects/{project}"
            for project in sorted(
                path.name
                for path in (repo_root / "domains" / args.domain / "projects").iterdir()
                if path.is_dir()
            )
        ] if (repo_root / "domains" / args.domain / "projects").is_dir() else []
        payload = result_payload(
            status="ambiguous",
            destination=None,
            scope_kind="project",
            owner_evidence=(
                f"Explicit project scope in domain {args.domain!r} requires an "
                "approved project owner."
            ),
            policy_file=policy_name,
            warnings=warnings,
            next_action="Ask the user which project in this domain owns this artifact.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
            candidates=candidates,
        )
        return payload, debug_lines

    if args.project and not args.domain:
        matches = projects.get(args.project, [])
        unique_matches = sorted(set(matches))
        if len(unique_matches) >= 2:
            candidates = [
                f"domains/{domain}/projects/{args.project}"
                for domain in unique_matches
            ]
            payload = result_payload(
                status="ambiguous",
                destination=None,
                scope_kind="project",
                owner_evidence=(
                    f"Project name {args.project!r} exists in multiple domains; "
                    "folders alone do not establish the responsible domain."
                ),
                policy_file=policy_name,
                warnings=warnings,
                next_action="Ask the user which domain owns this project.",
                layout_declared=layout_declared,
                explicit_tracker_hints=explicit_tracker_hints,
                candidates=candidates,
            )
            return payload, debug_lines
        if len(unique_matches) == 1:
            resolved_domain = unique_matches[0]
            resolved_project = args.project
        else:
            candidates = [
                f"domains/{domain}/projects/{project}"
                for domain in domains_with_projects
                for project in sorted(
                    path.name
                    for path in (repo_root / "domains" / domain / "projects").iterdir()
                    if path.is_dir()
                )
            ]
            payload = result_payload(
                status="ambiguous",
                destination=None,
                scope_kind="project",
                owner_evidence=f"Project {args.project!r} was not found in domains/*/projects/.",
                policy_file=policy_name,
                warnings=warnings,
                next_action="Ask the user which domain and project owns this artifact.",
                layout_declared=layout_declared,
                explicit_tracker_hints=explicit_tracker_hints,
                candidates=candidates,
            )
            return payload, debug_lines
    else:
        resolved_domain = args.domain
        resolved_project = args.project

    if args.scope == "root" and args.artifact in ("spec", "issue", "ticket"):
        payload = result_payload(
            status="invalid",
            destination=None,
            scope_kind="root",
            owner_evidence="The repository root is never a work unit for spec, issue, or ticket artifacts.",
            policy_file=policy_name,
            warnings=warnings,
            next_action="Specify a domain or project work unit.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
        )
        return payload, debug_lines

    if args.scope == "root" and args.artifact in ("glossary", "adr"):
        resolved_domain = None
        resolved_project = None

    if resolved_domain and resolved_domain not in domain_types:
        candidates = [
            f"domains/{domain}" for domain in sorted(domain_work_units)
        ] + [
            f"domains/{domain}/projects/{project}"
            for domain in sorted(domains_with_projects)
            for project in sorted(
                path.name
                for path in (repo_root / "domains" / domain / "projects").iterdir()
                if path.is_dir()
            )
        ]
        payload = result_payload(
            status="ambiguous",
            destination=None,
            scope_kind="domain",
            owner_evidence=f"Domain {resolved_domain!r} was not found under domains/.",
            policy_file=policy_name,
            warnings=warnings,
            next_action="Ask the user which domain owns this artifact.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
            candidates=candidates,
        )
        return payload, debug_lines

    if resolved_domain and resolved_project:
        project_dir = repo_root / "domains" / resolved_domain / "projects" / resolved_project
        if not project_dir.is_dir():
            candidates = [
                f"domains/{domain}/projects/{project}"
                for domain in ([resolved_domain] if resolved_domain in domains_with_projects else [])
                for project in sorted(
                    path.name
                    for path in (repo_root / "domains" / domain / "projects").iterdir()
                    if path.is_dir()
                )
            ]
            payload = result_payload(
                status="ambiguous",
                destination=None,
                scope_kind="project",
                owner_evidence=(
                    f"Project {resolved_project!r} was not found in "
                    f"domains/{resolved_domain}/projects/."
                ),
                policy_file=policy_name,
                warnings=warnings,
                next_action="Ask the user which project owns this artifact.",
                layout_declared=layout_declared,
                explicit_tracker_hints=explicit_tracker_hints,
                candidates=candidates,
            )
            return payload, debug_lines

    work_artifacts = args.artifact in ("spec", "issue", "ticket")
    if work_artifacts:
        if resolved_domain and resolved_project:
            unit = f"domains/{resolved_domain}/projects/{resolved_project}"
            scope_kind = "project"
            owner_evidence = (
                f"Resolved project unit {resolved_project!r} in domain "
                f"{resolved_domain!r} from domains/{resolved_domain}/projects/{resolved_project}."
            )
        elif resolved_domain:
            if not domain_types.get(resolved_domain, False):
                unit = f"domains/{resolved_domain}"
                scope_kind = "domain"
                owner_evidence = (
                    f"Resolved domain-work-unit {resolved_domain!r} from "
                    f"domains/{resolved_domain} (domain without projects)."
                )
            else:
                candidates = [
                    f"domains/{resolved_domain}/projects/{project}"
                    for project in sorted(
                        path.name
                        for path in (repo_root / "domains" / resolved_domain / "projects").iterdir()
                        if path.is_dir()
                    )
                ]
                payload = result_payload(
                    status="ambiguous",
                    destination=None,
                    scope_kind="domain",
                    owner_evidence=(
                        f"Domain {resolved_domain!r} contains projects and does not hold "
                        "work content without an approved project owner."
                    ),
                    policy_file=policy_name,
                    warnings=warnings,
                    next_action="Ask the user which project owns this artifact.",
                    layout_declared=layout_declared,
                    explicit_tracker_hints=explicit_tracker_hints,
                    candidates=candidates,
                )
                return payload, debug_lines
        else:
            work_units = list(domain_work_units)
            candidate_units = [
                f"domains/{domain}" for domain in work_units
            ] + [
                f"domains/{domain}/projects/{project}"
                for domain in domains_with_projects
                for project in sorted(
                    path.name
                    for path in (repo_root / "domains" / domain / "projects").iterdir()
                    if path.is_dir()
                )
            ]
            if len(work_units) == 1 and not domains_with_projects:
                resolved_domain = work_units[0]
                unit = f"domains/{resolved_domain}"
                scope_kind = "domain"
                owner_evidence = (
                    f"sole work unit in domains/: {resolved_domain!r}; "
                    "no project units exist."
                )
            else:
                payload = result_payload(
                    status="ambiguous",
                    destination=None,
                    scope_kind="unknown",
                    owner_evidence=(
                        "No explicit owner was provided and the repository contains "
                        "multiple candidate work units or a domain with projects."
                    ),
                    policy_file=policy_name,
                    warnings=warnings,
                    next_action="Ask the user which domain or project owns this artifact.",
                    layout_declared=layout_declared,
                    explicit_tracker_hints=explicit_tracker_hints,
                    candidates=candidate_units,
                )
                return payload, debug_lines

        if args.artifact == "spec":
            destination = f"{unit}/specs/{feature}/spec.md"
            numbering = None
        elif args.artifact == "issue":
            destination = f"{unit}/issues/{slug}.md"
            numbering = None
        else:
            if scope_kind == "project":
                ticket_dir = (
                    repo_root
                    / "tmp"
                    / ".issues"
                    / resolved_domain
                    / "projects"
                    / resolved_project
                    / feature
                )
                destination_prefix = (
                    f"tmp/.issues/{resolved_domain}/projects/{resolved_project}/{feature}"
                )
            else:
                ticket_dir = repo_root / "tmp" / ".issues" / resolved_domain / feature
                destination_prefix = f"tmp/.issues/{resolved_domain}/{feature}"
            number, numbering = ticket_number(ticket_dir)
            destination = f"{destination_prefix}/{number}-{slug}.md"
            if args.debug:
                debug_lines.append(
                    f"ticket numbering scan: target={ticket_dir.relative_to(repo_root).as_posix()}, "
                    f"next={number}"
                )

        payload = result_payload(
            status="resolved",
            destination=destination,
            scope_kind=scope_kind,
            owner_evidence=owner_evidence,
            policy_file=policy_name,
            warnings=warnings,
            next_action="Use the resolved destination; no file will be created.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
            numbering=numbering,
        )
        return payload, debug_lines

    glossary_or_adr = args.artifact in ("glossary", "adr")
    if glossary_or_adr:
        if args.scope == "root" or (not args.scope and not resolved_domain and not resolved_project):
            if args.scope == "root":
                unit = ""
                scope_kind = "root"
                owner_evidence = "Resolved repository root scope for a repository-wide or cross-cutting artifact."
            else:
                candidates = ["GLOSSARY.md" if args.artifact == "glossary" else "docs/adr"]
                candidates += [
                    f"domains/{domain}/GLOSSARY.md"
                    if args.artifact == "glossary"
                    else f"domains/{domain}/docs/adr"
                    for domain in sorted(domain_work_units)
                ]
                candidates += [
                    f"domains/{domain}/GLOSSARY.md"
                    if args.artifact == "glossary"
                    else f"domains/{domain}/docs/adr"
                    for domain in sorted(domains_with_projects)
                ]
                candidates += [
                    f"domains/{domain}/projects/{project}/GLOSSARY.md"
                    if args.artifact == "glossary"
                    else f"domains/{domain}/projects/{project}/docs/adr"
                    for domain in sorted(domains_with_projects)
                    for project in sorted(
                        path.name
                        for path in (repo_root / "domains" / domain / "projects").iterdir()
                        if path.is_dir()
                    )
                ]
                payload = result_payload(
                    status="ambiguous",
                    destination=None,
                    scope_kind="unknown",
                    owner_evidence=(
                        "No explicit scope or responsible domain/project was provided; "
                        "root and unit ownership are ambiguous."
                    ),
                    policy_file=policy_name,
                    warnings=warnings,
                    next_action="Ask the user for root, domain, or project scope.",
                    layout_declared=layout_declared,
                    explicit_tracker_hints=explicit_tracker_hints,
                    candidates=candidates,
                )
                return payload, debug_lines
        elif resolved_project:
            unit = f"domains/{resolved_domain}/projects/{resolved_project}"
            scope_kind = "project"
            owner_evidence = (
                f"Resolved responsible project {resolved_project!r} in domain "
                f"{resolved_domain!r}."
            )
        elif resolved_domain:
            unit = f"domains/{resolved_domain}"
            scope_kind = "domain"
            owner_evidence = f"Resolved responsible domain {resolved_domain!r}."
        else:
            candidates = [
                f"domains/{domain}/GLOSSARY.md"
                if args.artifact == "glossary"
                else f"domains/{domain}/docs/adr"
                for domain in sorted(set(domain_work_units + domains_with_projects))
            ]
            payload = result_payload(
                status="ambiguous",
                destination=None,
                scope_kind="unknown",
                owner_evidence="No explicit responsible scope was resolved.",
                policy_file=policy_name,
                warnings=warnings,
                next_action="Ask the user for root, domain, or project scope.",
                layout_declared=layout_declared,
                explicit_tracker_hints=explicit_tracker_hints,
                candidates=candidates,
            )
            return payload, debug_lines

        if args.artifact == "glossary":
            destination = "GLOSSARY.md" if scope_kind == "root" else f"{unit}/GLOSSARY.md"
            numbering = None
        else:
            target_dir = (
                repo_root / "docs" / "adr"
                if scope_kind == "root"
                else repo_root / unit / "docs" / "adr"
            )
            number, numbering = adr_number(repo_root, target_dir)
            destination_dir = "docs/adr" if scope_kind == "root" else f"{unit}/docs/adr"
            destination = f"{destination_dir}/{numbering['prefix']}{number}-{slug}.md"
            if args.debug:
                debug_lines.append(
                    f"ADR numbering scan: target={target_dir.relative_to(repo_root).as_posix()}, "
                    f"next={destination.rsplit('/', 1)[-1]}"
                )

        payload = result_payload(
            status="resolved",
            destination=destination,
            scope_kind=scope_kind,
            owner_evidence=owner_evidence,
            policy_file=policy_name,
            warnings=warnings,
            next_action="Use the resolved destination; no file will be created.",
            layout_declared=layout_declared,
            explicit_tracker_hints=explicit_tracker_hints,
            numbering=numbering,
        )
        return payload, debug_lines

    raise InputError(f"unsupported artifact: {args.artifact}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        payload, debug_lines = resolve(args)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: unable to inspect repository: {exc}", file=sys.stderr)
        return 2

    if args.debug:
        for line in debug_lines:
            print(line, file=sys.stderr)

    if args.format == "compact":
        sys.stdout.write(compact_json(payload))
        sys.stdout.write("\n")
    elif args.format == "json":
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2))
        sys.stdout.write("\n")
    else:
        sys.stdout.write(text_output(payload))
        sys.stdout.write("\n")

    if payload["status"] == "resolved":
        return 0
    if payload["status"] in ("ambiguous", "not-adopted", "invalid"):
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
