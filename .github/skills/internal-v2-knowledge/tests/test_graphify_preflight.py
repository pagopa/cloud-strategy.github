import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
SKILL_DIR = REPO_ROOT / ".github" / "skills" / "internal-v2-knowledge"
SCRIPT = SKILL_DIR / "scripts" / "graphify_preflight.py"
LLM_WARNING = (
    "WARNING: Running Graphify on Markdown notes sends note text to a language "
    "model. Review the effective file list below before running Graphify manually. "
    "Never use Obsidian export."
)


@pytest.fixture
def vault():
    # Put pytest data under the repository rather than /tmp or /var/tmp.
    root = REPO_ROOT / ".pytest-graphify-preflight"
    root.mkdir(exist_ok=True)
    case = Path(tempfile.mkdtemp(prefix="case-", dir=str(root)))
    yield case
    # Cleanup is intentionally local and reversible.
    shutil.rmtree(case)
    try:
        root.rmdir()
    except OSError:
        pass


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def make_vault_layout(vault: Path) -> Path:
    write(vault / "AGENTS.md", "# Vault\n")
    (vault / "domains").mkdir(parents=True)
    return vault


def complete_graphifyignore(unit: Path, extra: str = "") -> Path:
    text = (
        "generated/\n"
        "archive/\n"
        "graphify-out/\n"
        "tmp/\n"
    )
    if extra:
        text += extra
    return write(unit / ".graphifyignore", text)


def run_preflight(work_unit: Path, *args: str, vault_root: Path | None = None):
    command = [sys.executable, str(SCRIPT), str(work_unit), "--format", "json"]
    if vault_root is not None:
        command.extend(["--vault-root", str(vault_root)])
    command.extend(args)
    return subprocess.run(
        command,
        cwd=str(work_unit if work_unit.exists() else work_unit.parent),
        text=True,
        capture_output=True,
        check=False,
    )


def payload(result):
    assert result.stdout.strip(), result.stderr
    return json.loads(result.stdout)


def assert_codes(payload_obj, *codes):
    assert {item["code"] for item in payload_obj["blockers"]} >= set(codes)


def snapshot_tree(root: Path):
    result = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[rel] = ("symlink", str(path.readlink()))
        elif path.is_file():
            result[rel] = ("file", path.read_bytes())
        else:
            result[rel] = ("dir", None)
    return result


def test_valid_project_work_unit(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "README.md", "# Planning\n")
    write(unit / "evaluation" / "notes.md", "# Notes\n")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 0
    assert data["status"] == "ready"
    assert data["llm_warning"] == LLM_WARNING
    assert data["work_unit"] == "domains/strategy/projects/planning"
    assert data["work_unit_kind"] == "project"
    assert data["graphifyignore_exists"] is True
    assert data["blockers"] == []
    assert data["warnings"] == []
    assert data["total_selected"] == 2
    assert data["shown_selected"] == 2
    assert data["truncated"] is False
    assert data["selected_files"] == ["README.md", "evaluation/notes.md"]
    assert data["selected_by_dir"] == {"." : 1, "evaluation": 1}


def test_valid_domain_without_projects(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "platform"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "README.md", "# Platform\n")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 0
    assert data["status"] == "ready"
    assert data["work_unit"] == "domains/platform"
    assert data["work_unit_kind"] == "domain-work-unit"


def test_blocked_on_repository_root(vault):
    make_vault_layout(vault)

    result = run_preflight(vault)
    data = payload(result)

    assert result.returncode == 1
    assert data["status"] == "blocked"
    assert data["work_unit"] == "."
    assert data["work_unit_kind"] == "invalid"
    assert_codes(data, "invalid-work-unit")
    assert "missing-graphifyignore" not in {
        item["code"] for item in data["blockers"]
    }


def test_blocked_on_domain_with_projects(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy"
    (unit / "projects").mkdir(parents=True)

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert data["work_unit_kind"] == "invalid"
    assert_codes(data, "invalid-work-unit")
    assert "missing-graphifyignore" not in {
        item["code"] for item in data["blockers"]
    }


def test_defective_graphifyignore_fixture_blocks(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    fixture = (
        SKILL_DIR
        / "tests"
        / "evaluation"
        / "fixtures"
        / "defective-graphifyignore.txt"
    )
    write(unit / ".graphifyignore", fixture.read_text(encoding="utf-8"))

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    codes = {item["code"] for item in data["blockers"]}
    assert codes & {"incomplete-graphifyignore", "excluded-folder-leaked"}


def test_blocked_on_missing_graphifyignore(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    write(unit / "README.md")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert data["graphifyignore_exists"] is False
    assert_codes(data, "missing-graphifyignore")


def test_blocked_on_incomplete_graphifyignore(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    write(unit / ".graphifyignore", "generated/\narchive/\n")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "incomplete-graphifyignore")
    incomplete = next(
        item for item in data["blockers"]
        if item["code"] == "incomplete-graphifyignore"
    )
    assert "graphify-out/" in incomplete["paths"]
    assert "tmp/" in incomplete["paths"]


@pytest.mark.parametrize(
    ("folder", "filename", "extra"),
    [
        ("generated", "generated/report.md", "!generated/**\n"),
        ("archive", "archive/report.md", "!archive/**\n"),
        ("data", "data/export.db", ""),
    ],
)
def test_blocked_on_leaked_forbidden_folder(vault, folder, filename, extra):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit, extra)
    write(unit / filename)

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "excluded-folder-leaked")
    leak = next(
        item for item in data["blockers"]
        if item["code"] == "excluded-folder-leaked"
    )
    assert filename in leak["paths"]


@pytest.mark.parametrize(("filename", "relative"), [
    ("data/export.csv", "data/export.csv"),
    ("notes/export.toml", "notes/export.toml"),
])
def test_blocked_on_leaked_raw_data_file(vault, filename, relative):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / filename)

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "raw-data-file-leaked")
    leak = next(
        item for item in data["blockers"]
        if item["code"] == "raw-data-file-leaked"
    )
    assert relative in leak["paths"]


def test_blocked_on_confidential_extra_pattern(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "offers" / "terms.md")

    result = run_preflight(unit, "--confidential", "offers/")
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "confidential-leaked")
    leak = next(
        item for item in data["blockers"]
        if item["code"] == "confidential-leaked"
    )
    assert "offers/terms.md" in leak["paths"]


@pytest.mark.parametrize("folder", ["confidential", "private", "secrets"])
def test_blocked_on_default_confidential_folder(vault, folder):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / folder / "note.md")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "confidential-leaked")


def test_negation_reincludes_generated_and_blocks(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit, "!generated/report.md\n")
    write(unit / "generated" / "report.md")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 1
    assert_codes(data, "excluded-folder-leaked")
    assert "generated/report.md" in data["selected_files"]


def test_ancestor_graphifyignore_hides_normal_markdown(vault):
    make_vault_layout(vault)
    write(vault / ".graphifyignore", "*.md\n")
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "README.md")

    result = run_preflight(unit)
    data = payload(result)

    assert result.returncode == 0
    assert data["total_selected"] == 0
    warning = next(
        item for item in data["warnings"]
        if item["code"] == "ancestor-ignore-hides-files"
    )
    assert "README.md" in warning["paths"]


def test_max_files_and_list_all(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    for name in ["alpha.md", "beta.md", "gamma.md"]:
        write(unit / name)
    for name in ["one.md", "two.md"]:
        write(unit / "evaluation" / name)

    capped = run_preflight(unit, "--max-files", "2")
    capped_data = payload(capped)
    assert capped_data["total_selected"] == 5
    assert capped_data["shown_selected"] == 2
    assert capped_data["truncated"] is True
    assert capped_data["selected_files"] == ["alpha.md", "beta.md"]
    assert capped_data["selected_by_dir"] == {".": 3, "evaluation": 2}

    all_files = run_preflight(unit, "--max-files", "1", "--list-all")
    all_data = payload(all_files)
    assert all_data["shown_selected"] == 5
    assert all_data["truncated"] is False
    assert all_data["selected_files"] == [
        "alpha.md",
        "beta.md",
        "evaluation/one.md",
        "evaluation/two.md",
        "gamma.md",
    ]


@pytest.mark.parametrize("format_name", ["compact", "json", "text"])
def test_output_formats(vault, format_name):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "README.md")

    command = [
        sys.executable,
        str(SCRIPT),
        str(unit),
        "--format",
        format_name,
        "--vault-root",
        str(vault),
    ]
    result = subprocess.run(
        command,
        cwd=str(unit),
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    if format_name in {"compact", "json"}:
        data = json.loads(result.stdout)
        assert data["llm_warning"] == LLM_WARNING
        if format_name == "compact":
            assert "\n" not in result.stdout.strip()
            assert '", "' not in result.stdout
    else:
        assert "GRAPHIFY PREFLIGHT" in result.stdout
        assert LLM_WARNING in result.stdout
        assert "BLOCKERS" in result.stdout
        assert "WARNINGS" in result.stdout
        assert "SELECTED FILES" in result.stdout


def test_debug_goes_to_stderr_only(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    write(unit / ".gitignore", "*.tmp\n")
    complete_graphifyignore(unit)
    write(unit / "README.md")
    write(unit / "draft.tmp")

    command = [
        sys.executable,
        str(SCRIPT),
        str(unit),
        "--format",
        "json",
        "--debug",
    ]
    result = subprocess.run(
        command,
        cwd=str(unit),
        text=True,
        capture_output=True,
        check=False,
    )

    data = json.loads(result.stdout)
    assert data["status"] == "ready"
    assert "GRAPHIFY PREFLIGHT DEBUG" in result.stderr
    assert "vault root" in result.stderr
    assert "VCS ceiling" in result.stderr
    assert "work-unit classification" in result.stderr
    assert ".gitignore" in result.stderr
    assert ".graphifyignore" in result.stderr
    assert "INCLUDED" in result.stderr
    assert "EXCLUDED" in result.stderr


def test_negative_max_files_is_cli_error(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy"
    unit.mkdir(parents=True)

    result = run_preflight(unit, "--max-files", "-1")

    assert result.returncode == 2
    assert result.stdout == ""
    assert "error:" in result.stderr


def test_script_never_modifies_work_unit(vault):
    make_vault_layout(vault)
    unit = vault / "domains" / "strategy" / "projects" / "planning"
    unit.mkdir(parents=True)
    complete_graphifyignore(unit)
    write(unit / "README.md", "# Original\n")
    write(unit / "evaluation" / "note.md", "unchanged\n")
    before = snapshot_tree(vault)

    result = run_preflight(unit)

    assert result.returncode == 0
    assert snapshot_tree(vault) == before
