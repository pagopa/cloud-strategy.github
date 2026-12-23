from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE_ROOT = Path(__file__).resolve().parents[2]
GENERATOR_PATH = BUNDLE_ROOT / "tests" / "evaluation" / "generate_dataset.py"
VERIFY_VAULT_PATH = BUNDLE_ROOT / "scripts" / "verify_vault.py"


def _load_generator():
    spec = importlib.util.spec_from_file_location("internal_v2_generate_dataset", GENERATOR_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _file_fingerprint(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def test_generate_dataset_is_repeatable_complete_and_separated(tmp_path: Path) -> None:
    generator = _load_generator()

    first_documents = tmp_path / "first-documents"
    first_answers = tmp_path / "first-answers"
    manifest = generator.generate_dataset(first_documents, first_answers, seed=4107)

    second_documents = tmp_path / "second-documents"
    second_answers = tmp_path / "second-answers"
    generator.generate_dataset(second_documents, second_answers, seed=4107)

    assert manifest["seed"] == 4107
    assert manifest["heavy_projects"] == 30
    assert len([path for path in first_documents.glob("domains/*") if path.is_dir()]) == 31
    assert len(list(first_documents.glob("domains/*/projects/*"))) == 300
    assert len(list(first_documents.glob("domains/no-project-domain/notes/*.md"))) == 3000
    assert _file_fingerprint(first_documents) == _file_fingerprint(second_documents)
    assert _file_fingerprint(first_answers) == _file_fingerprint(second_answers)

    all_documents = "\n".join(
        path.read_text(encoding="utf-8")
        for path in first_documents.rglob("*.md")
    )
    assert "shared-project" in all_documents
    assert "$10,000.01" in all_documents
    assert "$10,000.02" in all_documents
    assert "revision 1" in all_documents
    assert "revision 2" in all_documents
    assert "conflict" in all_documents
    assert "missing answer" in all_documents

    answer_paths = {
        path.relative_to(first_answers).as_posix()
        for path in first_answers.rglob("*")
        if path.is_file()
    }
    assert "answers.json" in answer_paths
    assert not answer_paths.intersection(
        path.relative_to(first_documents).as_posix()
        for path in first_documents.rglob("*")
        if path.is_file()
    )
    payload = json.loads((first_answers / "answers.json").read_text(encoding="utf-8"))
    assert payload["ordinary"] and payload["ambiguous"] and payload["unanswerable"] and payload["multi_source"]
    assert payload["unanswerable"][0]["source"] == "domains/no-project-domain/notes/missing.md"
    ordinary_source = payload["ordinary"][0]["source"]
    assert ordinary_source.startswith("domains/")
    assert (first_documents / ordinary_source).is_file()


def test_generate_dataset_refuses_existing_destination_and_preserves_sentinel(tmp_path: Path) -> None:
    generator = _load_generator()
    documents = tmp_path / "existing-documents"
    answers = tmp_path / "new-answers"
    documents.mkdir()
    sentinel = documents / "sentinel.txt"
    sentinel.write_text("unchanged\n", encoding="utf-8")

    with pytest.raises(FileExistsError):
        generator.generate_dataset(documents, answers, seed=17)

    assert sentinel.read_text(encoding="utf-8") == "unchanged\n"
    assert not answers.exists()


def test_generate_dataset_refuses_answer_destination_when_documents_are_new(tmp_path: Path) -> None:
    generator = _load_generator()
    documents = tmp_path / "new-documents"
    answers = tmp_path / "existing-answers"
    answers.mkdir()

    with pytest.raises(FileExistsError):
        generator.generate_dataset(documents, answers, seed=23)

    assert not documents.exists()


def test_generate_dataset_refuses_symbolic_link_destinations(tmp_path: Path) -> None:
    generator = _load_generator()
    target = tmp_path / "target"
    target.mkdir()
    documents = tmp_path / "documents-link"
    documents.symlink_to(target, target_is_directory=True)
    answers = tmp_path / "new-answers"

    with pytest.raises(FileExistsError):
        generator.generate_dataset(documents, answers, seed=29)

    assert not answers.exists()
    assert list(target.iterdir()) == []


def test_generated_vault_verifies_and_heavy_projects_match_lifecycle(tmp_path: Path) -> None:
    generator = _load_generator()
    documents = tmp_path / "documents"
    answers = tmp_path / "answers"
    generator.generate_dataset(documents, answers, seed=4107)

    verifier = subprocess.run(
        [
            sys.executable,
            str(VERIFY_VAULT_PATH),
            str(documents),
            "--summary-only",
            "--format",
            "json",
            "--as-of",
            "2026-12-13",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert verifier.returncode == 0, verifier.stdout + verifier.stderr
    payload = json.loads(verifier.stdout)
    assert payload["total_findings"] == 0

    root_readme = (documents / "README.md").read_text(encoding="utf-8")
    for domain_index in range(1, 31):
        assert f"(domains/domain-{domain_index:02d}/README.md)" in root_readme
    assert "(domains/no-project-domain/README.md)" in root_readme

    root_agents = (documents / "AGENTS.md").read_text(encoding="utf-8")
    assert "reading order" in root_agents.lower()
    assert "where things go" in root_agents.lower()
    assert "duplicate" in root_agents.lower()
    assert "Artifact placement" in root_agents

    project_count = 0
    heavy_count = 0
    for domain_index in range(1, 31):
        domain = documents / "domains" / f"domain-{domain_index:02d}"
        domain_readme = (domain / "README.md").read_text(encoding="utf-8")
        projects = sorted((domain / "projects").glob("*"))
        assert len(projects) == 10

        if domain_index in (1, 2):
            assert "⚠ also in:" in domain_readme

        for project in projects:
            project_count += 1
            assert f"(projects/{project.name}/README.md)" in domain_readme
            project_text = (project / "README.md").read_text(encoding="utf-8")
            status_line = next(
                line for line in project_text.splitlines() if line.startswith("status:")
            )
            status = status_line.split(":", 1)[1].strip()
            assert status in {"active", "paused", "closed"}
            assert ((project / "NOW.md").is_file()) == (status == "active")

            if project.name == "shared-project" or project.name == f"d{domain_index:02d}-project-01":
                heavy_count += 1
                assert (project / "generated" / "summary.md").is_file()
                summary = (project / "generated" / "summary.md").read_text(encoding="utf-8")
                assert summary.startswith("<!-- Generated by generate_dataset.py; seed=")
                assert (project / "archive" / "legacy-note.md").is_file()
                assert (project / "docs" / "adr" / "0001-baseline.md").is_file()
                assert (project / "offers" / "_template" / "README.md").is_file()
                assert (project / "offers" / "vendor-01" / "sheet.md").is_file()

    assert project_count == 300
    assert heavy_count == 30

    no_project = documents / "domains" / "no-project-domain"
    no_project_readme = (no_project / "README.md").read_text(encoding="utf-8")
    assert "status: active" in no_project_readme
    assert (no_project / "NOW.md").is_file()


@pytest.mark.parametrize("scale", [5, 10])
def test_resume_history_keeps_decision_discoverable_at_scale(tmp_path: Path, scale: int) -> None:
    root = tmp_path / "vault"
    _load_generator().generate_resume_history(root, scale=scale)
    unit = root / "domains" / "training"
    history = unit / "history"
    assert len(list(history.glob("record-*.md"))) == scale * 60
    assert "history/decision.md" in (unit / "NOW.md").read_text()
    assert "45 minutes" in (history / "decision.md").read_text()
    assert "90 minutes" in (history / "draft.md").read_text()
    result = subprocess.run(
        [sys.executable, str(VERIFY_VAULT_PATH), str(root)], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout
    with pytest.raises(FileExistsError):
        _load_generator().generate_resume_history(root, scale=scale)
