import importlib.util
import json
import sys
from pathlib import Path

import pytest

BUNDLE_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = BUNDLE_ROOT / "scripts" / "check_rework.py"
SPEC = importlib.util.spec_from_file_location("check_rework", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)

HEAD = "---\nname: demo\ndescription: Use when testing.\n---\n\n"
BODY = """# Demo

Never upload `draft.csv`. Retry at most 3 times, then load /other-skill.

```bash
tool sync --dry-run
```

See [limits](references/limits.md) and https://example.com/docs.
"""
LIMITS = "# Limits\n\nStop after 45 seconds.\n"


def _bundle(root: Path, body: str = BODY, head: str = HEAD, limits: str = LIMITS):
    (root / "references").mkdir(parents=True)
    (root / "SKILL.md").write_text(head + body, encoding="utf-8")
    (root / "references/limits.md").write_text(limits, encoding="utf-8")
    return root


def _check(tmp_path: Path, **changes):
    baseline = _bundle(tmp_path / "old")
    candidate = _bundle(tmp_path / "new", **changes)
    return CHECKER.check_rework(baseline, candidate)


def _codes(report, severity="blocking"):
    return {f["code"] for f in report["findings"] if f["severity"] == severity}


def test_reordering_the_same_content_is_clean(tmp_path):
    lines = BODY.split("\n\n")
    report = _check(tmp_path, body="\n\n".join([lines[0], *reversed(lines[1:])]))
    assert _codes(report) == set()


@pytest.mark.parametrize(
    ("old", "new", "lost"),
    [
        ("`draft.csv`", "the draft file", "draft.csv"),
        ("tool sync --dry-run", "tool sync", "tool sync --dry-run"),
        ("/other-skill", "the other skill", "/other-skill"),
        ("at most 3 times", "a few times", "3"),
        ("https://example.com/docs", "the docs", "https://example.com/docs"),
    ],
)
def test_a_lost_literal_blocks_and_is_named(tmp_path, old, new, lost):
    report = _check(tmp_path, body=BODY.replace(old, new))
    missing = [f for f in report["findings"] if f["code"] == "rework-missing-literal"]
    assert lost in {f["literal"] for f in missing}


def test_a_literal_lost_from_a_reference_blocks(tmp_path):
    report = _check(tmp_path, limits="# Limits\n\nStop soon.\n")
    assert _codes(report) == {"rework-missing-literal"}


def test_list_numbering_is_not_a_lost_number(tmp_path):
    baseline = _bundle(tmp_path / "old", body=BODY + "\n1. One.\n2. Two.\n")
    candidate = _bundle(tmp_path / "new", body=BODY + "\n- One.\n- Two.\n")
    assert _codes(CHECKER.check_rework(baseline, candidate)) == set()


def test_a_list_marker_does_not_hide_a_lost_number(tmp_path):
    body = BODY.replace("at most 3 times", "a few times") + "\n3. Third step.\n"
    report = _check(tmp_path, body=body)
    assert "3" in {f.get("literal") for f in report["findings"]}


def test_moving_a_rule_from_skill_to_reference_blocks(tmp_path):
    report = _check(
        tmp_path,
        body=BODY.replace("Never upload `draft.csv`. ", ""),
        limits=LIMITS + "\nNever upload `draft.csv`.\n",
    )
    assert _codes(report) == {"rework-moved-to-reference"}


def test_dropping_the_link_to_a_reference_blocks(tmp_path):
    body = BODY.replace("[limits](references/limits.md)", "the limits")
    report = _check(tmp_path, body=body)
    assert "references/limits.md" in {f.get("literal") for f in report["findings"]}
    assert _codes(report) == {"rework-missing-literal"}


def test_changed_invocation_metadata_blocks(tmp_path):
    baseline = _bundle(tmp_path / "old")
    candidate = _bundle(tmp_path / "new")
    for bundle, value in ((baseline, "false"), (candidate, "true")):
        (bundle / "agents").mkdir()
        (bundle / "agents/openai.yaml").write_text(f"implicit: {value}\n")
    report = CHECKER.check_rework(baseline, candidate)
    assert _codes(report) == {"rework-metadata-changed"}


def test_changed_frontmatter_blocks(tmp_path):
    report = _check(tmp_path, head=HEAD.replace("testing", "testing or shipping"))
    assert _codes(report) == {"rework-frontmatter-changed"}


def test_quoting_fix_in_frontmatter_can_be_accepted(tmp_path):
    baseline = _bundle(tmp_path / "old")
    head = HEAD.replace("Use when testing.", '"Use when testing."')
    candidate = _bundle(tmp_path / "new", head=head)
    accepted = CHECKER.check_rework(baseline, candidate, frozenset({"frontmatter"}))
    assert _codes(accepted) == set()


def test_a_deleted_script_blocks(tmp_path):
    baseline = _bundle(tmp_path / "old")
    candidate = _bundle(tmp_path / "new")
    (baseline / "scripts").mkdir()
    (baseline / "scripts/check.py").write_text("print()", encoding="utf-8")
    assert _codes(CHECKER.check_rework(baseline, candidate)) == {"rework-missing-file"}


def test_binding_words_moved_out_of_skill_ask_for_review(tmp_path):
    report = _check(
        tmp_path,
        body=BODY.replace("Never upload", "Avoid uploading"),
        limits=LIMITS + "\nNever wait.\n",
    )
    assert "rework-fewer-binding-words" in _codes(report, "notice")


def test_growth_over_twenty_percent_blocks_unless_a_case_justifies_it(tmp_path):
    baseline = _bundle(tmp_path / "old")
    candidate = _bundle(tmp_path / "new", body=BODY + "word " * 40)
    pack = candidate / "tests/evaluation/evals.json"
    pack.parent.mkdir(parents=True)
    pack.write_text(json.dumps({"cases": [{"id": "C-FAILED"}]}), encoding="utf-8")
    invented = CHECKER.check_rework(baseline, candidate, growth_case="C-INVENTED")
    assert _codes(invented) == {"rework-word-budget"}
    assert _codes(CHECKER.check_rework(baseline, candidate)) == {"rework-word-budget"}
    justified = CHECKER.check_rework(baseline, candidate, growth_case="C-FAILED")
    assert _codes(justified) == set()
    assert _codes(justified, "notice") == {"rework-word-budget"}


def test_fewer_binding_words_and_new_literals_ask_for_review(tmp_path):
    report = _check(
        tmp_path, body=BODY.replace("Never upload", "Avoid uploading") + "\nUse `new`.\n"
    )
    assert _codes(report) == set()
    assert _codes(report, "notice") == {
        "rework-fewer-binding-words",
        "rework-added-literal",
    }


def test_accepted_literal_becomes_a_notice(tmp_path, capsys):
    baseline = _bundle(tmp_path / "old")
    candidate = _bundle(tmp_path / "new", body=BODY.replace("`draft.csv`", "it"))
    base = ["--baseline", str(baseline), "--candidate", str(candidate)]
    assert CHECKER.main(base) == 1
    capsys.readouterr()
    assert CHECKER.main([*base, "--accept", "draft.csv", "--format", "compact"]) == 0
    assert json.loads(capsys.readouterr().out)["words"]["skill_before"] > 0
