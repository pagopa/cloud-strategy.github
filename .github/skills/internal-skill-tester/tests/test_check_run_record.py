import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

BUNDLE_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = BUNDLE_ROOT / "fixtures"
SCRIPT = BUNDLE_ROOT / "scripts" / "check_run_record.py"
SPEC = importlib.util.spec_from_file_location("check_run_record", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)

PACK = json.loads((FIXTURES / "valid-pack.json").read_text(encoding="utf-8"))
RECORD = json.loads((FIXTURES / "valid-run-record.json").read_text(encoding="utf-8"))


def _mutated(base: dict, changes: list[dict]) -> dict:
    result = copy.deepcopy(base)
    for change in changes:
        target = result
        for key in change["path"][:-1]:
            target = target[key]
        target[change["path"][-1]] = change["value"]
    return result


def test_valid_record_has_no_findings():
    assert CHECKER.check_run_record(FIXTURES / "valid-run-record.json", PACK) == []


def test_each_mutation_returns_its_declared_codes(tmp_path):
    entries = json.loads((FIXTURES / "run-mutations.json").read_text(encoding="utf-8"))
    for entry in entries:
        path = tmp_path / f"{entry['name']}.json"
        path.write_text(
            json.dumps(_mutated(RECORD, entry["changes"])), encoding="utf-8"
        )
        codes = sorted(f["code"] for f in CHECKER.check_run_record(path, PACK))
        assert codes == sorted(entry["expected_codes"]), entry["name"]


def test_cli_exit_codes(tmp_path):
    def run(record: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(record)]
            + ["--pack", str(FIXTURES / "valid-pack.json")],
            capture_output=True,
            text=True,
            check=False,
        )

    assert run(FIXTURES / "valid-run-record.json").returncode == 0
    broken = tmp_path / "broken.json"
    broken.write_text("{", encoding="utf-8")
    failed = run(broken)
    assert failed.returncode == 1
    assert "eval-run-unbacked-result" in failed.stdout
