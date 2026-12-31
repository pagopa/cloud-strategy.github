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
PACKAGE_ACTION = yaml_blocks("composite-action.md")[1]
ACTION = named_steps(PACKAGE_ACTION["runs"]["steps"])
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


PACKAGE_NAME = "source\nEXTRA=1"


def test_package_archives_directory_with_newline_in_name(tmp_path: Path) -> None:
    write_tree(tmp_path / PACKAGE_NAME, FILES)
    write_tree(tmp_path / "source", {"wrong.txt": "x\n"})
    (tmp_path / "runner-temp").mkdir()
    env_file = tmp_path / "github-env"
    env = {"GITHUB_ENV": str(env_file), "GITHUB_OUTPUT": str(tmp_path / "output")}
    for step in ACTION.values():
        inputs = {
            name: value.replace("${{ inputs.source-directory }}", PACKAGE_NAME)
            for name, value in step.get("env", {}).items()
        }
        result = run_step(step, tmp_path, **env, **inputs)
        assert result.returncode == 0, result.stderr
        # The runner reads one NAME=value pair per line.
        if env_file.exists():
            lines = env_file.read_text(encoding="utf-8").splitlines()
            env.update(line.split("=", 1) for line in lines)
    write_tree(tmp_path / FIXTURE, FILES)
    name, archive = (tmp_path / "output").read_text(encoding="utf-8").split("=", 1)
    # The action must expose the same name that the step wrote.
    declared = PACKAGE_ACTION["outputs"]["archive-path"]["value"]
    assert declared == f"${{{{ steps.bundle.outputs.{name} }}}}"
    result = assert_archive(tmp_path, Path(archive.strip()))
    assert result.returncode == 0, result.stdout + result.stderr


def test_minimal_action_rejects_blank_target(tmp_path: Path) -> None:
    step = yaml_blocks("composite-action.md")[0]["runs"]["steps"][0]
    assert run_step(step, tmp_path, TARGET="staging").returncode == 0
    assert run_step(step, tmp_path, TARGET=" \t\n").returncode != 0


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    # Glob characters in the workspace path must not act as a pattern.
    root = tmp_path / "repo[1]"
    (root / "services/api").mkdir(parents=True)
    (root / "other/services/api").mkdir(parents=True)
    (root / "line\nEXTRA=1").mkdir()
    (tmp_path / "repo[1]-other").mkdir()
    (root / "inside").symlink_to("services/api")
    (root / "outside").symlink_to("../repo[1]-other")
    (root / "newline").symlink_to("line\nEXTRA=1")
    return root


def normalize(workspace: Path, directory: str) -> tuple[bool, str]:
    output = workspace.parent / "output"
    output.write_text("", encoding="utf-8")
    job = yaml_blocks("workflow-patterns.md")[1]["jobs"]["validate"]
    steps = named_steps(job["steps"])
    step = steps["Normalize caller input"]
    env = {
        name: value.replace("${{ inputs.working-directory }}", directory)
        for name, value in step["env"].items()
    }
    result = run_step(step, workspace, GITHUB_OUTPUT=str(output), CDPATH="other", **env)
    written = output.read_text(encoding="utf-8")
    if result.returncode == 0:
        # The validation step must run in the directory that this step wrote.
        reference = f"${{{{ steps.{step['id']}.outputs.{written.split('=')[0]} }}}}"
        assert steps["Run validation"]["working-directory"] == reference
    return result.returncode == 0, written


def test_reusable_workflow_normalizes_directory(workspace: Path) -> None:
    assert normalize(workspace, ".") == (True, "working-directory=.\n")
    for directory in ("services/api", "services/../services//api/", "inside"):
        expected = (True, "working-directory=./services/api\n")
        assert normalize(workspace, directory) == expected


@pytest.mark.parametrize(
    "directory", ["../../../", "../repo[1]-other", "outside", "newline"]
)
def test_reusable_workflow_rejects_directory(workspace: Path, directory: str) -> None:
    assert normalize(workspace, directory) == (False, "")


def test_pre_commit_uses_restored_cache(tmp_path: Path) -> None:
    restore, use = yaml_blocks("caching-and-artifacts.md")[1]
    runner_temp = str(tmp_path / "runner-temp")
    # Stand-in for pre-commit: it resolves its store directory the same way.
    command = tmp_path / "bin" / "pre-commit"
    write_tree(
        command.parent,
        {
            command.name: "#!/usr/bin/env bash\n"
            'store="${PRE_COMMIT_HOME:-$HOME/.cache/pre-commit}"\n'
            '[[ "$*" == "run "*--all-files* ]] && mkdir -p "$store" && touch "$store/db.db"\n'
        },
    )
    command.chmod(0o755)
    env = {
        name: value.replace("${{ runner.temp }}", runner_temp)
        for name, value in use["env"].items()
    }
    env |= {"HOME": str(tmp_path), "PATH": f"{command.parent}:{os.environ['PATH']}"}
    env.setdefault("PRE_COMMIT_HOME", "")
    result = run_step(use, tmp_path, **env)
    assert result.returncode == 0, result.stderr
    cache = restore["with"]["path"].replace("${{ runner.temp }}", runner_temp)
    assert (Path(cache) / "db.db").is_file()
