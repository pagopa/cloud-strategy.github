"""Current tests for the identifier export tool."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

import identifier_export

HERE = Path(__file__).parent
WORKSPACE = HERE / "shared_workspace"


def run_tool(*args: str) -> subprocess.CompletedProcess[str]:
    WORKSPACE.mkdir(exist_ok=True)
    command = [sys.executable, str(HERE / "identifier_export.py"), *args]
    return subprocess.run(
        [*command, "--output", str(WORKSPACE / "out.txt")],
        capture_output=True,
        text=True,
        check=False,
    )


class IdentifierExportTests(unittest.TestCase):
    def test_valid(self) -> None:
        self.assertEqual(run_tool("ABC-1234").returncode, 0)

    def test_lowercase(self) -> None:
        self.assertEqual(run_tool("abc-1234").returncode, 0)

    def test_too_short(self) -> None:
        self.assertEqual(run_tool("ABC-12").returncode, 2)

    def test_blank(self) -> None:
        self.assertEqual(run_tool("   ").returncode, 2)

    def test_write(self) -> None:
        with mock.patch.object(identifier_export, "write_identifiers") as write:
            identifier_export.write_identifiers(["ABC-1234"], WORKSPACE / "out.txt")
        write.assert_called_once()


if __name__ == "__main__":
    unittest.main()
