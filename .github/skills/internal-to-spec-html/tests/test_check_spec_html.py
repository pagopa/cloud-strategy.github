import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PAGE = BUNDLE_ROOT / "assets" / "spec.html"
REFERENCE_FIXTURE = BUNDLE_ROOT / "tests" / "evaluation" / "fixtures" / "reference-rimpatrio.html"
DEFECTIVE = BUNDLE_ROOT / "tests" / "evaluation" / "fixtures" / "spec-defective.html"
CHECKER_PATH = BUNDLE_ROOT / "scripts" / "check_spec_html.py"
SPEC = importlib.util.spec_from_file_location("check_spec_html", CHECKER_PATH)
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)


def _codes(body, tmp_path):
    path = tmp_path / "spec.html"
    path.write_text(f'<!doctype html><html lang="it"><body>{body}</body></html>', encoding="utf-8")
    return sorted(finding["code"] for finding in CHECKER.check_file(path))


@pytest.mark.parametrize("page", [REFERENCE_PAGE, REFERENCE_FIXTURE], ids=["template", "rimpatrio"])
def test_reference_page_has_no_findings(page):
    assert CHECKER.check_file(page) == []


def test_defective_page_reports_each_defect():
    codes = {finding["code"] for finding in CHECKER.check_file(DEFECTIVE)}
    assert codes == {
        "active-content",
        "broken-anchor",
        "duplicate-id",
        "progress-mismatch",
        "remote-resource",
        "route-status-mismatch",
        "unexpanded-term",
    }


@pytest.mark.parametrize(
    "body",
    [
        "<p>Il restore supera l’RTO.</p>",
        '<p>Vedi <a href="#v-08">V-08</a>.</p><p id="v-08">Preventivo</p>',
        '<div role="region" aria-label="Tabella del TCO"></div>',
        '<svg><text>Secondo sito DR</text></svg>',
        '<pre aria-label="Modello del TCO"><code>x = 1</code></pre>',
    ],
)
def test_bare_acronym_or_reference_is_reported(body, tmp_path):
    assert _codes(body, tmp_path) == ["unexpanded-term"]


@pytest.mark.parametrize(
    "body",
    [
        "<p>Il restore supera il tempo massimo di ripristino (RTO).</p>",
        '<p>Il preventivo delle licenze (<a href="#v-08">V-08</a>).</p><p id="v-08">Preventivo</p>',
        '<table><tr id="v-08"><td>V-08</td><td>Preventivo</td></tr></table>',
        "<p>Sito di ripristino (DR, D-SITO)</p>",
        "<pre><code>SELECT RTO FROM costi</code></pre>",
        "<p>Archivio da 2,1 PB, copia di 50 TB e nodi da 512 GB.</p>",
    ],
)
def test_expanded_term_definition_site_and_code_are_accepted(body, tmp_path):
    assert _codes(body, tmp_path) == []


def test_cli_exit_status_follows_findings():
    run = lambda path: subprocess.run(  # noqa: E731
        [sys.executable, str(CHECKER_PATH), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    defective = run(DEFECTIVE)
    assert defective.returncode == 1
    assert "unexpanded-term" in defective.stdout
    assert run(REFERENCE_PAGE).returncode == 0
