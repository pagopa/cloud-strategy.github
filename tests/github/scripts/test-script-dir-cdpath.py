import os
import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
DIRECTORY_CAPTURE = re.compile(
    r'^(?P<name>\w+)="\$\(cd .*(?:BASH_SOURCE|\$0|SOURCE).*\)"$', re.MULTILINE
)
IMPORTED_SKILL = re.compile(r"\.github/skills/(?!internal-|local-)")


def tracked_scripts() -> list[str]:
    paths = subprocess.run(
        ["git", "ls-files", "-z", "*.sh", ".github/hooks"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\0")
    return [
        path
        for path in paths
        if not IMPORTED_SKILL.match(path)
        and (REPO_ROOT / path).is_file()
        and DIRECTORY_CAPTURE.search((REPO_ROOT / path).read_text(encoding="utf-8"))
    ]


@pytest.mark.parametrize("path", tracked_scripts())
def test_script_finds_its_directory_when_cdpath_is_exported(
    path: str, tmp_path: Path
) -> None:
    # An exported CDPATH makes `cd` print its target inside the substitution.
    source = (REPO_ROOT / path).read_text(encoding="utf-8")
    capture = DIRECTORY_CAPTURE.search(source)
    assert capture
    script = tmp_path / "area" / "script.sh"
    script.parent.mkdir()
    script.write_text(
        f"{source[: capture.end()]}\nprintf '%s' \"${capture['name']}\"\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", "area/script.sh"],
        cwd=tmp_path,
        env={**os.environ, "CDPATH": "."},
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )

    assert Path(result.stdout).resolve() == script.parent.resolve()
