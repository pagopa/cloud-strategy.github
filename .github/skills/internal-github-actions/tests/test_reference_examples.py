import os
import re
import subprocess
from pathlib import Path
from textwrap import dedent

import pytest
import yaml

REFERENCES = Path(__file__).resolve().parents[1] / "references"
YAML_BLOCK = re.compile(r"^( *)```yaml\n(.*?)^\1```$", re.DOTALL | re.MULTILINE)
FILES = {"a.txt": "a\n", ".hidden": "h\n", "nested/b c.txt": "b\n"}


def yaml_blocks(name: str) -> list[dict]:
    text = (REFERENCES / name).read_text(encoding="utf-8")
    return [yaml.safe_load(dedent(body)) for _, body in YAML_BLOCK.findall(text)]


def named_steps(steps: list[dict]) -> dict[str, dict]:
    return {step["name"]: step for step in steps}


SMOKE = named_steps(yaml_blocks("composite-release.md")[0]["jobs"]["smoke"]["steps"])
ACTION = named_steps(yaml_blocks("composite-action.md")[1]["runs"]["steps"])
FIXTURE = SMOKE["Run local action"]["with"]["source-directory"]


def run_step(step: dict, workspace: Path, **env: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "-c", step["run"]],
        cwd=workspace,
        env={**os.environ, "RUNNER_TEMP": str(workspace / "runner-temp"), **env},
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )


def write_tree(root: Path, files: dict[str, str]) -> None:
    root.mkdir(parents=True)
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(content, encoding="utf-8")


def package(workspace: Path, fixture: dict[str, str], packaged: dict[str, str]) -> Path:
    archive = workspace / "runner-temp" / "source.tgz"
    archive.parent.mkdir()
    write_tree(workspace / FIXTURE, fixture)
    write_tree(workspace / "packaged", packaged)
    result = run_step(
        ACTION["Create archive"],
        workspace,
        ARCHIVE_PATH=str(archive),
        SOURCE_DIRECTORY="packaged",
    )
    assert result.returncode == 0, result.stderr
    return archive


def assert_archive(workspace: Path, archive: Path) -> subprocess.CompletedProcess:
    step = SMOKE["Assert archive output"]
    return run_step(step, workspace, ARCHIVE_PATH=str(archive))


def test_smoke_accepts_complete_archive(tmp_path: Path) -> None:
    archive = package(tmp_path, FILES, FILES)
    for _ in range(2):
        result = assert_archive(tmp_path, archive)
        assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("packaged", "reported"),
    [
        pytest.param({}, "a.txt", id="empty-archive"),
        pytest.param(
            {"a.txt": "a\n", "nested/b c.txt": "b\n"}, ".hidden", id="missing-file"
        ),
        pytest.param({**FILES, "extra.txt": "x\n"}, "extra.txt", id="extra-file"),
        pytest.param({**FILES, "nested/b c.txt": "x\n"}, "b c.txt", id="changed-file"),
    ],
)
def test_smoke_reports_archive_difference(
    tmp_path: Path, packaged: dict[str, str], reported: str
) -> None:
    result = assert_archive(tmp_path, package(tmp_path, FILES, packaged))
    assert result.returncode != 0
    assert reported in result.stdout


def test_smoke_rejects_empty_fixture(tmp_path: Path) -> None:
    assert assert_archive(tmp_path, package(tmp_path, {}, {})).returncode != 0


def test_smoke_rejects_missing_fixture(tmp_path: Path) -> None:
    archive = package(tmp_path, FILES, FILES)
    (tmp_path / FIXTURE).rename(tmp_path / "moved")
    assert assert_archive(tmp_path, archive).returncode != 0


def test_smoke_rejects_missing_archive(tmp_path: Path) -> None:
    archive = package(tmp_path, FILES, FILES)
    archive.unlink()
    assert assert_archive(tmp_path, archive).returncode != 0


def test_smoke_rejects_truncated_archive(tmp_path: Path) -> None:
    archive = package(tmp_path, FILES, FILES)
    content = archive.read_bytes()
    archive.write_bytes(content[: len(content) // 2])
    assert assert_archive(tmp_path, archive).returncode != 0
