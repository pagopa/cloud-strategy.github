import os
import re
import subprocess
import sys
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


def test_entrypoint_template_returns_exit_codes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (template,) = python_blocks(REFERENCES / "layout-and-templates.md")
    namespace: dict[str, object] = {"__name__": "entrypoint_template"}
    exec(template, namespace)

    monkeypatch.setattr(sys, "argv", ["tool", "--target", "demo"])
    assert namespace["main"]() == 0

    monkeypatch.setattr(sys, "argv", ["tool"])
    with pytest.raises(SystemExit) as missing_argument:
        namespace["main"]()
    assert missing_argument.value.code == 2


def test_entrypoint_accepts_explicit_arguments_without_changing_process_argv() -> None:
    (template,) = python_blocks(REFERENCES / "layout-and-templates.md")
    namespace: dict[str, object] = {"__name__": "entrypoint_template"}
    exec(template, namespace)
    original_argv = sys.argv.copy()

    assert namespace["main"](["--target", "demo"]) == 0
    assert sys.argv == original_argv
    with pytest.raises(SystemExit) as missing_argument:
        namespace["main"]([])
    assert missing_argument.value.code == 2


@pytest.mark.parametrize(
    "defect",
    [
        None,
        ("return 0 if args.target else 1", "return 0"),
        ("raise SystemExit(main())", "main()"),
        ("raise SystemExit(main())", "raise RuntimeError(main())"),
    ],
    ids=["valid", "wrong-result", "status-dropped", "wrong-exception"],
)
def test_published_cli_recipe_detects_exit_defects(
    tmp_path: Path, defect: tuple[str, str] | None
) -> None:
    (contract,) = python_blocks(REFERENCES / "layout-and-templates.md")
    (recipe,) = python_blocks(REFERENCES / "testing.md")
    if defect:
        assert defect[0] in contract
        contract = contract.replace(*defect)
    (tmp_path / "cli.py").write_text(contract, encoding="utf-8")
    (tmp_path / "test_cli.py").write_text(recipe, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "test_cli.py"],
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
    assert result.returncode == (1 if defect else 0), result.stdout + result.stderr
    if defect:
        assert "FAILED" in result.stdout, result.stdout


def test_launcher_finds_its_script_when_cdpath_is_set(tmp_path: Path) -> None:
    text = (REFERENCES / "layout-and-templates.md").read_text(encoding="utf-8")
    (launcher,) = [
        block
        for block in re.findall(r"```bash\n(.*?)```", text, re.DOTALL)
        if "SCRIPT_DIR" in block
    ]
    tools = tmp_path / "tools"
    tools.mkdir()
    (tools / "run.sh").write_text(
        launcher.replace("{script_name}", "echo_args"), encoding="utf-8"
    )
    (tools / "echo_args.py").write_text(
        "import sys\nprint(sys.argv[1:])\n", encoding="utf-8"
    )
    result = subprocess.run(
        ["/bin/bash", "tools/run.sh", "a b"],
        cwd=tmp_path,
        env={"PATH": os.defpath, "PYTHON_BIN": sys.executable, "CDPATH": "."},
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert (result.returncode, result.stdout) == (0, "['a b']\n"), result.stderr


REPORTER_DRIVER = """
import sys

try:
    import rich
except ModuleNotFoundError:
    # The test environment has no Rich package, but pip bundles a copy.
    import pip._vendor.rich as rich

    sys.modules["rich"] = rich

from reporter import ExecutionReporter

reporter = ExecutionReporter(unicode_output=False, no_color="plain" in sys.argv)
reporter.state("failed", category="lint", selector="a.py", index=1, total=1)
reporter.diagnostics("a.py", ["bug"], raw_output="caff\\u00e8".encode())
reporter.summary(
    status="failed",
    counts={"failed": 1},
    failures_by_scope={"lint": ["a.py:bug:1"]},
    produced_files=[],
    next_action=None,
)
"""


@pytest.mark.parametrize(
    ("arguments", "extra"), [(["plain"], {}), ([], {"NO_COLOR": "1"})]
)
def test_reporter_writes_plain_text_on_request(
    tmp_path: Path, arguments: list[str], extra: dict[str, str]
) -> None:
    (reporter,) = python_blocks(REFERENCES / "reporting.md")
    (tmp_path / "reporter.py").write_text(reporter, encoding="utf-8")
    (tmp_path / "driver.py").write_text(REPORTER_DRIVER, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "driver.py", *arguments],
        cwd=tmp_path,
        env={
            "PATH": os.defpath,
            "TERM": "xterm-256color",
            "FORCE_COLOR": "1",
            "PYTHONIOENCODING": "ascii",
        }
        | extra,
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert result.returncode == 0, result.stderr
    assert "\x1b" not in result.stdout
    assert "failed [1/1]" in result.stdout
    assert "a.py:bug:1" in result.stdout
    assert "caff\\xc3\\xa8" in result.stdout
