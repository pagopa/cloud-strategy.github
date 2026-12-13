from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import pytest

BUNDLE_ROOT = Path(__file__).resolve().parents[1]
RESOLVER = BUNDLE_ROOT / "scripts" / "resolve_placement.py"


def _adopted_policy(root: Path, name: str = "AGENTS.local.md") -> Path:
    policy = root / name
    policy.write_text(
        "# Repository policy\n\n"
        "This repository adopts internal-v2-knowledge and the Artifact placement contract.\n"
        "The domains/<domain>/projects/<project> layout is declared here.\n",
        encoding="utf-8",
    )
    return policy


def _repo(tmp_path: Path, *, policy: str = "AGENTS.local.md") -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    if policy:
        _adopted_policy(root, policy)
    return root


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(RESOLVER), "--repo-root", str(root), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def _json(root: Path, *args: str) -> tuple[subprocess.CompletedProcess[str], dict]:
    result = _run(root, "--format", "json", *args)
    payload = json.loads(result.stdout) if result.stdout else {}
    return result, payload


@pytest.mark.parametrize(
    ("artifact", "extra", "destination"),
    [
        ("spec", ("--domain", "platform", "--project", "api", "--feature", "oauth"), "domains/platform/projects/api/specs/oauth/spec.md"),
        ("issue", ("--domain", "platform", "--project", "api", "--slug", "broken-login"), "domains/platform/projects/api/issues/broken-login.md"),
        ("glossary", ("--scope", "root"), "GLOSSARY.md"),
        ("adr", ("--scope", "root", "--slug", "cross-cutting"), "docs/adr/0001-cross-cutting.md"),
    ],
)
def test_project_and_root_destinations(tmp_path: Path, artifact: str, extra: tuple[str, ...], destination: str) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(root, "--artifact", artifact, *extra)

    assert result.returncode == 0
    assert payload["status"] == "resolved"
    assert payload["destination"] == destination


def test_spec_issue_and_ticket_domain_work_unit_destinations(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    spec_result, spec = _json(root, "--artifact", "spec", "--domain", "platform", "--feature", "oauth")
    issue_result, issue = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "broken-login")
    ticket_result, ticket = _json(root, "--artifact", "ticket", "--domain", "platform", "--feature", "oauth", "--slug", "enable-sso")

    assert spec_result.returncode == 0
    assert spec["destination"] == "domains/platform/specs/oauth/spec.md"
    assert issue_result.returncode == 0
    assert issue["destination"] == "domains/platform/issues/broken-login.md"
    assert ticket_result.returncode == 0
    assert ticket["destination"] == "tmp/.issues/platform/oauth/01-enable-sso.md"


def test_project_ticket_destination(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "ticket",
        "--domain",
        "platform",
        "--project",
        "api",
        "--feature",
        "oauth",
        "--slug",
        "enable-sso",
    )

    assert result.returncode == 0
    assert payload["destination"] == "tmp/.issues/platform/projects/api/oauth/01-enable-sso.md"


@pytest.mark.parametrize(
    ("scope_args", "expected"),
    [
        (("--domain", "platform"), "domains/platform/GLOSSARY.md"),
        (("--domain", "platform", "--project", "api"), "domains/platform/projects/api/GLOSSARY.md"),
    ],
)
def test_glossary_domain_and_project_destinations(tmp_path: Path, scope_args: tuple[str, ...], expected: str) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "glossary", *scope_args)

    assert result.returncode == 0
    assert payload["destination"] == expected


@pytest.mark.parametrize(
    ("scope_args", "target_dir"),
    [
        (("--domain", "platform"), "domains/platform/docs/adr"),
        (("--domain", "platform", "--project", "api"), "domains/platform/projects/api/docs/adr"),
    ],
)
def test_adr_domain_and_project_destinations(tmp_path: Path, scope_args: tuple[str, ...], target_dir: str) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "adr",
        "--slug",
        "api-choice",
        *scope_args,
    )

    assert result.returncode == 0
    assert payload["destination"] == f"{target_dir}/0001-api-choice.md"


def test_adopted_policy_reads_local_not_agents(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "AGENTS.md").write_text(
        "This repository adopts internal-v2-knowledge.\n",
        encoding="utf-8",
    )
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 0
    assert payload["policy_file"] == "AGENTS.local.md"


def test_adopted_policy_falls_back_to_agents_when_local_is_absent(tmp_path: Path) -> None:
    root = _repo(tmp_path, policy="")
    (root / "AGENTS.md").write_text(
        "Adopts the Artifact placement contract for the domains/ layout.\n",
        encoding="utf-8",
    )
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 0
    assert payload["policy_file"] == "AGENTS.md"
    assert payload["layout_declared"] is True


def test_local_policy_without_adoption_does_not_fallback_to_agents(tmp_path: Path) -> None:
    root = _repo(tmp_path, policy="")
    (root / "AGENTS.local.md").write_text("# Local policy\nNo layout declaration.\n", encoding="utf-8")
    (root / "AGENTS.md").write_text(
        "Adopts internal-v2-knowledge and Artifact placement.\n",
        encoding="utf-8",
    )
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 1
    assert payload["status"] == "not-adopted"
    assert payload["policy_file"] == "AGENTS.local.md"
    assert "AGENTS.local.md" in payload["owner_evidence"]


def test_negated_defective_local_policy_does_not_fallback_to_adopted_agents(tmp_path: Path) -> None:
    root = _repo(tmp_path, policy="")
    fixture = BUNDLE_ROOT / "tests" / "evaluation" / "fixtures" / "defective-policy-agents-local.md"
    copyfile(fixture, root / "AGENTS.local.md")
    (root / "AGENTS.md").write_text(
        "This repository adopts internal-v2-knowledge and the Artifact placement contract.\n",
        encoding="utf-8",
    )

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 1
    assert payload["status"] == "not-adopted"
    assert payload["policy_file"] == "AGENTS.local.md"


def test_assume_adopted_allows_preview_without_policy(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(
        root,
        "--assume-adopted",
        "--artifact",
        "issue",
        "--domain",
        "platform",
        "--slug",
        "x",
    )

    assert result.returncode == 0
    assert payload["status"] == "resolved"
    assert payload["layout_declared"] is False
    assert "preview" in " ".join(payload["warnings"]).lower()


def test_missing_policy_returns_not_adopted(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 1
    assert payload["status"] == "not-adopted"
    assert payload["policy_file"] is None
    assert "folders alone" in payload["owner_evidence"]


def test_spec_accepts_slug_as_feature_alias(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "spec",
        "--domain",
        "platform",
        "--slug",
        "Enable OAuth",
    )

    assert result.returncode == 0
    assert payload["destination"] == "domains/platform/specs/enable-oauth/spec.md"


def test_duplicate_project_name_is_ambiguous(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "a" / "projects" / "shared").mkdir(parents=True)
    (root / "domains" / "b" / "projects" / "shared").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "issue",
        "--project",
        "shared",
        "--slug",
        "x",
    )

    assert result.returncode == 1
    assert payload["status"] == "ambiguous"
    assert payload["candidates"] == [
        "domains/a/projects/shared",
        "domains/b/projects/shared",
    ]
    assert "domain" in payload["next_action"].lower()


def test_unique_project_name_resolves_without_domain(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "issue",
        "--project",
        "api",
        "--slug",
        "broken-login",
    )

    assert result.returncode == 0
    assert payload["destination"] == "domains/platform/projects/api/issues/broken-login.md"
    assert "platform" in payload["owner_evidence"]


def test_domain_with_projects_requires_project_for_work_artifact(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)
    (root / "domains" / "platform" / "projects" / "web").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "spec",
        "--domain",
        "platform",
        "--feature",
        "oauth",
    )

    assert result.returncode == 1
    assert payload["status"] == "ambiguous"
    assert payload["candidates"] == [
        "domains/platform/projects/api",
        "domains/platform/projects/web",
    ]


def test_explicit_project_scope_with_domain_lists_projects_without_domain_resolution(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)
    (root / "domains" / "platform" / "projects" / "web").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "issue",
        "--scope",
        "project",
        "--domain",
        "platform",
        "--slug",
        "x",
    )

    assert result.returncode == 1
    assert payload["status"] == "ambiguous"
    assert payload["scope_kind"] == "project"
    assert payload["candidates"] == [
        "domains/platform/projects/api",
        "domains/platform/projects/web",
    ]


@pytest.mark.parametrize(
    "owner_args",
    [
        ("--domain", "platform"),
        ("--project", "api"),
    ],
)
def test_root_scope_combined_with_owner_is_invalid(tmp_path: Path, owner_args: tuple[str, ...]) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "issue",
        "--scope",
        "root",
        *owner_args,
        "--slug",
        "x",
    )

    assert result.returncode == 1
    assert payload["status"] == "invalid"


@pytest.mark.parametrize("artifact", ["spec", "issue", "ticket"])
def test_work_artifact_rejects_root_scope(tmp_path: Path, artifact: str) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)
    extra = ["--scope", "root", "--feature", "oauth"]
    if artifact != "spec":
        extra.extend(["--slug", "x"])

    result, payload = _json(root, "--artifact", artifact, *extra)

    assert result.returncode == 1
    assert payload["status"] == "invalid"


def test_no_owner_is_ambiguous_with_candidates(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)
    (root / "domains" / "billing").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--slug", "x")

    assert result.returncode == 1
    assert payload["status"] == "ambiguous"
    assert set(payload["candidates"]) == {
        "domains/platform",
        "domains/billing",
    }


def test_single_domain_work_unit_resolves_for_issue(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--slug", "x")

    assert result.returncode == 0
    assert payload["destination"] == "domains/platform/issues/x.md"
    assert "sole work unit" in payload["owner_evidence"]


def test_glossary_or_adr_without_scope_remains_ambiguous(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    glossary_result, glossary = _json(root, "--artifact", "glossary")
    adr_result, adr = _json(root, "--artifact", "adr", "--slug", "choice")

    assert glossary_result.returncode == 1
    assert glossary["status"] == "ambiguous"
    assert adr_result.returncode == 1
    assert adr["status"] == "ambiguous"


@pytest.mark.parametrize("artifact", ["glossary", "adr"])
def test_domain_with_projects_includes_shared_domain_home_in_ambiguous_candidates(
    tmp_path: Path,
    artifact: str,
) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)
    extra = ["--slug", "choice"] if artifact == "adr" else []

    result, payload = _json(root, "--artifact", artifact, *extra)

    assert result.returncode == 1
    assert payload["status"] == "ambiguous"
    shared_home = (
        "domains/platform/GLOSSARY.md"
        if artifact == "glossary"
        else "domains/platform/docs/adr"
    )
    assert shared_home in payload["candidates"]


@pytest.mark.parametrize(
    ("filenames", "expected"),
    [
        (["001-old.md", "003-current.md"], "docs/adr/004-api-choice.md"),
        (["0001-old.md", "0007-current.md"], "docs/adr/0008-api-choice.md"),
        (["ADR-0001-old.md", "ADR-0042-current.md"], "docs/adr/ADR-0043-api-choice.md"),
        (["ADR-0001-old.md", "0002-new.md"], "docs/adr/ADR-0003-api-choice.md"),
    ],
)
def test_adr_numbering_preserves_width_and_prefix(tmp_path: Path, filenames: list[str], expected: str) -> None:
    root = _repo(tmp_path)
    target = root / "docs" / "adr"
    target.mkdir(parents=True)
    for filename in filenames:
        (target / filename).write_text("# Existing\n", encoding="utf-8")

    result, payload = _json(root, "--artifact", "adr", "--scope", "root", "--slug", "api-choice")

    assert result.returncode == 0
    assert payload["destination"] == expected
    assert payload["numbering"]["prefix"] == ("ADR-" if "ADR-" in expected else "")
    assert payload["numbering"]["number"] in {"004", "0008", "0043", "0003"}


def test_ticket_numbering_starts_at_01_and_increments(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)
    feature_dir = root / "tmp" / ".issues" / "platform" / "oauth"
    feature_dir.mkdir(parents=True)
    (feature_dir / "01-first.md").write_text("# First\n", encoding="utf-8")
    (feature_dir / "003-current.md").write_text("# Third\n", encoding="utf-8")

    result, payload = _json(
        root,
        "--artifact",
        "ticket",
        "--domain",
        "platform",
        "--feature",
        "oauth",
        "--slug",
        "enable-sso",
    )

    assert result.returncode == 0
    assert payload["destination"] == "tmp/.issues/platform/oauth/004-enable-sso.md"


def test_ticket_numbering_starts_at_01(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "ticket",
        "--domain",
        "platform",
        "--feature",
        "oauth",
        "--slug",
        "enable-sso",
    )

    assert result.returncode == 0
    assert payload["destination"] == "tmp/.issues/platform/oauth/01-enable-sso.md"


def test_explicit_tracker_hint_is_reported(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "AGENTS.local.md").write_text(
        "Adopts internal-v2-knowledge domains layout.\n"
        "The configured tracker is Jira; see docs/agents/issue-tracker.md.\n",
        encoding="utf-8",
    )
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(root, "--artifact", "issue", "--domain", "platform", "--slug", "x")

    assert result.returncode == 0
    hints = " ".join(payload["explicit_tracker_hints"]).lower()
    assert "jira" in hints
    assert "issue-tracker" in hints
    assert any("jira" in warning.lower() or "tracker" in warning.lower() for warning in payload["warnings"])


@pytest.mark.parametrize("field", ["..", "bad/name", "bad\\name"])
@pytest.mark.parametrize("artifact_option", ["--domain", "--project", "--feature", "--slug"])
def test_path_traversal_and_separators_are_rejected(
    tmp_path: Path,
    field: str,
    artifact_option: str,
) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result = _run(
        root,
        "--artifact",
        "issue",
        artifact_option,
        field,
    )

    assert result.returncode == 2
    assert "invalid" in result.stderr.lower() or "traversal" in result.stderr.lower()


def test_missing_required_arguments_exit_2(tmp_path: Path) -> None:
    root = _repo(tmp_path)

    missing_artifact = _run(root)
    missing_slug = _run(root, "--artifact", "issue")

    assert missing_artifact.returncode == 2
    assert missing_slug.returncode == 2


def test_missing_repo_root_exit_2(tmp_path: Path) -> None:
    missing = tmp_path / "missing"

    result = _run(missing, "--artifact", "glossary", "--scope", "root")

    assert result.returncode == 2
    assert "repo root" in result.stderr.lower()


@pytest.mark.parametrize("format_name", ["compact", "text"])
def test_compact_and_text_formats(tmp_path: Path, format_name: str) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result = _run(
        root,
        "--format",
        format_name,
        "--artifact",
        "issue",
        "--domain",
        "platform",
        "--slug",
        "x",
    )

    assert result.returncode == 0
    assert result.stderr == ""
    if format_name == "compact":
        payload = json.loads(result.stdout)
        assert set(payload) == {
            "status",
            "destination",
            "scope_kind",
            "owner_evidence",
            "policy_file",
            "warnings",
            "next_action",
        }
        assert result.stdout.endswith("\n")
        assert "\n" not in result.stdout.rstrip("\n")
    else:
        assert "resolved" in result.stdout.lower()
        assert "domains/platform/issues/x.md" in result.stdout


def test_json_format_is_pretty_and_full(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    result, payload = _json(
        root,
        "--artifact",
        "issue",
        "--domain",
        "platform",
        "--slug",
        "x",
    )

    assert result.returncode == 0
    assert "\n  " in result.stdout
    assert {"layout_declared", "explicit_tracker_hints", "numbering"} <= set(payload)


def test_debug_writes_only_to_stderr(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform" / "projects" / "api").mkdir(parents=True)

    result = _run(
        root,
        "--debug",
        "--format",
        "json",
        "--artifact",
        "issue",
        "--domain",
        "platform",
        "--project",
        "api",
        "--slug",
        "x",
    )

    assert result.returncode == 0
    json.loads(result.stdout)
    assert "AGENTS.local.md" in result.stderr
    assert "layout adoption" in result.stderr.lower()
    assert "domain" in result.stderr.lower()


def test_resolver_is_read_only(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "domains" / "platform").mkdir(parents=True)

    def fingerprint() -> dict[str, str]:
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(root.rglob("*"))
            if path.is_file()
        }

    before = fingerprint()
    result = _run(
        root,
        "--artifact",
        "ticket",
        "--domain",
        "platform",
        "--feature",
        "oauth",
        "--slug",
        "enable-sso",
    )
    after = fingerprint()

    assert result.returncode == 0
    assert before == after
