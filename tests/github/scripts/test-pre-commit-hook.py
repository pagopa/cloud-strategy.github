from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
HOOK = REPOSITORY_ROOT / ".github/hooks/pre-commit"


@pytest.mark.parametrize(
    ("runner_status", "committed", "message"),
    [
        (0, True, "run --hook-stage pre-commit"),
        (1, False, "run --hook-stage pre-commit"),
        (None, True, "pre-commit is not installed"),
    ],
    ids=["checks-pass", "checks-fail", "runner-missing"],
)
def test_commit_follows_the_pre_commit_result(
    tmp_path: Path, runner_status: int | None, committed: bool, message: str
) -> None:
    tools = tmp_path / "bin"
    tools.mkdir()
    for name in ("bash", "git"):
        executable = shutil.which(name)
        assert executable is not None
        (tools / name).symlink_to(executable)
    if runner_status is not None:
        runner = tools / "pre-commit"
        runner.write_text(
            f'#!/usr/bin/env bash\necho "$@" >&2\nexit {runner_status}\n',
            encoding="utf-8",
        )
        runner.chmod(0o755)

    repository = tmp_path / "repository"
    hooks = repository / ".github/hooks"
    hooks.mkdir(parents=True)
    shutil.copy2(HOOK, hooks / HOOK.name)
    environment = {
        "PATH": str(tools),
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    git = [
        str(tools / "git"),
        "-c",
        "core.hooksPath=.github/hooks",
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.com",
    ]
    subprocess.run([*git, "init", "-q"], cwd=repository, env=environment, check=True)

    result = subprocess.run(
        [*git, "commit", "--allow-empty", "-qm", "Test"],
        cwd=repository,
        env=environment,
        check=False,
        text=True,
        capture_output=True,
    )

    assert (result.returncode == 0) is committed
    assert message in result.stderr
