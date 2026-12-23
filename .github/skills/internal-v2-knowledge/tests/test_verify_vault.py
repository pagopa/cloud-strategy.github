import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_vault.py"


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def snapshot(root: Path) -> dict:
    result = {}
    for path in sorted(root.rglob("*"), key=lambda item: str(item)):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[rel] = {"type": "symlink", "target": str(path.readlink())}
        elif path.is_dir():
            result[rel] = {"type": "dir"}
        else:
            result[rel] = {
                "type": "file",
                "mode": path.stat().st_mode,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
    return result


def run(root: Path, *args: str):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(root), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return proc


def compact(root: Path, *args: str) -> tuple:
    proc = run(root, "--format", "compact", *args)
    if proc.stdout:
        data = json.loads(proc.stdout)
    else:
        data = None
    return proc, data


def codes(data: dict) -> set[str]:
    return {item["code"] for item in data["findings"]}


def valid_vault(root: Path) -> None:
    write(
        root / "README.md",
        "# Vault\n\n## Domains\n\n- [FinOps](domains/finops/)\n",
    )
    write(root / "AGENTS.md", "# AGENTS\n")
    write(root / "PRINCIPLES.md", "# PRINCIPLES\n\n- [Decision](docs/adr/0001-root.md)\n")
    write(root / "LESSONS.md", "# LESSONS\n\n- [Evidence](docs/evidence.md)\n")
    write(root / "docs" / "adr" / "0001-root.md", "# Root decision\n")
    write(root / "docs" / "evidence.md", "# Evidence\n")
    write(
        root / "domains" / "finops" / "README.md",
        "---\nstatus: active\n---\n# FinOps\n\n[Principles](../../PRINCIPLES.md)\n[ADR](../../docs/adr/)\n",
    )
    write(
        root / "domains" / "finops" / "README.md",
        "---\nstatus: active\n---\n# FinOps\n\n"
        "[Principles](../../PRINCIPLES.md)\n"
        "[Lessons](../../LESSONS.md)\n"
        "[ADR](../../docs/adr/)\n",
    )
    write(root / "domains" / "finops" / "NOW.md", "# NOW\n")


def test_valid_vault_is_ok_and_is_not_modified(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    before = snapshot(tmp_path)
    proc, data = compact(tmp_path)
    assert proc.returncode == 0
    assert proc.stderr == ""
    assert data["status"] == "ok"
    assert data["total_findings"] == 0
    assert data["shown_findings"] == 0
    assert data["truncated"] is False
    assert snapshot(tmp_path) == before


def test_missing_root_readme_and_agents(tmp_path: Path) -> None:
    write(tmp_path / "domains" / "finops" / "README.md", "---\nstatus: active\n---\n")
    proc, data = compact(tmp_path)
    assert proc.returncode == 1
    assert {"missing-root-readme", "missing-root-agents", "missing-now-active"} <= codes(data)


def test_missing_domains_and_root_is_project_and_root_graph(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "---\nstatus: active\n---\n# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    write(tmp_path / "NOW.md", "# NOW\n")
    write(tmp_path / "graphify-out" / "graph.json", "{}")
    proc, data = compact(tmp_path)
    assert {"root-is-project", "root-graph", "missing-domains"} <= codes(data)


def test_knowledge_wrapper_and_hidden_human_folder(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "knowledge" / "README.md", "# Wrapper\n")
    write(tmp_path / ".specs" / "note.md", "# Note\n")
    proc, data = compact(tmp_path)
    assert {"knowledge-wrapper", "hidden-human-folder"} <= codes(data)


def test_tmp_issues_is_valid_temporary_folder(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "tmp" / ".issues" / "finops" / "feat" / "01-task.md", "# Task\n")
    proc, data = compact(tmp_path)
    assert proc.returncode == 0
    assert data["status"] == "ok"
    assert data["total_findings"] == 0


def test_readme_does_not_scan_backticks_in_prose_or_fences(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(
        tmp_path / "README.md",
        "# Vault\n\n"
        "This vault has no `projects/` directory. "
        "The phrase is descriptive prose.\n\n"
        "```text\n"
        "docs/prose-only/\n"
        "```\n",
    )
    proc, data = compact(tmp_path)
    assert "nonexistent-folder-ref" not in codes(data)


def test_missing_scope_readme_and_third_level_nesting(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "README.md",
          "---\nstatus: active\n---\n")
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "NOW.md", "# NOW\n")
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "projects" / "nested" / "README.md",
          "---\nstatus: active\n---\n")
    write(tmp_path / "domains" / "ai" / "README.md", "# AI\n")
    proc, data = compact(tmp_path)
    assert "third-level-nesting" in codes(data)
    assert "missing-scope-readme" in codes(data)


def test_domain_with_projects_rejects_work_content(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "README.md",
          "---\nstatus: active\n---\n")
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "NOW.md", "# NOW\n")
    write(tmp_path / "domains" / "finops" / "NOW.md", "# misplaced\n")
    proc, data = compact(tmp_path)
    assert "domain-with-projects-work-content" in codes(data)


@pytest.mark.parametrize(
    ("status", "now_exists", "expected"),
    [
        (None, False, "missing-or-invalid-status"),
        ("draft", False, "missing-or-invalid-status"),
        ("active", False, "missing-now-active"),
        ("paused", True, "stale-now-inactive"),
        ("closed", True, "stale-now-inactive"),
    ],
)
def test_work_unit_status_rules(tmp_path: Path, status: str | None, now_exists: bool, expected: str) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    domain = tmp_path / "domains" / "finops"
    front_matter = "" if status is None else f"---\nstatus: {status}\n---\n"
    write(domain / "README.md", front_matter + "# FinOps\n")
    if now_exists:
        write(domain / "NOW.md", "# NOW\n")
    proc, data = compact(tmp_path)
    assert expected in codes(data)


def test_duplicate_project_name_requires_markers(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    for domain in ("alpha", "beta"):
        write(tmp_path / "domains" / domain / "README.md", f"# {domain}\n")
        write(tmp_path / "domains" / domain / "projects" / "shared" / "README.md",
              "---\nstatus: paused\n---\n# Shared\n")
    proc, data = compact(tmp_path)
    assert "unmarked-duplicate-project" in codes(data)
    assert "duplicate-project-name" not in codes(data)
    marked_alpha = tmp_path / "domains" / "alpha" / "README.md"
    marked_beta = tmp_path / "domains" / "beta" / "README.md"
    write(marked_alpha, "# Alpha\n\n⚠ also in: beta\n")
    write(marked_beta, "# Beta\n\n⚠ also in: alpha\n")
    proc, data = compact(tmp_path)
    assert "duplicate-project-name" not in codes(data)
    assert "unmarked-duplicate-project" not in codes(data)
    assert data["scopes"]["duplicate_projects"]


def test_three_domain_duplicate_requires_every_other_marker(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    for domain in ("alpha", "beta", "gamma"):
        write(tmp_path / "domains" / domain / "README.md", f"# {domain.title()}\n")
        write(
            tmp_path / "domains" / domain / "projects" / "shared" / "README.md",
            "---\nstatus: paused\n---\n# Shared\n",
        )

    proc, data = compact(tmp_path)
    assert "unmarked-duplicate-project" in codes(data)
    assert "duplicate-project-name" not in codes(data)
    assert len([item for item in data["findings"] if item["code"] == "unmarked-duplicate-project"]) == 6

    alpha = tmp_path / "domains" / "alpha" / "README.md"
    beta = tmp_path / "domains" / "beta" / "README.md"
    gamma = tmp_path / "domains" / "gamma" / "README.md"
    write(alpha, "# Alpha\n\n⚠ also in: beta\n⚠ also in: gamma\n")
    write(beta, "# Beta\n\n⚠ also in: alpha\n⚠ also in: gamma\n")
    write(gamma, "# Gamma\n\n⚠ also in: alpha\n⚠ also in: beta\n")

    proc, data = compact(tmp_path)
    assert "unmarked-duplicate-project" not in codes(data)
    assert "duplicate-project-name" not in codes(data)


def test_broken_link_and_nonexistent_folder_ref(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / "README.md",
          "---\nstatus: active\n---\n# FinOps\n\n"
          "[Missing](missing.md)\n[Folder](missing-dir/)\n"
          "[External](https://example.com/page)\n")
    proc, data = compact(tmp_path)
    assert "broken-link" in codes(data)
    assert "nonexistent-folder-ref" in codes(data)
    folder_findings = [
        item
        for item in data["findings"]
        if item["code"] == "nonexistent-folder-ref"
        and "missing-dir/" in item["evidence"]
    ]
    assert len(folder_findings) == 1
    folder_path_findings = [
        item
        for item in data["findings"]
        if item["code"] == "broken-link"
        and "missing-dir/" in item["evidence"]
    ]
    assert folder_path_findings == []


def test_ignored_link_syntax(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / "README.md",
          "---\nstatus: active\n---\n# FinOps\n\n"
          "[Anchor](#local)\n`[Inline](missing.md)`\n"
          "```md\n[Code](missing.md)\n```\n"
          "[Email](mailto:test@example.com)\n")
    proc, data = compact(tmp_path)
    assert "broken-link" not in codes(data)


def test_missing_ancestor_links(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    write(tmp_path / "PRINCIPLES.md", "# PRINCIPLES\n\n- [Decision](docs/adr/0001-root.md)\n")
    write(tmp_path / "docs" / "adr" / "0001-root.md", "# Root decision\n")
    write(tmp_path / "domains" / "finops" / "README.md", "# FinOps\n")
    write(tmp_path / "domains" / "finops" / "projects" / "billing" / "README.md",
          "---\nstatus: paused\n---\n# Billing\n")
    proc, data = compact(tmp_path)
    assert "missing-ancestor-link" in codes(data)


def test_root_lessons_must_be_linked_even_when_principles_are_linked(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(
        tmp_path / "domains" / "finops" / "README.md",
        "---\nstatus: active\n---\n# FinOps\n\n"
        "[Principles](../../PRINCIPLES.md)\n"
        "[ADR](../../docs/adr/)\n",
    )
    proc, data = compact(tmp_path)
    assert "missing-ancestor-link" in codes(data)


def test_generated_missing_header_and_outside_folder(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "generated" / "bad.md", "# No generator\n")
    write(tmp_path / "docs" / "bad-generated.md", "<!-- Generated by build.py -->\n# Old\n")
    proc, data = compact(tmp_path)
    assert {"generated-missing-header", "generated-outside-folder"} <= codes(data)


def test_generated_accepts_header_and_ignores_binary(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "generated" / "good.md", "\n# Generated by build.py\n")
    write(tmp_path / "generated" / "image.bin", "GIF89a\x00\xff")
    proc, data = compact(tmp_path)
    assert "generated-missing-header" not in codes(data)


def test_archive_missing_replacement(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "archive" / "old.md", "# Old\n\nNo replacement.\n")
    proc, data = compact(tmp_path)
    assert "archive-missing-replacement" in codes(data)
    write(tmp_path / "docs" / "new.md", "# New\n")
    write(tmp_path / "archive" / "old.md", "# Old\n\n[Replacement](../docs/new.md)\n")
    proc, data = compact(tmp_path)
    assert "archive-missing-replacement" not in codes(data)


def test_collection_missing_field(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / "_template" / "README.md",
          "---\nrequired_fields:\n  - owner\n  - status\n---\n")
    write(tmp_path / "domains" / "finops" / "offers" / "kong-konnect" / "sheet.md",
          "---\nowner: team\nstatus: \"\"\n---\n# Sheet\n")
    proc, data = compact(tmp_path)
    assert "collection-missing-field" in codes(data)


def test_collection_template_defaults_to_all_front_matter_keys(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    base = tmp_path / "domains" / "finops"
    write(base / "_template" / "README.md", "---\nowner: team\nstatus: active\n---\n")
    write(base / "item.md", "---\nowner: team\n---\n")
    proc, data = compact(tmp_path)
    assert "collection-missing-field" in codes(data)


def test_stale_last_verified_and_unparseable_date(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / "old.md",
          "---\nlast_verified: 2025-01-01\n---\n# Old\n")
    write(tmp_path / "domains" / "finops" / "bad-date.md",
          "---\nlast_verified: yesterday\n---\n# Bad\n")
    proc, data = compact(tmp_path, "--stale-days", "90", "--as-of", "2026-01-01")
    assert "stale-last-verified" in codes(data)
    stale_paths = {item["path"] for item in data["findings"] if item["code"] == "stale-last-verified"}
    assert stale_paths == {"domains/finops/bad-date.md", "domains/finops/old.md"}


def test_empty_principles_and_lessons(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    write(tmp_path / "domains" / "finops" / "README.md",
          "---\nstatus: active\n---\n# FinOps\n")
    write(tmp_path / "domains" / "finops" / "NOW.md", "# NOW\n")
    write(tmp_path / "PRINCIPLES.md", "# PRINCIPLES\n\n## Shared\n")
    write(tmp_path / "LESSONS.md", "# LESSONS\n")
    proc, data = compact(tmp_path)
    assert "empty-principles-or-lessons" in codes(data)


def test_unlinked_principle_and_lesson(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "PRINCIPLES.md", "# PRINCIPLES\n\n- Keep names stable.\n")
    write(tmp_path / "LESSONS.md", "# LESSONS\n\n- Names must be unique.\n")
    proc, data = compact(tmp_path)
    assert {"unlinked-principle", "unlinked-lesson"} <= codes(data)


def test_heading_sections_check_multi_line_blocks_as_units(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(
        tmp_path / "PRINCIPLES.md",
        "# PRINCIPLES\n\n"
        "## Stable names\n"
        "Names should remain stable across reuse.\n"
        "Decision: [ADR](docs/adr/0001-root.md)\n",
    )
    write(
        tmp_path / "LESSONS.md",
        "# LESSONS\n\n"
        "## Unique names\n"
        "Repeated names cause routing ambiguity.\n"
        "Evidence: [Note](docs/evidence.md)\n",
    )
    proc, data = compact(tmp_path)
    assert "unlinked-principle" not in codes(data)
    assert "unlinked-lesson" not in codes(data)


def test_obsidian_checks(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / ".obsidian" / "app.json", json.dumps({
        "userIgnoreFilters": ["(^|/)(generated|archive|graphify-out|tmp)(/|$)"]
    }))
    write(tmp_path / ".obsidian" / "note.md", "# Human note\n")
    write(tmp_path / "domains" / "finops" / "wiki.md", "See [[Other Note]]\n")
    proc, data = compact(tmp_path)
    assert {"obsidian-human-content", "obsidian-wikilink"} <= codes(data)
    assert "obsidian-missing-exclusion" not in codes(data)


def test_obsidian_not_at_root(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "domains" / "finops" / ".obsidian" / "app.json", "{}")
    proc, data = compact(tmp_path)
    assert "obsidian-not-at-root" in codes(data)
    assert "obsidian-missing-exclusion" not in codes(data)


def test_obsidian_malformed_json(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / ".obsidian" / "app.json", "{bad")
    proc, data = compact(tmp_path)
    assert "obsidian-missing-exclusion" in codes(data)


def test_obsidian_app_json_respects_scope(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / ".obsidian" / "app.json", "{bad")
    proc, data = compact(tmp_path, "--scope", "domains/finops")
    assert "obsidian-missing-exclusion" not in codes(data)


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("--only", "broken-link"), "broken-link"),
        (("--max-findings", "1"), None),
        (("--summary-only",), None),
    ],
)
def test_cli_filters_summary_and_truncation(tmp_path: Path, args: tuple[str, ...], code: str | None) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "a.md", "[Missing](missing.md)\n")
    write(tmp_path / "b.md", "[Also missing](also-missing.md)\n")
    proc, data = compact(tmp_path, *args)
    assert proc.returncode == 1
    if code:
        assert all(item["code"] == code for item in data["findings"])
    if "--summary-only" in args:
        assert "findings" not in data
        assert data["counts"]
    if "--max-findings" in args:
        assert data["shown_findings"] == 1
        assert data["truncated"] is True


@pytest.mark.parametrize("format_name", ["json", "text", "compact"])
def test_output_formats(tmp_path: Path, format_name: str) -> None:
    valid_vault(tmp_path)
    proc = run(tmp_path, "--format", format_name)
    assert proc.returncode == 0
    assert proc.stdout
    if format_name == "json":
        assert json.loads(proc.stdout)["status"] == "ok"
    elif format_name == "compact":
        assert proc.stdout.endswith("\n")
        assert proc.stdout.count("\n") == 1
        assert json.loads(proc.stdout)["status"] == "ok"
    else:
        assert "Vault verification:" in proc.stdout


def test_scope_limits_verification_but_duplicate_metadata_is_global(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Vault\n")
    write(tmp_path / "AGENTS.md", "# AGENTS\n")
    for domain in ("alpha", "beta"):
        write(tmp_path / "domains" / domain / "README.md", f"# {domain}\n")
        write(tmp_path / "domains" / domain / "projects" / "shared" / "README.md",
              "---\nstatus: paused\n---\n# Shared\n")
    proc, data = compact(tmp_path, "--scope", "domains/alpha")
    assert "unmarked-duplicate-project" in codes(data)
    assert "duplicate-project-name" not in codes(data)
    assert data["scopes"]["duplicate_projects"] == ["shared"]
    assert data["scopes"]["selected"] == "domains/alpha"

    proc, data = compact(tmp_path, "--scope", "domains/beta/projects/shared")
    assert "unmarked-duplicate-project" in codes(data)
    assert "duplicate-project-name" not in codes(data)
    assert data["scopes"]["duplicate_projects"] == ["shared"]


def test_debug_goes_to_stderr_only(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    proc = run(tmp_path, "--format", "json", "--debug")
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["status"] == "ok"
    assert "discovered_scopes" in proc.stderr
    assert "elapsed_ms" in proc.stderr


@pytest.mark.parametrize("bad_args", [("--stale-days", "-1"), ("--max-findings", "-2"), ("--only", "")])
def test_invalid_numeric_or_only_arguments(tmp_path: Path, bad_args: tuple[str, str]) -> None:
    valid_vault(tmp_path)
    proc = run(tmp_path, *bad_args)
    assert proc.returncode == 2
    assert proc.stderr


def test_missing_vault_root_exit_two(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    proc = run(missing)
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert "vault root" in proc.stderr.lower()


def test_defective_readme_fixture_is_detected_without_writes(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    fixture = Path(__file__).parent / "evaluation/fixtures/defective-vault-readme.md.txt"
    write(tmp_path / "domains/finops/README.md", fixture.read_text(encoding="utf-8"))
    before = snapshot(tmp_path)

    proc, data = compact(tmp_path)

    assert proc.returncode == 1
    assert {
        "missing-or-invalid-status",
        "obsidian-wikilink",
        "broken-link",
        "missing-ancestor-link",
    } <= codes(data)
    assert snapshot(tmp_path) == before


def test_scoped_navigation_requires_both_maps(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    domain = tmp_path / "domains/team"
    project = domain / "projects/pilot"
    write(domain / "README.md", "# Team\n")
    write(project / "README.md", "---\nstatus: paused\n---\n# Pilot\n")
    scope = ("--scope", "domains/team/projects/pilot", "--only", "unmapped-scope")
    _, data = compact(tmp_path, *scope)
    assert data["total_findings"] == 2
    write(tmp_path / "README.md", "[Team](domains/team/README.md)")
    write(domain / "README.md", "[Pilot][p]\n\n[p]: projects/pilot/README.md")
    assert compact(tmp_path, *scope)[0].returncode == 0


def test_local_sections_and_references(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "docs/proof.md", '# Prova è valida\n# Prova è valida\n<a id="e01"></a>\n')
    write(tmp_path / "docs/index.md",
          '# Index\n[Here](#index) [Bad](#absent) [See][Proof] [Missing][file]\n'
          '[OK](proof.md#prova-%C3%A8-valida-1) [OK](proof.md#e01)\n'
          '[proof]: proof.md#e99\n[file]: absent.md\n[web]: https://example.org/#x\n')
    _, data = compact(tmp_path)
    assert data["counts"] == {"broken-anchor": 2, "broken-link": 1}


def test_empty_generator_name(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    write(tmp_path / "generated/bad.md", "<!-- Generated by -->\n")
    assert "generated-missing-header" in codes(compact(tmp_path)[1])


def test_orphan_check_finds_disconnected_cycle(tmp_path: Path) -> None:
    valid_vault(tmp_path)
    unit = tmp_path / "domains/finops"
    write(unit / "NOW.md", "[Current](current.md)")
    write(unit / "current.md", "# Current")
    write(unit / "sources/original.md", "# Source")
    write(unit / "a.md", "[B](b.md)")
    write(unit / "b.md", "[A](a.md)")
    _, data = compact(tmp_path, "--only", "orphan-note")
    assert {item["path"] for item in data["findings"]} == {"domains/finops/a.md", "domains/finops/b.md"}
