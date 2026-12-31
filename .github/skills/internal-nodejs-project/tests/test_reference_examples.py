"""Run the published service and its published test, then break the service."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REFERENCE = Path(__file__).resolve().parents[1] / "references/examples.md"
NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="node is not installed")
@pytest.mark.parametrize(
    "defect",
    [
        None,
        ('typeof id !== "string" || id.trim() === ""', "!id"),
        ("name: profile.name", "...profile, name: profile.name"),
    ],
    ids=["valid", "truthy-id", "extra-fields"],
)
def test_published_service_test_detects_defects(
    tmp_path: Path, defect: tuple[str, str] | None
) -> None:
    text = REFERENCE.read_text(encoding="utf-8")
    service, published_test = re.findall(r"```javascript\n(.*?)```", text, re.DOTALL)
    if defect:
        assert defect[0] in service
        service = service.replace(*defect)
    (tmp_path / "profiles.mjs").write_text(service, encoding="utf-8")
    (tmp_path / "profiles.test.mjs").write_text(published_test, encoding="utf-8")
    result = subprocess.run(
        [str(NODE), "--test", "--test-reporter=tap", "profiles.test.mjs"],
        cwd=tmp_path,
        env={"PATH": os.defpath, "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert result.returncode == (1 if defect else 0), result.stdout + result.stderr
    # An import or syntax error also exits with 1: require a failed assertion.
    assert ("ERR_ASSERTION" in result.stdout) is bool(defect), result.stdout
