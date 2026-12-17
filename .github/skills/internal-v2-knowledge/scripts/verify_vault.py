#!/usr/bin/env python3
"""Strictly read-only structural and integrity verifier for internal-v2-knowledge."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote, urlsplit

TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".csv",
    ".json",
    ".yaml",
    ".yml",
    ".html",
    ".xml",
    ".sql",
    ".py",
    ".sh",
}

EXCLUDED_LINK_DIRS = {
    "generated",
    "archive",
    "graphify-out",
    "tmp",
    ".obsidian",
    ".git",
}

ALLOWED_HIDDEN_DIRS = {
    ".git",
    ".github",
    ".obsidian",
    ".venv",
    ".pytest_cache",
    ".ruff_cache",
    ".vscode",
    ".idea",
    ".cursor",
    ".claude",
    ".codex",
}

MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
WIKILINK_RE = re.compile(r"\[\[[^\]]+\]\]")
LAST_VERIFIED_RE = re.compile(r"^last_verified\s*:")

VALID_STATUSES = {"active", "paused", "closed"}
WORK_CONTENT_NAMES = {
    "NOW.md",
    "sources",
    "generated",
    "archive",
    "specs",
    "issues",
    "graphify-out",
}


def parse_front_matter(text: str) -> dict[str, object]:
    """Parse YAML front matter supported by knowledge Markdown files."""
    text = text.lstrip("\ufeff")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}

    fields: dict[str, object] = {}
    current_list: str | None = None
    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            break
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"^\-\s+", stripped):
            if current_list:
                fields.setdefault(current_list, [])
                item = re.sub(r"^\-\s+", "", stripped).strip()
                item = _parse_scalar(item)
                existing = fields[current_list]
                if isinstance(existing, list):
                    existing.append(item)
            continue
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()
        if not key:
            continue
        if raw_value:
            fields[key] = _parse_scalar(raw_value)
            current_list = None
        else:
            fields[key] = []
            current_list = key
    return fields


def _parse_scalar(value: str) -> object:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        items = []
        for item in value[1:-1].split(","):
            item = item.strip()
            if item:
                items.append(_parse_scalar(item))
        return items
    if value.lower() in {"null", "none", "~"}:
        return None
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    return value


def read_text(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except (OSError, PermissionError):
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def is_binary_text(path: Path) -> bool:
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        return True
    return read_text(path) is None


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def markdown_targets(clean: str) -> Iterable[str]:
    for match in MARKDOWN_LINK_RE.finditer(clean):
        yield match.group(1).strip()
    for match in re.finditer(r"^ {0,3}\[[^\]\n]+\]:[ \t]*(<[^>\n]+>|\S+)", clean, re.MULTILINE):
        yield match.group(1)


def link_destination(raw: str) -> str:
    if raw.startswith("<") and ">" in raw:
        return raw[1:raw.index(">")]
    return re.sub(r"""\s+["'].*["']$""", "", raw)


def strip_markdown_link_target(raw: str) -> str:
    return unquote(link_destination(raw).split("#", 1)[0].split("?", 1)[0])


def markdown_anchors(text: str) -> set[str]:
    text = re.sub(r"```.*?```|~~~.*?~~~", "", text, flags=re.DOTALL)
    anchors = set(re.findall(r"""<[^>]+\s(?:id|name)=["']([^"']+)["']""", text))
    headings = re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", text, re.MULTILINE)
    for heading in headings:
        label = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", heading)
        label = re.sub(r"<[^>]*>", "", label)
        base = re.sub(r"[^\w -]", "", label.strip().lower()).strip().replace(" ", "-")
        slug = base
        suffix = 0
        while slug in anchors:
            suffix += 1
            slug = f"{base}-{suffix}"
        anchors.add(slug)
    return anchors


def local_links(path: Path) -> set[Path]:
    links = set()
    for raw in markdown_targets(strip_code(read_text(path) or "")):
        target = strip_markdown_link_target(raw)
        if target and not is_external_target(target):
            links.add((path.parent / target).resolve())
    return links


def is_external_target(target: str) -> bool:
    scheme = urlsplit(target).scheme.lower()
    return scheme in {"http", "https", "mailto"} or target.startswith("#")


def has_external_url(text: str) -> bool:
    for match in re.finditer(r"[A-Za-z][A-Za-z0-9+.-]*:[^\s)\]}>]+", text):
        scheme = urlsplit(match.group(0)).scheme.lower()
        if scheme in {"http", "https", "mailto"}:
            return True
    return False


def posix_relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def has_excluded_part(path: Path, root: Path) -> bool:
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        return True
    return any(part in EXCLUDED_LINK_DIRS or part == ".git" for part in parts)


def first_non_empty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


def direct_dirs(path: Path) -> list[Path]:
    if not path.is_dir():
        return []
    return sorted((item for item in path.iterdir() if item.is_dir()), key=lambda item: item.name)


def direct_markdown_files(path: Path) -> list[Path]:
    if not path.is_dir():
        return []
    return sorted((item for item in path.iterdir() if item.is_file() and item.suffix.lower() == ".md"), key=lambda item: item.name)


class Verifier:
    def __init__(
        self,
        root: Path,
        scope: str | None,
        stale_days: int,
        as_of: date,
        only: set[str] | None,
        summary_only: bool,
        max_findings: int,
        debug: bool,
    ) -> None:
        self.root = root
        self.scope = scope
        self.stale_days = stale_days
        self.as_of = as_of
        self.only = only
        self.summary_only = summary_only
        self.max_findings = max_findings
        self.debug = debug
        self.findings: list[dict[str, str]] = []
        self.duplicate_projects: list[str] = []
        self.scopes: dict[str, object] = {
            "selected": scope or ".",
            "root": ".",
            "domains": [],
            "domain_work_units": [],
            "projects": [],
            "duplicate_projects": [],
        }
        self.debug_events: list[dict[str, object]] = []
        self._finding_keys: set[tuple[str, str, str]] = set()

    def add(
        self,
        code: str,
        path: str | Path,
        evidence: str,
        impact: str,
        fix: str,
    ) -> None:
        path_text = path if isinstance(path, str) else posix_relative(path, self.root)
        key = (code, path_text, evidence)
        if key in self._finding_keys:
            return
        self._finding_keys.add(key)
        self.findings.append(
            {
                "code": code,
                "path": path_text,
                "evidence": evidence,
                "impact": impact,
                "fix": fix,
            }
        )

    def debug_event(self, event: str, **values: object) -> None:
        if self.debug:
            self.debug_events.append({"event": event, **values})

    def in_scope(self, path: str | Path) -> bool:
        if self.scope is None:
            return True
        path_text = path if isinstance(path, str) else posix_relative(path, self.root)
        if path_text in {"", "."}:
            return self.scope == "."
        return path_text == self.scope or path_text.startswith(self.scope.rstrip("/") + "/")

    def discover_scopes(self) -> tuple[list[Path], list[Path], list[Path]]:
        domains_dir = self.root / "domains"
        domains: list[Path] = []
        work_units: list[Path] = []
        projects: list[Path] = []

        if domains_dir.is_dir():
            for domain in direct_dirs(domains_dir):
                domains.append(domain)
                projects_dir = domain / "projects"
                domain_projects = direct_dirs(projects_dir)
                if domain_projects:
                    for project in domain_projects:
                        projects.append(project)
                        self.debug_event(
                            "classification",
                            path=posix_relative(project, self.root),
                            classification="project",
                        )
                    self.debug_event(
                        "classification",
                        path=posix_relative(domain, self.root),
                        classification="domain-with-projects",
                    )
                else:
                    work_units.append(domain)
                    self.debug_event(
                        "classification",
                        path=posix_relative(domain, self.root),
                        classification="domain-work-unit",
                    )

        self.scopes["domains"] = [posix_relative(item, self.root) for item in domains]
        self.scopes["domain_work_units"] = [posix_relative(item, self.root) for item in work_units]
        self.scopes["projects"] = [posix_relative(item, self.root) for item in projects]
        self.debug_event(
            "discovered_scopes",
            scopes=self.scopes,
        )
        self.debug_event("classification", path=".", classification="root")
        return domains, work_units, projects

    def discover_templates(self) -> list[Path]:
        templates: list[Path] = []
        for template_dir in self.root.rglob("_template"):
            if template_dir.is_dir():
                templates.extend(template_dir.rglob("*.md"))
        templates = sorted(set(templates), key=lambda item: posix_relative(item, self.root))
        self.debug_event(
            "template_schemas",
            discovered=[posix_relative(item, self.root) for item in templates],
        )
        return templates

    def run(self) -> dict[str, object]:
        started = time.perf_counter()
        domains, work_units, projects = self.discover_scopes()
        self.discover_templates()
        self.check_debug_exclusions()

        if self.scope is None:
            self.check_root()
            self.check_missing_domains(domains)

        self.check_hidden_human_folders()
        self.check_missing_scope_readmes(domains, projects)
        self.check_third_level_nesting(projects)
        self.check_domain_with_projects_work_content(domains)
        self.check_work_unit_status(work_units, projects)
        self.check_duplicate_project_names(domains)
        self.check_maps(domains, projects)
        if self.only and "orphan-note" in self.only:
            self.check_orphans(work_units + projects)
        self.check_markdown_links_and_wikilinks()
        self.check_missing_ancestor_links(domains, work_units, projects)
        self.check_generated_files()
        self.check_archive_files()
        self.check_collection_fields()
        self.check_stale_last_verified()
        self.check_principles_and_lessons()
        self.check_obsidian()

        elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
        self.debug_event("checks_executed", checks=[
            "root",
            "missing-domains",
            "hidden-human-folder",
            "missing-scope-readme",
            "third-level-nesting",
            "domain-with-projects-work-content",
            "missing-or-invalid-status",
            "missing-now-active",
            "stale-now-inactive",
            "duplicate-project-name",
            "broken-link",
            "broken-anchor",
            "unmapped-scope",
            "nonexistent-folder-ref",
            "missing-ancestor-link",
            "generated-missing-header",
            "generated-outside-folder",
            "archive-missing-replacement",
            "collection-missing-field",
            "stale-last-verified",
            "empty-principles-or-lessons",
            "unlinked-principle",
            "unlinked-lesson",
            "obsidian",
            "obsidian-wikilink",
        ])
        self.debug_event("elapsed_ms", elapsed_ms=elapsed_ms)
        return self.finalize()

    def check_debug_exclusions(self) -> None:
        for name in sorted(EXCLUDED_LINK_DIRS):
            for path in self.root.rglob(name):
                if path.is_dir():
                    self.debug_event(
                        "skipped_excluded_directory",
                        path=posix_relative(path, self.root),
                        directory=name,
                    )

    def check_root(self) -> None:
        readme = self.root / "README.md"
        agents = self.root / "AGENTS.md"
        if not readme.is_file():
            self.add(
                "missing-root-readme",
                ".",
                "README.md is missing at repository root",
                "The repository has no root knowledge map.",
                "Create a root README.md with the vault and domain map.",
            )
        if not agents.is_file():
            self.add(
                "missing-root-agents",
                ".",
                "AGENTS.md is missing at repository root",
                "Repository navigation and maintenance rules are absent.",
                "Create a root AGENTS.md declaring the knowledge placement contract.",
            )

        root_is_project = False
        if readme.is_file():
            text = read_text(readme)
            if text is not None:
                status = parse_front_matter(text).get("status")
                root_is_project = status in VALID_STATUSES
        if not root_is_project:
            root_is_project = any(
                (self.root / name).exists()
                for name in {"NOW.md", "sources", "generated", "archive", "specs", "issues"}
            )
        if root_is_project:
            self.add(
                "root-is-project",
                "README.md",
                "The repository root declares work-unit status or work-unit folders/files",
                "The vault root is being used as a project or work unit.",
                "Move work-unit content into an appropriate domain or project.",
            )

        if (self.root / "graphify-out").is_dir():
            self.add(
                "root-graph",
                "graphify-out",
                "graphify-out/ exists at repository root",
                "A graph is scoped to the root instead of one work unit.",
                "Remove the root graph and generate it inside the responsible work unit.",
            )
        if (self.root / "knowledge").is_dir():
            self.add(
                "knowledge-wrapper",
                "knowledge",
                "Top-level knowledge/ directory exists",
                "The repository root is wrapped instead of being the vault.",
                "Move vault content to the repository root and remove the wrapper.",
            )

    def check_missing_domains(self, domains: list[Path]) -> None:
        domains_dir = self.root / "domains"
        if not domains_dir.is_dir() or not domains:
            self.add(
                "missing-domains",
                "domains",
                "domains/ is missing or contains no domain directories",
                "The vault has no domain scope.",
                "Create domains/ with at least one domain directory.",
            )

    def check_hidden_human_folders(self) -> None:
        for path in self.root.rglob("*"):
            if not path.is_dir():
                continue
            try:
                relative = path.relative_to(self.root)
            except ValueError:
                continue
            if relative.parts and relative.parts[0] == "tmp":
                continue
            hidden_parts = [part for part in relative.parts if part.startswith(".")]
            if not hidden_parts:
                continue
            if all(part in ALLOWED_HIDDEN_DIRS for part in hidden_parts):
                continue
            has_markdown = any(
                item.is_file() and item.suffix.lower() == ".md"
                for item in path.rglob("*")
            )
            if has_markdown and self.in_scope(path):
                self.add(
                    "hidden-human-folder",
                    path,
                    f"{posix_relative(path, self.root)} is hidden and contains Markdown files",
                    "Human knowledge is placed outside the declared scope layout.",
                    "Move Markdown content to a visible domain or work-unit path.",
                )

    def check_missing_scope_readmes(
        self,
        domains: list[Path],
        projects: list[Path],
    ) -> None:
        for domain in domains:
            if self.in_scope(domain) and not (domain / "README.md").is_file():
                self.add(
                    "missing-scope-readme",
                    domain / "README.md",
                    f"README.md is missing for domain {posix_relative(domain, self.root)}",
                    "The domain scope cannot map its responsibilities and work units.",
                    "Create README.md in the domain directory.",
                )
        for project in projects:
            if self.in_scope(project) and not (project / "README.md").is_file():
                self.add(
                    "missing-scope-readme",
                    project / "README.md",
                    f"README.md is missing for project {posix_relative(project, self.root)}",
                    "The project scope has no status or map.",
                    "Create README.md with active, paused, or closed status.",
                )

    def check_third_level_nesting(self, projects: list[Path]) -> None:
        for project in projects:
            nested_projects = project / "projects"
            if nested_projects.is_dir() and self.in_scope(project):
                self.add(
                    "third-level-nesting",
                    nested_projects,
                    f"{posix_relative(nested_projects, self.root)} exists inside a project",
                    "Projects are nested below a project instead of a domain.",
                    "Redistribute nested projects into the owning domain.",
                )

    def check_domain_with_projects_work_content(self, domains: list[Path]) -> None:
        for domain in domains:
            projects_dir = domain / "projects"
            if not projects_dir.is_dir() or not direct_dirs(projects_dir):
                continue
            found = [
                name
                for name in WORK_CONTENT_NAMES
                if (domain / name).exists()
            ]
            if found and self.in_scope(domain):
                self.add(
                    "domain-with-projects-work-content",
                    domain,
                    f"domain contains work content: {', '.join(sorted(found))}",
                    "Shared domain scope contains project work-unit state or artifacts.",
                    "Move work content into a project or remove it from the domain.",
                )

    def check_work_unit_status(
        self,
        work_units: list[Path],
        projects: list[Path],
    ) -> None:
        units = [(item, "domain") for item in work_units] + [(item, "project") for item in projects]
        for unit, kind in units:
            if not self.in_scope(unit):
                continue
            readme = unit / "README.md"
            if not readme.is_file():
                continue
            text = read_text(readme)
            status: object = None
            if text is not None:
                status = parse_front_matter(text).get("status")
            status_text = str(status).strip().lower() if isinstance(status, str) else ""
            now = unit / "NOW.md"
            if status_text not in VALID_STATUSES:
                self.add(
                    "missing-or-invalid-status",
                    readme,
                    f"status front matter is missing or value is {status_text or 'invalid'}",
                    f"The {kind} work unit cannot be classified for active-state handling.",
                    "Add YAML front matter with status: active, paused, or closed.",
                )
                continue
            if status_text == "active" and not now.is_file():
                self.add(
                    "missing-now-active",
                    readme,
                    "status is active but NOW.md is missing",
                    "Active work has no current-state record.",
                    "Create NOW.md in the active work unit.",
                )
            if status_text in {"paused", "closed"} and now.is_file():
                self.add(
                    "stale-now-inactive",
                    now,
                    f"status is {status_text} but NOW.md exists",
                    "Inactive work retains a stale current-state record.",
                    "Remove NOW.md or change the work unit status to active.",
                )

    def check_duplicate_project_names(self, domains: list[Path]) -> None:
        names: dict[str, list[Path]] = {}
        for domain in domains:
            projects_dir = domain / "projects"
            for project in direct_dirs(projects_dir):
                names.setdefault(project.name, []).append(domain)

        duplicate_names = sorted(name for name, owner_domains in names.items() if len(set(owner_domains)) >= 2)
        self.duplicate_projects = duplicate_names
        self.scopes["duplicate_projects"] = duplicate_names

        for duplicate_name in duplicate_names:
            owner_domains = sorted(
                {domain for domain in names[duplicate_name]},
                key=lambda item: posix_relative(item, self.root),
            )
            owner_names = [posix_relative(domain, self.root).split("/")[-1] for domain in owner_domains]
            for domain in owner_domains:
                readme = domain / "README.md"
                text = read_text(readme) if readme.is_file() else None
                missing_markers = [
                    other
                    for other in owner_names
                    if other != domain.name
                    and (not text or f"⚠ also in: {other}" not in text)
                ]
                if self.scope is not None:
                    domain_scope = posix_relative(domain, self.root)
                    project_scope = f"{domain_scope}/projects/{duplicate_name}"
                    scope_visible = (
                        self.scope == domain_scope
                        or self.scope.startswith(domain_scope + "/")
                        or self.scope == project_scope
                        or self.scope.startswith(project_scope + "/")
                        or domain_scope.startswith(self.scope + "/")
                    )
                else:
                    scope_visible = True
                if not scope_visible:
                    continue
                for missing_marker in missing_markers:
                    evidence = (
                        f"project name {duplicate_name} appears in multiple domains "
                        f"({', '.join(owner_names)}); missing marker ⚠ also in: {missing_marker}"
                    )
                    self.add(
                        "unmarked-duplicate-project",
                        readme if readme.exists() else domain,
                        evidence,
                        "Duplicate project names are not disambiguated in the domain maps.",
                        "Add the required duplicate-name marker to each domain README.",
                    )

    def check_maps(self, domains: list[Path], projects: list[Path]) -> None:
        maps = {}
        for child in domains + projects:
            if not self.in_scope(child) and not (self.scope and (self.root / self.scope).is_relative_to(child)):
                continue
            parent = child.parent.parent / "README.md"
            readme = child / "README.md"
            if not parent.is_file() or not readme.is_file():
                continue
            if parent not in maps:
                maps[parent] = local_links(parent)
            if readme.resolve() not in maps[parent] and child.resolve() not in maps[parent]:
                self.add(
                    "unmapped-scope", parent,
                    f"Missing link to {posix_relative(readme, self.root)}",
                    "The parent map omits this scope.",
                    f"Link to {readme.relative_to(parent.parent)} from the map.",
                )

    def check_orphans(self, units: list[Path]) -> None:
        for unit in units:
            if not self.in_scope(unit):
                continue
            notes = {
                path for path in unit.rglob("*.md")
                if not has_excluded_part(path, unit)
                and not {"sources", "_template"}.intersection(path.relative_to(unit).parts)
                and path.name not in {"AGENTS.md", "AGENTS.local.md"}
            }
            pending = [unit / "README.md", unit / "NOW.md"]
            while pending:
                path = pending.pop()
                if path in notes:
                    notes.remove(path)
                    pending.extend(local_links(path) & notes)
            for path in sorted(notes):
                self.add(
                    "orphan-note", path, "No path from the unit README or NOW.",
                    "Map readers may miss this note.",
                    "Check ownership and link relevant notes from a reachable page.",
                )

    def check_markdown_links_and_wikilinks(self) -> None:
        anchors = {}
        for path in sorted(self.root.rglob("*"), key=lambda item: posix_relative(item, self.root)):
            if not path.is_file() or path.suffix.lower() != ".md":
                continue
            if has_excluded_part(path, self.root):
                continue
            if not self.in_scope(path):
                continue
            text = read_text(path)
            if text is None:
                continue
            clean = strip_code(text)

            for raw_target in markdown_targets(clean):
                target = strip_markdown_link_target(raw_target)
                if is_external_target(target):
                    continue
                resolved = (path.parent / target).resolve() if target else path
                fragment = unquote(link_destination(raw_target).partition("#")[2])
                if (fragment and resolved.suffix.lower() == ".md" and resolved.is_file()
                        and resolved.is_relative_to(self.root) and self.in_scope(resolved)):
                    if resolved not in anchors:
                        anchors[resolved] = markdown_anchors(read_text(resolved) or "")
                    if fragment not in anchors[resolved]:
                        self.add(
                            "broken-anchor", path, f"Missing section in {raw_target}",
                            "The link cannot locate the cited section.",
                            "Link to an existing heading or explicit HTML anchor.",
                        )
                if raw_target.strip().endswith("/") or target.endswith("/"):
                    if not resolved.exists():
                        self.add(
                            "nonexistent-folder-ref",
                            path,
                            f"{posix_relative(path, self.root)} links to missing folder {target}",
                            "The navigation points to a folder that does not exist.",
                            "Create the folder or replace the link with an existing relative folder.",
                        )
                    continue
                if not resolved.exists():
                    self.add(
                        "broken-link",
                        path,
                        f"{posix_relative(path, self.root)} links to nonexistent target {target}",
                        "Documentation navigation is broken.",
                        "Create the target or replace the link with an existing relative path.",
                    )

            for match in WIKILINK_RE.finditer(clean):
                self.add(
                    "obsidian-wikilink",
                    path,
                    f"wikilink {match.group(0)} found outside excluded Obsidian directories",
                    "Vault navigation depends on Obsidian-only syntax.",
                    "Replace the wikilink with a relative Markdown link.",
                )

    def check_missing_ancestor_links(
        self,
        domains: list[Path],
        work_units: list[Path],
        projects: list[Path],
    ) -> None:
        def existing_ancestors(*bases: Path) -> list[Path]:
            ancestors: list[Path] = []
            for base in bases:
                for name in ("PRINCIPLES.md", "LESSONS.md"):
                    ancestor = base / name
                    if ancestor.is_file() and ancestor not in ancestors:
                        ancestors.append(ancestor)
                ancestor = base / "docs" / "adr"
                if ancestor.is_dir() and ancestor not in ancestors:
                    ancestors.append(ancestor)
            return ancestors

        def missing_ancestor_links(readme: Path, ancestors: Iterable[Path]) -> list[Path]:
            targets = local_links(readme)
            missing: list[Path] = []
            for ancestor in ancestors:
                ancestor_resolved = ancestor.resolve()
                linked = False
                for target in targets:
                    if ancestor_resolved.is_dir():
                        if target == ancestor_resolved or target.is_relative_to(ancestor_resolved):
                            linked = True
                            break
                    elif target == ancestor_resolved:
                        linked = True
                        break
                if not linked:
                    missing.append(ancestor)
            return missing

        for domain in domains:
            if not self.in_scope(domain):
                continue
            readme = domain / "README.md"
            if not readme.is_file():
                continue
            ancestors = existing_ancestors(domain, self.root)
            missing = missing_ancestor_links(readme, ancestors)
            if missing:
                missing_text = ", ".join(posix_relative(item, self.root) for item in missing)
                self.add(
                    "missing-ancestor-link",
                    readme,
                    f"domain README does not link to every existing ancestor: {missing_text}",
                    "The domain is disconnected from shared principles, lessons, or decisions.",
                    "Add a relative Markdown link to each existing domain or root ancestor.",
                )

        for project in projects:
            if not self.in_scope(project):
                continue
            readme = project / "README.md"
            if not readme.is_file():
                continue
            try:
                domain = project.parent.parent
            except AttributeError:
                domain = self.root
            ancestors = existing_ancestors(domain, self.root)
            missing = missing_ancestor_links(readme, ancestors)
            if missing:
                missing_text = ", ".join(posix_relative(item, self.root) for item in missing)
                self.add(
                    "missing-ancestor-link",
                    readme,
                    f"project README does not link to every existing ancestor: {missing_text}",
                    "The project is disconnected from governing principles, lessons, or decisions.",
                    "Add relative links to each existing domain or root ancestor.",
                )

    def check_generated_files(self) -> None:
        for generated in self.root.rglob("generated"):
            if not generated.is_dir():
                continue
            for path in sorted(generated.rglob("*"), key=lambda item: posix_relative(item, self.root)):
                if not path.is_file():
                    continue
                if not self.in_scope(path):
                    continue
                if is_binary_text(path):
                    continue
                text = read_text(path)
                if text is None:
                    continue
                first = first_non_empty_line(text)
                if not re.search(r"\bgenerated by\s+[\w./]+\w", first, re.IGNORECASE):
                    self.add(
                        "generated-missing-header",
                        path,
                        f"first non-empty line is {first[:120]!r}; it does not name a generating script",
                        "Generated content lacks provenance.",
                        "Regenerate with a header such as '<!-- Generated by script.py -->'.",
                    )

        for path in sorted(self.root.rglob("*.md"), key=lambda item: posix_relative(item, self.root)):
            try:
                relative = path.relative_to(self.root)
            except ValueError:
                continue
            if any(part in {"generated", "archive", "tmp", "graphify-out", "tests"} for part in relative.parts):
                continue
            if not self.in_scope(path):
                continue
            text = read_text(path)
            if text is None:
                continue
            first = first_non_empty_line(text)
            if first.startswith("<!-- Generated by") or first.startswith("Generated by "):
                self.add(
                    "generated-outside-folder",
                    path,
                    f"first non-empty line declares generated provenance: {first[:120]!r}",
                    "Generated Markdown is placed outside generated/.",
                    "Move the artifact under generated/ or remove its generated header.",
                )

    def check_archive_files(self) -> None:
        for archive in self.root.rglob("archive"):
            if not archive.is_dir():
                continue
            for path in sorted(archive.rglob("*.md"), key=lambda item: posix_relative(item, self.root)):
                if not self.in_scope(path):
                    continue
                text = read_text(path)
                if text is None:
                    continue
                clean = strip_code(text)
                valid_replacement = False
                for match in MARKDOWN_LINK_RE.finditer(clean):
                    target = strip_markdown_link_target(match.group(1))
                    if not target or is_external_target(target):
                        continue
                    resolved = (path.parent / target).resolve()
                    try:
                        resolved.relative_to(self.root)
                    except ValueError:
                        continue
                    if resolved.exists() and "archive" not in resolved.relative_to(self.root).parts:
                        valid_replacement = True
                        break
                if not valid_replacement:
                    self.add(
                        "archive-missing-replacement",
                        path,
                        "Markdown file has no valid relative link to an existing file outside archive/",
                        "Archived knowledge cannot be traced to its replacement.",
                        "Add a relative Markdown link to the existing replacement file.",
                    )

    def check_collection_fields(self) -> None:
        for template_dir in sorted(self.root.rglob("_template"), key=lambda item: posix_relative(item, self.root)):
            if not template_dir.is_dir():
                continue
            template_md = direct_markdown_files(template_dir)
            if not template_md:
                continue
            readme_template = template_dir / "README.md"
            template = readme_template if readme_template.is_file() else template_md[0]
            text = read_text(template)
            if text is None:
                continue
            fields = parse_front_matter(text)
            required_raw = fields.get("required_fields")
            if isinstance(required_raw, list):
                required_fields = [str(item).strip() for item in required_raw if str(item).strip()]
            else:
                required_fields = sorted(str(key) for key in fields if key not in {"required_fields"})

            collection_dir = template_dir.parent
            if not self.in_scope(collection_dir):
                continue

            items: list[Path] = []
            for item in sorted(collection_dir.rglob("*.md"), key=lambda item: posix_relative(item, self.root)):
                try:
                    rel = item.relative_to(collection_dir)
                except ValueError:
                    continue
                if "_template" in rel.parts or item.name.startswith(".") or item.suffix.lower() != ".md":
                    continue
                items.append(item)

            for item in items:
                item_text = read_text(item)
                if item_text is None:
                    continue
                item_fields = parse_front_matter(item_text)
                missing = []
                for field in required_fields:
                    value = item_fields.get(field)
                    if value is None or value == "" or value == []:
                        missing.append(field)
                if missing:
                    self.add(
                        "collection-missing-field",
                        item,
                        f"missing or empty required fields: {', '.join(missing)}",
                        "The collection item does not satisfy its template contract.",
                        "Copy the template front matter and populate every required field.",
                    )

    def check_stale_last_verified(self) -> None:
        for path in sorted(self.root.rglob("*.md"), key=lambda item: posix_relative(item, self.root)):
            if has_excluded_part(path, self.root):
                continue
            if not self.in_scope(path):
                continue
            text = read_text(path)
            if text is None:
                continue
            fields = parse_front_matter(text)
            if "last_verified" not in fields:
                continue
            raw = fields["last_verified"]
            stale = False
            parsed: date | None = None
            if isinstance(raw, str):
                try:
                    parsed = date.fromisoformat(raw)
                except ValueError:
                    stale = True
            else:
                stale = True
            if parsed is not None:
                stale = (self.as_of - parsed).days > self.stale_days
            if stale:
                evidence = f"last_verified={raw!s}"
                if parsed is not None:
                    age = (self.as_of - parsed).days
                    evidence += f"; age={age} days"
                self.add(
                    "stale-last-verified",
                    path,
                    evidence,
                    "Knowledge evidence may no longer reflect current state.",
                    f"Verify the evidence and set last_verified to {self.as_of.isoformat()}.",
                )

    def check_principles_and_lessons(self) -> None:
        for path in sorted(self.root.rglob("*"), key=lambda item: posix_relative(item, self.root)):
            if not path.is_file():
                continue
            if path.name not in {"PRINCIPLES.md", "LESSONS.md"}:
                continue
            if has_excluded_part(path, self.root):
                continue
            if not self.in_scope(path):
                continue
            text = read_text(path)
            if text is None:
                continue
            body_lines = text.splitlines()
            body = "\n".join(body_lines)
            front_match = re.match(r"\s*---\n.*?\n---\n?", body, flags=re.DOTALL)
            if front_match:
                body = body[front_match.end():]
            body = strip_code(body)
            content_lines = [
                line.strip()
                for line in body.splitlines()
                if line.strip()
                and not line.strip().startswith("#")
                and not line.strip().startswith("---")
            ]
            list_entries = [
                line
                for line in content_lines
                if re.match(r"^(?:[-+*]\s+|\d+[.)]\s+)", line)
            ]
            if not content_lines:
                self.add(
                    "empty-principles-or-lessons",
                    path,
                    f"{path.name} has no list or entry items",
                    "Optional knowledge is empty and adds no governance value.",
                    "Add the first approved entry or remove the file.",
                )
            else:
                h2_matches = list(re.finditer(r"(?m)^##\s+.+$", body))
                if h2_matches:
                    for index, match in enumerate(h2_matches):
                        section_end = h2_matches[index + 1].start() if index + 1 < len(h2_matches) else len(body)
                        section = body[match.start():section_end].strip()
                        section_lines = [
                            line.strip()
                            for line in section.splitlines()
                            if line.strip()
                            and not line.strip().startswith("##")
                        ]
                        if not section_lines:
                            continue
                        has_link = bool(re.search(r"\[[^\]]+\]\([^)]+\)", section))
                        if path.name == "PRINCIPLES.md":
                            if not has_link:
                                self.add(
                                    "unlinked-principle",
                                    path,
                                    f"principle section lacks a Markdown decision link: {section[:160]}",
                                    "The principle has no traceable accepted decision.",
                                    "Add a Markdown link to docs/adr/<decision>.md.",
                                )
                        elif not has_link and not has_external_url(section):
                            self.add(
                                "unlinked-lesson",
                                path,
                                f"lesson section lacks evidence link or URL: {section[:160]}",
                                "The lesson has no traceable evidence.",
                                "Add a relative Markdown/file link or URL.",
                            )
                elif path.name == "PRINCIPLES.md":
                    for line in list_entries:
                        if not re.search(r"\[[^\]]+\]\([^)]+\)", line):
                            self.add(
                                "unlinked-principle",
                                path,
                                f"principle entry lacks a Markdown decision link: {line[:160]}",
                                "The principle has no traceable accepted decision.",
                                "Link the principle entry to docs/adr/<decision>.md.",
                            )
                    if not list_entries and not re.search(r"\[[^\]]+\]\([^)]+\)", "\n".join(content_lines)):
                        self.add(
                            "unlinked-principle",
                            path,
                            f"principle section lacks a Markdown decision link: {' '.join(content_lines)[:160]}",
                            "The principle has no traceable accepted decision.",
                            "Add a Markdown link to docs/adr/<decision>.md.",
                        )
                else:
                    for line in list_entries:
                        has_link = bool(re.search(r"\[[^\]]+\]\([^)]+\)", line))
                        has_url = has_external_url(line)
                        if not has_link and not has_url:
                            self.add(
                                "unlinked-lesson",
                                path,
                                f"lesson entry lacks evidence link or URL: {line[:160]}",
                                "The lesson has no traceable evidence.",
                                "Link the lesson entry to evidence, preferably a relative Markdown/file link or URL.",
                            )
                    if not list_entries:
                        whole = "\n".join(content_lines)
                        has_link = bool(re.search(r"\[[^\]]+\]\([^)]+\)", whole))
                        if not has_link and not has_external_url(whole):
                            self.add(
                                "unlinked-lesson",
                                path,
                                f"lesson section lacks evidence link or URL: {whole[:160]}",
                                "The lesson has no traceable evidence.",
                                "Add a relative Markdown/file link or URL.",
                            )

    def check_obsidian(self) -> None:
        obsidian_dirs = [
            path
            for path in self.root.rglob(".obsidian")
            if path.is_dir()
        ]
        for obsidian in obsidian_dirs:
            try:
                relative = obsidian.relative_to(self.root)
            except ValueError:
                continue
            if len(relative.parts) > 1 and self.in_scope(obsidian):
                self.add(
                    "obsidian-not-at-root",
                    obsidian,
                    f".obsidian/ is below repository root at {posix_relative(obsidian, self.root)}",
                    "Obsidian technical configuration is not at the vault root.",
                    "Move .obsidian/ to the repository root and remove nested copies.",
                )
            for path in sorted(obsidian.rglob("*.md"), key=lambda item: posix_relative(item, self.root)):
                if self.in_scope(path):
                    self.add(
                        "obsidian-human-content",
                        path,
                        "Markdown file exists inside .obsidian/",
                        "Obsidian technical configuration contains human content.",
                        "Move human Markdown content out of .obsidian/.",
                    )

        app_json = self.root / ".obsidian" / "app.json"
        if app_json.is_file() and self.in_scope(app_json):
            text = read_text(app_json)
            valid = False
            if text is not None:
                try:
                    app = json.loads(text)
                    filters = app.get("userIgnoreFilters")
                    valid = isinstance(filters, list) and any(
                        isinstance(item, str)
                        and item == "(^|/)(generated|archive|graphify-out|tmp)(/|$)"
                        for item in filters
                    )
                except (json.JSONDecodeError, AttributeError):
                    valid = False
            if not valid:
                self.add(
                    "obsidian-missing-exclusion",
                    app_json,
                    "app.json is malformed or userIgnoreFilters lacks the required exclusion expression",
                    "Obsidian may expose generated, archive, graph, or temporary content.",
                    "Set userIgnoreFilters to include (^|/)(generated|archive|graphify-out|tmp)(/|$).",
                )

    def finalize(self) -> dict[str, object]:
        if self.only is not None:
            self.findings = [
                finding
                for finding in self.findings
                if finding["code"] in self.only
            ]

        total = len(self.findings)
        if self.summary_only:
            shown_findings: list[dict[str, str]] = []
        else:
            shown_findings = list(self.findings)
            if self.max_findings > 0:
                shown_findings = shown_findings[: self.max_findings]

        shown = len(shown_findings)
        counts = dict(sorted(Counter(finding["code"] for finding in self.findings).items()))
        if self.scope is not None:
            scope_paths = [
                posix_relative(self.root / self.scope, self.root)
                if self.scope != "."
                else "."
            ]
            self.scopes["selected"] = scope_paths[0]

        data: dict[str, object] = {
            "status": "ok" if total == 0 else "defects",
            "vault_root": str(self.root),
            "scopes": self.scopes,
            "total_findings": total,
            "shown_findings": shown,
            "truncated": total > shown,
            "counts": counts,
        }
        if not self.summary_only:
            data["findings"] = shown_findings
        return data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Strictly read-only internal-v2-knowledge vault verifier",
    )
    parser.add_argument(
        "vault_root",
        nargs="?",
        default=".",
        help="vault root directory (default: .)",
    )
    parser.add_argument(
        "--root",
        dest="root_option",
        help="vault root directory alias",
    )
    parser.add_argument(
        "--format",
        choices=("compact", "json", "text"),
        default="compact",
    )
    parser.add_argument("--scope", help="limit verification to a relative domain or project path")
    parser.add_argument("--summary-only", action="store_true")
    parser.add_argument("--max-findings", type=int, default=50)
    parser.add_argument("--only", help="comma-separated defect codes")
    parser.add_argument("--stale-days", type=int, default=90)
    parser.add_argument("--as-of", help="YYYY-MM-DD reference date")
    parser.add_argument("--debug", action="store_true")
    return parser


def parse_only(value: str | None) -> set[str] | None:
    if value is None:
        return None
    items = {item.strip() for item in value.split(",") if item.strip()}
    if not items:
        raise ValueError("--only must contain at least one defect code")
    return items


def parse_as_of(value: str | None) -> date:
    if value is None:
        return date.today()
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("--as-of must be a valid YYYY-MM-DD date") from exc


def text_report(data: dict[str, object]) -> str:
    lines = [
        f"Vault verification: {data['status']}",
        f"Vault: {data['vault_root']}",
        f"Scopes: {json.dumps(data['scopes'], ensure_ascii=False, sort_keys=True)}",
        (
            f"Findings: {data['total_findings']} "
            f"(shown {data['shown_findings']}, truncated {str(data['truncated']).lower()})"
        ),
        f"Counts: {json.dumps(data['counts'], ensure_ascii=False, sort_keys=True)}",
    ]
    if "findings" in data:
        for finding in data["findings"]:
            lines.extend(
                [
                    "",
                    f"[{finding['code']}] {finding['path']}",
                    f"Evidence: {finding['evidence']}",
                    f"Impact: {finding['impact']}",
                    f"Fix: {finding['fix']}",
                ]
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_findings < 0:
        parser.error("--max-findings must be 0 or a non-negative integer")
    if args.stale_days < 0:
        parser.error("--stale-days must be a non-negative integer")

    try:
        only = parse_only(args.only)
        as_of = parse_as_of(args.as_of)
    except ValueError as exc:
        parser.error(str(exc))

    root_value = args.root_option if args.root_option is not None else args.vault_root
    root = Path(root_value).expanduser().resolve()
    if not root.is_dir():
        print(f"vault root directory is missing: {root}", file=sys.stderr)
        return 2

    scope: str | None = None
    if args.scope is not None:
        scope_path = Path(args.scope)
        if scope_path.is_absolute() or ".." in scope_path.parts:
            print("--scope must be a relative vault path", file=sys.stderr)
            return 2
        scope = scope_path.as_posix().rstrip("/")
        if scope in {"", "."}:
            scope = None
        else:
            selected = root / scope
            if not selected.is_dir():
                print(f"scope directory is missing: {scope}", file=sys.stderr)
                return 2

    verifier = Verifier(
        root=root,
        scope=scope,
        stale_days=args.stale_days,
        as_of=as_of,
        only=only,
        summary_only=args.summary_only,
        max_findings=args.max_findings,
        debug=args.debug,
    )
    data = verifier.run()

    if args.debug:
        for event in verifier.debug_events:
            print(json.dumps(event, ensure_ascii=False, sort_keys=True), file=sys.stderr)

    if args.format == "compact":
        sys.stdout.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    elif args.format == "json":
        sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(text_report(data))
        sys.stdout.write("\n")

    return 0 if data["total_findings"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
