"""Execute published recipes against working and known defective shell targets."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("variant", "extra"),
    [("valid", ""), ("defective", ""), ("valid", "\nshopt -s nullglob\n")],
)
def test_recipe_detects_real_shell_defects(
    tmp_path: Path, variant: str, extra: str
) -> None:
    reference = (BUNDLE / "references/testing.md").read_text(encoding="utf-8")
    (recipe,) = re.findall(r"```python\n(.*?)```", reference, re.DOTALL)
    (tmp_path / "test_recipe.py").write_text(recipe, encoding="utf-8")
    fixture = BUNDLE / f"tests/evaluation/fixtures/list-files-{variant}.bash"
    target = tmp_path / "helper.bash"
    target.write_bytes(fixture.read_bytes() + extra.encode())
    target.chmod(0o755)
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "test_recipe", "-v"],
        cwd=tmp_path,
        env={"PATH": os.defpath, "HOME": str(tmp_path), "LC_ALL": "C"},
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    if variant == "valid" and not extra:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 1, result.stderr
        assert "FAIL:" in result.stderr, result.stderr


def test_safe_library_example_leaves_the_caller_unchanged(tmp_path: Path) -> None:
    text = (BUNDLE / "references/review-anti-patterns.md").read_text(encoding="utf-8")
    (library,) = re.findall(r"```bash\n(.*?)```", text, re.DOTALL)
    (tmp_path / "library.bash").write_text(library, encoding="utf-8")
    (tmp_path / "data").mkdir()
    caller = """. ./library.bash
process_directory data one && process_directory data two
process_directory data || echo "refused"
pwd -P
"""
    result = subprocess.run(
        ["/bin/bash", "-c", caller],
        cwd=tmp_path,
        # A relative CDPATH makes a plain cd print the directory it enters.
        env={"PATH": os.defpath, "HOME": str(tmp_path), "LC_ALL": "C", "CDPATH": "."},
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.stdout.splitlines() == [
        "Processing one",
        "Processing two",
        "refused",
        str(tmp_path.resolve()),
    ], result.stderr
