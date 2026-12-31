import json
import logging
import os
import re
import subprocess
import sys
from dataclasses import is_dataclass
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1]
REFERENCES = BUNDLE / "references"
PYTHON_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


def python_blocks(path: Path) -> list[str]:
    return PYTHON_BLOCK.findall(path.read_text(encoding="utf-8"))


REFERENCES_WITH_PYTHON = sorted(
    path for path in REFERENCES.glob("*.md") if python_blocks(path)
)


def test_some_reference_contains_python_examples() -> None:
    assert REFERENCES_WITH_PYTHON


@pytest.mark.parametrize("path", REFERENCES_WITH_PYTHON, ids=lambda p: p.name)
def test_reference_python_examples_compile(path: Path) -> None:
    for index, block in enumerate(python_blocks(path)):
        compile(block, f"{path.name}[{index}]", "exec")


@pytest.mark.parametrize(("locked", "expected"), [(False, "active"), (True, "locked")])
def test_account_example_resolves_real_state(locked: bool, expected: str) -> None:
    contract, _ = python_blocks(REFERENCES / "examples.md")
    namespace = {"__name__": "account_status"}
    exec(contract, namespace)
    account = namespace["AccountId"]("demo")
    status = namespace["resolve_account_state"](account, locked)
    assert (status.account_id.value, status.state) == ("demo", expected)


@pytest.mark.parametrize("value", ["", " ", "\t\n"])
def test_account_example_rejects_blank_identifiers(value: str) -> None:
    contract, _ = python_blocks(REFERENCES / "examples.md")
    namespace = {"__name__": "account_status"}
    exec(contract, namespace)
    with pytest.raises(ValueError):
        namespace["AccountId"](value)


@pytest.mark.parametrize("defect", [None, "locked", "validation"])
def test_published_account_tests_detect_defects(
    tmp_path: Path, defect: str | None
) -> None:
    contract, tests = python_blocks(REFERENCES / "examples.md")
    if defect == "locked":
        contract += (
            "\nresolve_account_state = "
            'lambda account_id, is_locked: AccountStatus(account_id, "locked")\n'
        )
    elif defect == "validation":
        contract += "\nAccountId.__post_init__ = lambda self: None\n"
    (tmp_path / "account_status.py").write_text(contract, encoding="utf-8")
    (tmp_path / "test_account.py").write_text(tests, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "test_account.py"],
        cwd=tmp_path,
        env={
            "PATH": os.defpath,
            "HOME": str(tmp_path),
            "LC_ALL": "C",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert result.returncode == (0 if defect is None else 1), (
        result.stdout + result.stderr
    )
    if defect is not None:
        assert "FAILED" in result.stdout, result.stdout


@pytest.mark.parametrize(
    ("source", "written", "imported", "skipped"),
    [
        pytest.param("only\n", "only\n", 1, 0, id="no-blank-line"),
        pytest.param(" b \n \t\n\na\na\n", " b \na\na\n", 3, 2, id="blank-lines"),
    ],
)
def test_logging_example_counts_real_records(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    source: str,
    written: str,
    imported: int,
    skipped: int,
) -> None:
    namespace: dict[str, object] = {"__name__": "logging_example"}
    exec(python_blocks(REFERENCES / "logging-and-reporting.md")[0], namespace)
    source_path, output_path = tmp_path / "in.txt", tmp_path / "out.txt"
    source_path.write_text(source, encoding="utf-8")

    with caplog.at_level(logging.INFO):
        summary = namespace["import_records"](source_path, output_path)

    assert (summary.imported_count, summary.skipped_count) == (imported, skipped)
    assert output_path.read_text(encoding="utf-8") == written
    completed = caplog.records[-1]
    assert completed.message == "records_import_completed"
    assert (completed.imported_count, completed.skipped_count) == (imported, skipped)


def test_logging_example_adapters_honor_the_reporter_protocol(tmp_path: Path) -> None:
    namespace: dict[str, object] = {"__name__": "logging_example"}
    exec("\n\n".join(python_blocks(REFERENCES / "logging-and-reporting.md")), namespace)

    source_path, output_path = tmp_path / "in.txt", tmp_path / "out.txt"
    source_path.write_text("first\n\nsecond\n", encoding="utf-8")
    summary = namespace["import_records"](source_path, output_path)
    assert is_dataclass(summary)

    calls: list[dict[str, object]] = []

    class RecordingReporter:
        def summary(self, *, status, counts, produced_files) -> None:
            calls.append(
                {"status": status, "counts": counts, "produced_files": produced_files}
            )

    namespace["render_human_summary"](summary, RecordingReporter())
    assert calls == [
        {
            "status": "completed",
            "counts": {"imported": 2, "skipped": 1},
            "produced_files": [output_path],
        }
    ]

    payload = namespace["summary_to_json"](summary)
    assert json.loads(json.dumps(payload)) == {
        "imported_count": 2,
        "skipped_count": 1,
        "output_path": output_path.as_posix(),
    }
