from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest


BUNDLE_ROOT = Path(__file__).resolve().parents[2]
GENERATOR_PATH = BUNDLE_ROOT / "tests" / "evaluation" / "generate_dataset.py"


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
