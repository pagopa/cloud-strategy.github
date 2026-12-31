import importlib.util
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from textwrap import indent

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_coverage.py"
SPEC = importlib.util.spec_from_file_location("check_coverage", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)

SOURCE = """\
# Guide

Keep one owner.

## Steps

Tell the owner. Keep a copy.
"""
HEAD = (
    "| ID | Line | Practice | State | Destination |\n| --- | --- | --- | --- | --- |\n"
)
A1 = "| A1 | 3 | Keep one owner | missing | `guide.md` |\n"
B1 = "| B1 | 7 | Tell the owner | missing | `guide.md` |\n"
GUIDE = f"# Guide\n\n{HEAD}{A1}\n"
STEPS = f"## Steps\n\n{HEAD}{B1}\n"
NA = "n/a. Only an example.\n\n"


@pytest.fixture
def check(tmp_path, capsys):
    """Run the checker on two texts. Return its exit code and (file, line, code)."""

    def run(source, coverage):
        paths = [tmp_path / "source.md", tmp_path / "coverage.md"]
        for path, content in zip(paths, (source, coverage), strict=True):
            data = content if isinstance(content, bytes) else content.encode()
            path.write_bytes(data)
        code = CHECKER.main([str(path) for path in paths])
        output = capsys.readouterr()
        assert output.err == ""
        *problems, run.summary = output.out.splitlines() or [""]
        run.output = output.out
        found = []
        for problem in problems:
            match = re.fullmatch(r"(.+)\.md:(\d+): ([a-z-]+): \S.*", problem)
            assert match, problem
            found.append((Path(match[1]).name, int(match[2]), match[3]))
        return code, found

    return run


def cli(*arguments, cwd, **env):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, arguments)],
        cwd=cwd,
        env={"PATH": os.defpath, "HOME": str(cwd), **env},
        capture_output=True,
        encoding="utf-8",
        check=False,
        timeout=20,
    )


OK = (0, [])


def bad(*problems):
    return (1, list(problems))


# Command line and files


def test_command_reports_problems_and_summary(tmp_path):
    (tmp_path / "s.md").write_text(SOURCE, encoding="utf-8")
    (tmp_path / "c.md").write_text(GUIDE, encoding="utf-8")
    before = sorted(tmp_path.iterdir())
    result = cli("s.md", "c.md", cwd=tmp_path)
    assert (result.returncode, result.stderr) == (1, "")
    first, last = result.stdout.splitlines()
    assert first.startswith("s.md:5: missing-heading: ")
    assert last == (
        "summary: 2 headings, 1 rows (0 present, 0 partial, 1 missing, "
        "0 to verify, 0 other, 0 n/a), 1 problems"
    )
    assert sorted(tmp_path.iterdir()) == before


def test_correct_file_passes_and_to_verify_is_counted(check):
    verify = B1.replace("missing", "to verify")
    assert check(SOURCE, GUIDE + STEPS.replace(B1, verify)) == OK
    assert "1 to verify" in check.summary


def test_python_3_9_has_no_counter_total(check, monkeypatch):
    monkeypatch.delattr(Counter, "total", raising=False)
    assert check(SOURCE, GUIDE + STEPS) == OK


def test_output_survives_a_terminal_without_unicode(tmp_path):
    (tmp_path / "s.md").write_text("# Perché\n\nText.\n", encoding="utf-8")
    (tmp_path / "c.md").write_text("", encoding="utf-8")
    result = cli("s.md", "c.md", cwd=tmp_path, PYTHONIOENCODING="ascii")
    assert (result.returncode, result.stderr) == (1, "")
    assert "missing-heading" in result.stdout


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["good.md"],
        ["good.md", "good.md", "good.md"],
        ["--strict", "good.md", "other.md"],
        ["good.md", "good.md"],
        ["good.md", "./good.md"],
        ["absent.md", "good.md"],
        ["good.md", "absent.md"],
        ["folder", "good.md"],
        ["good.md", "folder"],
        ["latin.md", "good.md"],
        ["good.md", "latin.md"],
        ["empty.md", "good.md"],
        ["hidden.md", "good.md"],
    ],
    ids=" ".join,
)
def test_check_that_cannot_run_is_exit_2(arguments, tmp_path):
    (tmp_path / "folder").mkdir()
    (tmp_path / "good.md").write_text(SOURCE, encoding="utf-8")
    (tmp_path / "other.md").write_text(GUIDE + STEPS, encoding="utf-8")
    (tmp_path / "latin.md").write_bytes("# Perché\n".encode("latin-1"))
    (tmp_path / "empty.md").write_text(" \n\n", encoding="utf-8")
    (tmp_path / "hidden.md").write_text(
        "---\ntitle: x\n---\n\n<!-- # Note -->\n", encoding="utf-8"
    )
    result = cli(*arguments, cwd=tmp_path)
    assert (result.returncode, result.stdout) == (2, "")
    assert result.stderr.strip() and "Traceback" not in result.stderr


def test_unreadable_file_is_named(tmp_path):
    (tmp_path / "good.md").write_text(SOURCE, encoding="utf-8")
    (tmp_path / "latin.md").write_bytes("# Perché\n".encode("latin-1"))
    result = cli("good.md", "latin.md", cwd=tmp_path)
    assert "latin.md" in result.stderr


def test_help_is_exit_0(tmp_path):
    result = cli("--help", cwd=tmp_path)
    assert result.returncode == 0
    assert "source" in result.stdout and "coverage" in result.stdout


@pytest.mark.parametrize("empty", ["", "\n\n", "Some words.\n", "<!-- # Guide -->\n"])
def test_coverage_without_a_recognized_part_fails(empty, check):
    missing = bad(("source", 1, "missing-heading"), ("source", 5, "missing-heading"))
    assert check(SOURCE, empty) == missing


def test_swapped_arguments_fail(check):
    assert check(GUIDE + STEPS, SOURCE)[0] == 1


# Headings of the source


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("# Guide\n\n````\n```\n# Code\n```\n````\n\n# Later\n", 9),
        ("# Guide\n\n~~~\n```\n# Code\n~~~\n\n# Later\n", 8),
        ("# Guide\n\n```sh\n# Code\n``` not closed\n# Code\n```\n# Later\n", 8),
        ("# Guide\n\n``` a`b\n# Later\n", 4),
        ("# Guide\n\n- ```sh\n  # Code\n  ```\n\n# Later\n", 7),
        ("# Guide\n\n1. Item\n\n    ```sh\n    a\n   ```\n\n# Later\n", 9),
        ("# Guide\n\n- Item\n  ```sh\n  a\n\n# Later\n", 7),
        ("# Guide\n\nText\n\n<!--\n# Code\n\n-->\n# Later\n", 9),
        ("# Guide\n\nUse `<!--` here.\n\n# Later\n", 5),
        ("# Guide\n\nText <!-- open\n# Later\n\n-->\n", 4),
        ("# Guide\n\nText <!-- a\n b --> end\n# Later\n", 5),
        ("# Guide\n\n    <!-- code\n\n# Later\n", 5),
        ("# Guide\n\nText\n      <!-- open\n\n# Later\n\n-->\n", 6),
        ("# Guide\n\n- <!-- open\n\n# Later\n\n<!-- end -->\n", 5),
        ("# Guide\n\n- Item\n---\n  ```\n# Code\n```\n\n# Later\n", 9),
        ("# Guide\n\n- ```sh\n  a\n\n  # Code\n  ```\n\n# Later\n", 9),
        ("# Guide\n\n```\n    ```\n# Code\n```\n\n# Later\n", 8),
        ("---\n# Note\ntitle: x\n---\n# Guide\n\nText\n\n# Later\n", 9),
        ("# Guide\n\nText\n\nLater\n===\n", 5),
        ("# Guide\n\nText\n\nLater\n---\n", 5),
        ("# Guide\n\nText\n\n   ### Later ###\n", 5),
        ("# Guide\n\nText\u2028More\x0c\n# Later\n", 4),
        ("# Guide\n\n#hashtag\n    # Code\n> # Quote\n\n####### Seven\n# Later\n", 8),
    ],
    ids=[
        "long-fence", "tilde-fence", "false-close", "no-fence", "fence-in-item",
        "fence-closed-in-item", "fence-ended-by-item", "comment-block",
        "comment-in-code-span", "comment-cut-by-heading", "comment-in-paragraph",
        "comment-in-indented-code", "comment-after-indent",
        "comment-ended-by-item", "fence-after-item", "blank-in-item-fence",
        "indented-false-close", "front-matter", "setext-1", "setext-2",
        "closing-hashes", "unusual-line-breaks", "not-headings",
    ],
)  # fmt: skip
def test_every_heading_of_the_source_is_required(source, expected, check):
    coverage = f"# Guide\n\n{NA}"
    assert check(source, coverage) == bad(("source", expected, "missing-heading"))


@pytest.mark.parametrize(
    "tail",
    [
        "- Item\n---\n",
        "- Item\nlazy\n---\n",
        "> Quote\nlazy\n---\n",
        "| a | b |\n| --- | --- |\n| 1 | 2 |\n---\n",
        "Text\n\n---\n",
        "Text\n<!-- note -->\n---\n",
        "    code\n---\n",
        "* * *\n",
    ],
)
def test_a_line_of_dashes_is_not_always_a_heading(tail, check):
    assert check(f"# Guide\n\nText\n\n{tail}", f"# Guide\n\n{NA}") == OK


def test_setext_heading_with_two_lines(check):
    source = "# Guide\n\nText\n\nA long\ntitle\n---\n\nText\n"
    assert check(source, f"# Guide\n\n{NA}# A long title\n\n{NA}") == OK


@pytest.mark.parametrize(
    ("title", "same"),
    [
        ("3.1. The  owner’s “copy”", '3.1 The owner\'s "copy" ##'),
        ("4. Steps", "4 Steps"),
        ("C#", "C#"),
        ("Steps <!-- anchor -->", "Steps"),
    ],
)
def test_title_differences_that_do_not_count(title, same, check):
    assert check(f"# {title}\n\nText\n", f"###### {same}\n\n{NA}") == OK


@pytest.mark.parametrize(
    ("title", "other"),
    [("Steps", "steps"), ("C#", "C"), ("Version 2.", "Version 2"), ("3.1 A", "3.2 A")],
)
def test_title_differences_that_count(title, other, check):
    result = check(f"# {title}\n\nText\n", f"# {other}\n\n{NA}")
    assert result == bad(("source", 1, "missing-heading"))


# Repeated titles and text before the first heading

TWICE = "# Example\n\nOne.\n\n# Example\n\nTwo.\n"


def example(line):
    row = f"| A{line} | {line} | Practice | other | team |\n"
    return f"# Example\n\n{HEAD}{row}\n"


def test_repeated_title_is_compared_in_order(check):
    assert check(TWICE, example(3) + example(7)) == OK
    outside = "line-outside-section"
    swapped = bad(("coverage", 5, outside), ("coverage", 11, outside))
    assert check(TWICE, example(7) + example(3)) == swapped


def test_repeated_title_needs_the_same_count(check):
    assert check(TWICE, example(3)) == bad(("source", 5, "missing-heading"))
    extra = check(TWICE, example(3) + example(7) + f"# Example\n\n{NA}")
    assert extra == bad(("coverage", 13, "extra-heading"))


BEFORE = "# Before the first heading\n\n"


@pytest.mark.parametrize(
    "source",
    [
        "---\n\n# Guide\n\nText\n\n---\nIntro\n",
        "---\nA rule: yes.\n# Guide\n\n---\n",
        "---\nkey: x\n# Guide\n",
        "# Guide\nOwner: Ann\n---\n\n# Later\n",
    ],
)
def test_text_that_looks_like_front_matter_is_not_ignored(source, check):
    line = source.split("\n").index("# Guide") + 1
    assert ("source", line, "missing-heading") in check(source, "# Nothing\n")[1]


def test_text_before_the_first_heading_needs_a_section(check):
    source = "\nIntro.\n\n# Guide\n\nText\n"
    assert check(source, f"# Guide\n\n{NA}") == bad(("source", 2, "missing-heading"))
    row = "| A1 | {} | Practice | other | team |\n"
    good = f"{BEFORE}{HEAD}{row.format(2)}\n# Guide\n\n{NA}"
    assert check(source, good) == OK
    wrong = good.replace(row.format(2), row.format(4))
    assert check(source, wrong) == bad(("coverage", 5, "line-outside-section"))


def test_source_without_a_heading(check):
    assert check("Intro.\n", "Notes.\n") == bad(("source", 1, "missing-heading"))
    assert check("Intro.\n", BEFORE + NA) == OK


def test_front_matter_and_comments_before_the_heading_need_no_section(check):
    source = "---\ntitle: x\ntags:\n  - a\n- b\n---\n<!-- note -->\n# Guide\n\nText\n"
    assert check(source, f"# Guide\n\n{NA}") == OK


# Content of a section


@pytest.mark.parametrize(
    "content",
    [
        "",
        "Container.\n",
        HEAD,
        "| Topic | Note |\n| --- | --- |\n| One | Two |\n",
        "n/a\n",
        "- n/a. A list.\n",
        "```\nn/a. Code.\n```\n",
        "```sh\nlist \\\n  | sort\n```\n",
        "<!-- n/a. Hidden. -->\n",
    ],
)
def test_section_with_text_needs_a_table_or_a_reason(content, check):
    result = check(SOURCE, f"# Guide\n\n{content}\n{STEPS}")
    assert result == bad(("coverage", 1, "missing-coverage"))


@pytest.mark.parametrize("line", ["n/a.", "n/a:", "n/a. -", "n/a. <!-- later -->"])
def test_not_applicable_needs_a_reason(line, check):
    result = check(SOURCE, f"# Guide\n\n{line}\n\n{STEPS}")
    assert result == bad(("coverage", 3, "na-without-reason"))


@pytest.mark.parametrize("line", ["n/a. Example.", "n/a: example", "n/a:example"])
def test_not_applicable_with_a_reason_passes(line, check):
    assert check(SOURCE, f"# Guide\n\nNote.\n\n{line}\n\n{STEPS}") == OK


def test_table_and_not_applicable_exclude_each_other(check):
    result = check(SOURCE, f"{GUIDE}{NA}{STEPS}")
    assert result == bad(("coverage", 7, "table-and-na"))


@pytest.mark.parametrize("empty", ["", "<!-- note -->\n\n", "---\n\n"])
def test_section_without_text_needs_nothing(empty, check):
    source = f"# Guide\n\n{empty}## Steps\n\nText\n"
    assert check(source, f"# Guide\n\n## Steps\n\n{NA}") == OK
    heading_row = f"# Guide\n\n{HEAD}{A1.replace('| 3 |', '| 1 |')}\n"
    assert check(source, f"{heading_row}## Steps\n\n{NA}") == OK


def test_code_is_visible_text(check):
    for code in ("```\nrun\n```\n", "    run\n"):
        result = check(f"# Guide\n\n{code}", "# Guide\n")
        assert result == bad(("coverage", 1, "missing-coverage"))


def test_author_text_and_tables_are_allowed(check):
    free = (
        "# Coverage\n\nState is `present | partial | missing | to verify | other`.\n\n"
        "| State | Meaning |\n| --- | --- |\n| present | It is there |\n\n"
        "| ID | Question |\n| --- | --- |\n| Q1 | Who decides? |\n\n"
    )
    assert check(SOURCE, free + GUIDE + "Free text.\n\n" + STEPS + "## Notes\n") == OK


# Cells of a coverage row


@pytest.mark.parametrize(
    ("row", "code"),
    [
        ("|  | 3 | One | missing | x |", "bad-id"),
        ("| 1 | 3 | One | missing | x |", "bad-id"),
        ("| A-1-2 | 3 | One | missing | x |", "bad-id"),
        ("| `A1` | 3 | One | missing | x |", "bad-id"),
        ("| A1 |  | One | missing | x |", "bad-line"),
        ("| A1 | 0 | One | missing | x |", "bad-line"),
        ("| A1 | -3 | One | missing | x |", "bad-line"),
        ("| A1 | 3-4 | One | missing | x |", "bad-line"),
        ("| A1 | 3, 4 | One | missing | x |", "bad-line"),
        ("| A1 | ³ | One | missing | x |", "bad-line"),
        ("| A1 | " + "9" * 5000 + " | One | missing | x |", "bad-line"),
        ("| A1 | 8 | One | missing | x |", "line-outside-source"),
        ("| A1 | 2 | One | missing | x |", "empty-line"),
        ("| A1 | 4 | One | missing | x |", "empty-line"),
        ("| A1 | 5 | One | missing | x |", "line-outside-section"),
        ("| A1 | 3 |  | missing | x |", "empty-cell"),
        ("| A1 | 3 | <!-- later --> | missing | x |", "empty-cell"),
        ("| A1 | 3 | One | missing |  |", "empty-cell"),
        ("| A1 | 3 | One | n/a | — |", "empty-cell"),
        ("| A1 | 3 | One |  | x |", "bad-state"),
        ("| A1 | 3 | One | Missing | x |", "bad-state"),
        ("| A1 | 3 | One | done | x |", "bad-state"),
        ("| A1 | 3 | One | missing |", "wrong-cell-count"),
        ("| A1 | 3 | One | missing | x | y |", "wrong-cell-count"),
        ("| A1 | 3 | a | b | missing | x |", "wrong-cell-count"),
        ("Words after the table.", "wrong-cell-count"),
    ],
)  # fmt: skip
def test_wrong_row_is_reported(row, code, check):
    result = check(SOURCE, f"# Guide\n\n{HEAD}{row[:6000]}\n\n{STEPS}")
    assert result == bad(("coverage", 5, code))


@pytest.mark.parametrize(
    "row",
    [
        "| REQ-12 | 3 | One | missing | x |",
        "|a1|1|One|to verify|x|",
        "A1 | 3 | One | other | team",
        "   | A1 | 3 | Use `a \\| b` | n/a | No case |   ",
        "| A1 | 3 | Use `<!--` marks | other | x <!-- note --> |",
    ],
)
def test_correct_row_passes(row, check):
    assert check(SOURCE, f"# Guide\n\n{HEAD}{row}\n\n{STEPS}") == OK


def test_all_problems_of_a_row_are_reported(check):
    coverage = f"# Guide\n\n{HEAD}| 1 | x |  | y |  |\n\n{STEPS}"
    codes = [code for _, _, code in check(SOURCE, coverage)[1]]
    expected = ["bad-id", "bad-line", "bad-state", "empty-cell", "empty-cell"]
    assert sorted(codes) == expected


def test_border_lines_belong_to_one_section(check):
    source = "# Guide\nOne\n## Steps\nTwo\n"
    rows = "| A1 | {} | One | other | x |\n", "| B1 | {} | Two | other | x |\n"

    def coverage(first, second):
        guide = f"# Guide\n\n{HEAD}{rows[0].format(first)}\n"
        return f"{guide}## Steps\n\n{HEAD}{rows[1].format(second)}\n"

    assert check(source, coverage(2, 3)) == OK
    outside = "line-outside-section"
    crossed = bad(("coverage", 5, outside), ("coverage", 11, outside))
    assert check(source, coverage(3, 2)) == crossed


def test_repeated_id_is_reported(check):
    repeated = STEPS.replace("B1", "A1")
    assert check(SOURCE, GUIDE + repeated) == bad(("coverage", 11, "duplicate-id"))


# Tables that must not be ignored


@pytest.mark.parametrize(
    "title",
    ["## Notes\n\n", "", "# Before the first heading\n\n", "## Guide \u2014 more\n\n"],
)
def test_row_outside_a_source_section_is_reported(title, check):
    row = A1.replace("A1", "C1")
    text = f"{title}{HEAD}{row}\n"
    line = text.split("\n").index(row.strip()) + 1
    expected = bad(("coverage", line, "row-outside-section"))
    assert check(SOURCE, text + GUIDE + STEPS) == expected


SECOND = "| C1 | 99 | Extra | missing | x |\n"


@pytest.mark.parametrize(
    ("table", "line", "code"),
    [
        (HEAD.replace("Practice", "Practise") + SECOND, 7, "unknown-table"),
        (HEAD.replace("ID", "Id") + SECOND, 7, "unknown-table"),
        (HEAD.replace("ID", "#") + SECOND, 7, "unknown-table"),
        (HEAD.replace("State", "ID") + SECOND, 7, "unknown-table"),
        ("| ID | Text |\n| --- | --- |\n| C1 | Extra |\n", 7, "unknown-table"),
        (HEAD.replace("| --- |\n", "|\n") + SECOND, 7, "unread-row"),
        (HEAD.split("\n")[0] + "\n" + SECOND, 7, "unread-row"),
        ("ID | Line | Practice\n" + SECOND.strip(" |\n") + "\n", 7, "unread-row"),
        (SECOND, 7, "unread-row"),
        (f"> {SECOND}", 7, "unread-row"),
        (f"    {SECOND}", 7, "unread-row"),
        (HEAD + SECOND, 9, "line-outside-source"),
        (HEAD.replace("| ID", "|  ID  ") + SECOND, 9, "line-outside-source"),
        (HEAD.replace(" --- ", " :-: ") + SECOND, 9, "line-outside-source"),
        (f"Text\n{HEAD}{SECOND}", 10, "line-outside-source"),
    ],
)
def test_second_table_is_never_ignored(table, line, code, check):
    result = check(SOURCE, GUIDE + table + "\n" + STEPS)
    assert result == bad(("coverage", line, code))


def test_row_after_a_hidden_row_is_not_ignored(check):
    guide = GUIDE.rstrip() + "\n<!-- | A2 | 3 | Two | other | x | -->\n" + SECOND
    result = check(SOURCE, f"{guide}\n{STEPS}")
    assert result == bad(("coverage", 6, "unread-row"))


@pytest.mark.parametrize(
    ("block", "line"),
    [
        (f"```markdown\n{HEAD}{SECOND}```\n", 8),
        (f"~~~~\n```\n{HEAD}{SECOND}```\n~~~~\n", 9),
        (f"<!--\n{HEAD}{SECOND}-->\n", 8),
        (f"<!-- {SECOND.strip()} -->\n", 7),
        (indent(HEAD + SECOND, "    "), 7),
    ],
)
def test_hidden_row_in_a_source_section_is_reported(block, line, check):
    result = check(SOURCE, f"{GUIDE}{block}\n{STEPS}")
    assert result == bad(("coverage", line, "unread-row"))
    alone = check(SOURCE, f"# Guide\n\n{block}\n{STEPS}")
    hidden = ("coverage", line - 4, "unread-row")
    assert alone == bad(("coverage", 1, "missing-coverage"), hidden)
    assert check(SOURCE, f"# About\n\n{block}\n{GUIDE}{STEPS}") == OK


def test_loose_row_in_a_section_of_the_author_is_reported(check):
    result = check(SOURCE, f"# Extra\n\n{SECOND}\n{GUIDE}{STEPS}")
    assert result == bad(("coverage", 3, "unread-row"))


def test_row_that_starts_with_a_link_is_not_ignored(check):
    header = "Note | Line | ID | Practice | State | Destination\n"
    link = "<https://example.org> | 99 | A2 | Two | missing | x\n"
    table = f"{header}{'--- | ' * 5}---\nx | 3 | A1 | One | missing | x\n{link}"
    result = check(SOURCE, f"# Guide\n\n{table}\n{STEPS}")
    assert result == bad(("coverage", 6, "line-outside-source"))


def test_added_columns_and_another_order_are_allowed(check):
    header = "| Note | State | ID | Destination | Practice | Line |\n"
    row = "|  | missing | A1 | x | One | 3 |\n"
    table = f"{header}|{' --- |' * 6}\n{row}"
    assert check(SOURCE, f"# Guide\n\n{table}\n{STEPS}") == OK


def test_text_next_to_a_table_is_not_a_row(check):
    tail = "- a list\n> a quote\n\n"
    assert (
        check(SOURCE, GUIDE.rstrip() + f"\n{tail}" + STEPS.rstrip() + "\n# End") == OK
    )


# Proof

PRESENT = GUIDE.replace("missing", "present") + STEPS
PROOF_HEAD = "## Evidence\n\n| ID | Proof |\n| --- | --- |\n"


@pytest.mark.parametrize(
    "proof",
    [
        "`guide.md` 38",
        "guide.md:38",
        "`docs/my guide.md:38`",
        "Read in `guide.md` 24-32, and `other.md` 5",
        "(Makefile:3)",
    ],
)
def test_present_row_with_a_proof_passes(proof, check):
    assert check(SOURCE, f"{PRESENT}{PROOF_HEAD}| A1 | {proof} |\n") == OK


@pytest.mark.parametrize(
    "proof",
    [
        "",
        "yes",
        "`guide.md`",
        "guide.md 38",
        "`guide.md` line",
        "`guide.md` 0",
        "guide.md:0",
        "guide.md:1.5",
        "guide.md:x",
        "`guide.md` 3rd part",
        "at 10:30",
        "2026-01-31T14:55",
        "2026-01-31T14:55:10Z",
        "http://localhost:8080",
        "`38` 4",
    ],
)
def test_proof_without_a_file_and_a_line_is_reported(proof, check):
    result = check(SOURCE, f"{PRESENT}{PROOF_HEAD}| A1 | {proof} |\n")
    assert result == bad(("coverage", 17, "bad-proof"))


def test_present_row_without_a_proof_is_reported(check):
    expected = bad(("coverage", 5, "row-without-proof"))
    assert check(SOURCE, PRESENT) == expected
    hidden = f"{PRESENT}## Evidence\n\n```\n| ID | Proof |\n| --- | --- |\n"
    assert check(SOURCE, hidden + "| A1 | `guide.md` 38 |\n```\n") == expected


PLACE = "| `guide.md` 38 |\n"


@pytest.mark.parametrize(
    ("rows", "problem"),
    [
        (f"| A1 {PLACE}| A1 {PLACE}", (18, "duplicate-proof")),
        (f"| A1 {PLACE}| Z9 {PLACE}", (18, "proof-without-row")),
        (f"| A1 {PLACE}|  {PLACE}", (18, "proof-without-row")),
        (f"| A1 {PLACE}| B1 |\n", (18, "wrong-cell-count")),
    ],
)
def test_wrong_proof_row_is_reported(rows, problem, check):
    result = check(SOURCE, PRESENT + PROOF_HEAD + rows)
    assert result == bad(("coverage", *problem))


def test_partial_row_without_a_proof_is_reported(check):
    partial = PRESENT.replace("| present |", "| partial |")
    assert check(SOURCE, partial) == bad(("coverage", 5, "row-without-proof"))


def test_row_that_needs_no_proof_can_have_one(check):
    rows = f"| A1 {PLACE}| B1 {PLACE}"
    assert check(SOURCE, PRESENT + PROOF_HEAD + rows) == OK


def test_proof_in_a_second_table_counts(check):
    second = f"## More\n\n| Note | Proof | ID |\n|---|---|---|\n|  {PLACE[:-1]} A1 |\n"
    assert check(SOURCE, PRESENT + second) == OK


def test_proof_table_in_a_source_section_is_reported(check):
    table = f"| ID | Proof |\n| --- | --- |\n| A1 {PLACE}"
    result = check(SOURCE, PRESENT + table)
    assert result == bad(("coverage", 13, "proof-in-source-section"))


def test_near_proof_table_is_reported(check):
    table = f"## Evidence\n\n| ID | proof |\n| --- | --- |\n| Z9 {PLACE}"
    result = check(SOURCE, GUIDE + STEPS + table)
    assert result == bad(("coverage", 15, "unknown-table"))


# Blocks that hide the rest of a file


@pytest.mark.parametrize("mark", ["```", "~~~~", "<!--"])
def test_block_that_never_closes_is_reported(mark, check):
    source = f"# Guide\n\nText\n\n{mark}\n# Later\n"
    assert check(source, f"# Guide\n\n{NA}") == bad(("source", 5, "unclosed-block"))
    coverage = f"{GUIDE}{STEPS}{mark}\n{SECOND}"
    problems = ("coverage", 13, "unclosed-block"), ("coverage", 14, "unread-row")
    assert check(SOURCE, coverage) == bad(*problems)


# Encoding


@pytest.mark.parametrize("end", ["\r\n", "\r"])
def test_line_ends_and_byte_order_mark(end, check):
    def convert(text):
        return b"\xef\xbb\xbf" + text.replace("\n", end).encode()

    assert check(convert(SOURCE), convert(GUIDE + STEPS)) == OK
    wrong = convert(GUIDE.replace("| 3 |", "| 5 |") + STEPS)
    outside = bad(("coverage", 5, "line-outside-section"))
    assert check(convert(SOURCE), wrong) == outside
