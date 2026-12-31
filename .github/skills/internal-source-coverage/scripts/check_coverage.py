#!/usr/bin/env python3
"""Compare the headings and lines of a Markdown source with its coverage file.

Exit codes: 0 no problem, 1 at least one problem, 2 the check could not run.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

COLUMNS = ("ID", "Line", "Practice", "State", "Destination")
STATES = ("present", "partial", "missing", "to verify", "other", "n/a")
BEFORE = "Before the first heading"

HEADING = re.compile(r" {0,3}#{1,6}(?: +(.*))?$")
UNDERLINE = re.compile(r" {0,3}(=+|-+) *$")
RULE = re.compile(r" {0,3}([-*_])( *\1){2,} *$")
FENCE = re.compile(r" {0,3}(?:(`{3,})[^`]*|(~{3,}).*)$")
LIST_ITEM = re.compile(r" {0,3}(?:[-*+]|\d{1,9}[.)])(?: {1,4}(?=\S)| |$)")
BLOCK_START = re.compile(
    r" {0,3}(?:#{1,6}(?: |$)|>|<(?:[/!]|[a-zA-Z][\w-]*(?:[\s/>]|$))|[-*+] |\d+[.)] |```|~~~)"
)
YAML_LINE = re.compile(r"$|\s|#|- |[\]}]|(?:[\w.-]+|\"[^\"]*\"|'[^']*'):(?:\s|$)")
# An escaped character or a code span protects a comment mark inside it.
COMMENT = re.compile(
    r"\\.|(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|(<!--(?:-?>|.*?-->))|(<!--.*)"
)

ID = re.compile(r"[A-Za-z]+-?[0-9]+")
LINE = re.compile(r"[1-9][0-9]{0,8}")
WORD = re.compile(r"[^\W_]")
NOT_APPLICABLE = re.compile(r" {0,3}n/a[.:](.*)$")
PLACE = re.compile(
    r"`[^`]*[^\W\d_][^`]*` +[1-9]\d*(?!\w|\.\d)"
    r"|(?:^|(?<=[\s`(\[,;]))(?!\d{4}-\d\d-\d\dT\d\d:)[^\s`:]*[^\W\d_][^\s`:]*:[1-9]\d*(?!\w|\.\d)"
)


class Section(NamedTuple):
    title: str
    start: int
    end: int
    has_text: bool


class Table(NamedTuple):
    line: int
    header: list[str]
    rows: list[tuple[int, list[str]]]


class Document(NamedTuple):
    lines: list[str]
    flow: list[str]  # The text that can be structure. Empty in code and comments.
    sections: list[Section]  # The first one is the text before any heading.
    unclosed: int | None  # The line of a block that hides the rest of the file.


def normalize(title: str) -> str:
    title = re.sub(r"[‘’‛]", "'", re.sub(r"[“”„‟]", '"', title))
    title = " ".join(re.sub(r"(^|\s)#+\s*$", "", title).split())
    return re.sub(r"^(\d+(?:\.\d+)*)\.(?=\s|$)", r"\1", title)


def width(line: str) -> int:
    return len(line) - len(line.lstrip())


def split_cells(line: str) -> list[str]:
    text = re.sub(r"^\||(?<!\\)\|$", "", line.strip())
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def is_delimiter(line: str) -> bool:
    cells = split_cells(line)
    return "|" in line and all(re.fullmatch(r":?-+:?", cell) for cell in cells)


def front_matter_length(lines: list[str]) -> int:
    if len(lines) < 2 or lines[0].rstrip() != "---" or not lines[1].strip():
        return 0
    for index, line in enumerate(lines[1:], 1):
        if line.rstrip() in ("---", "..."):
            return index + 1
        if not YAML_LINE.match(line):
            break
    return 0


class Scanner:
    """Read Markdown lines and find headings, visible text, and structure."""

    def __init__(self, lines: list[str]) -> None:
        self.lines = [line.expandtabs(4) for line in lines]
        self.visible = [""] * len(lines)
        self.flow = [""] * len(lines)
        self.headings: list[tuple[int, int, str]] = []  # First and last line, title.
        self.items: list[int] = []  # The text column of each open list item.
        self.paragraph: int | None = None  # First line, or -1 inside a container.
        self.fence = ""  # The mark of an open code block.
        self.in_comment = False
        self.opened = (0, 0)  # Line and list column of the last code or comment.
        for index in range(front_matter_length(lines), len(lines)):
            self.read(index, self.lines[index])

    def read(self, index: int, line: str) -> None:
        if line.strip() and width(line) < self.opened[1]:
            self.fence, self.in_comment = "", False  # They end with their list item.
        if self.fence:
            self.read_code(index, line)
            return
        if self.in_comment:
            _, closed, line = line.partition("-->")
            if not closed:
                return
            self.in_comment = False
        while line.strip() and self.items and width(line) < self.items[-1]:
            self.items.pop()
        if self.paragraph not in (None, -1) and UNDERLINE.match(line):
            title = " ".join(self.flow[self.paragraph : index])
            self.add_heading(self.paragraph, index, title)
        elif RULE.match(line):
            self.paragraph = None
        else:
            self.read_block(index, line, self.open_items(line))

    def read_code(self, index: int, line: str) -> None:
        self.visible[index] = line
        text = line.strip()
        is_mark = len(text) >= len(self.fence) and set(text) == {self.fence[0]}
        if is_mark and width(line) - self.opened[1] < 4:
            self.fence = ""

    def open_items(self, line: str) -> str:
        """Open the list items of a line and return the text inside the last one."""
        column = self.items[-1] if self.items else 0
        while match := LIST_ITEM.match(line[column:]):
            column += max(match.end(), len(match[0].rstrip()) + 1)
            self.items.append(column)
            self.paragraph = -1
        return line[column:]

    def read_block(self, index: int, line: str, inside: str) -> None:
        column = self.items[-1] if self.items else 0
        if match := FENCE.match(inside):
            self.fence = match[1] or match[2]
            self.opened = (index + 1, column)
            self.visible[index] = line
            self.paragraph = None
            return
        if self.paragraph is None and inside.startswith("    "):
            self.visible[index] = line  # Indented code.
            return
        if any(match[3] for match in COMMENT.finditer(line)):
            self.in_comment = bool(re.match(r" {0,3}<!--", inside))
            self.opened = (index + 1, column)
        text = COMMENT.sub(self.keep_visible, line)
        self.visible[index] = self.flow[index] = text
        if match := HEADING.match(text):
            self.add_heading(index, index, match[1] or "")
        elif not text.strip():
            self.paragraph = None
        elif self.items or text.lstrip().startswith(">") or is_delimiter(text):
            self.paragraph = -1
        elif self.paragraph is None:
            self.paragraph = index

    def keep_visible(self, match: re.Match[str]) -> str:
        return "" if match[2] or (match[3] and self.in_comment) else match[0]

    def add_heading(self, first: int, last: int, title: str) -> None:
        self.headings.append((first, last, normalize(title)))
        self.paragraph = None


def parse(text: str) -> Document:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not lines[-1]:
        lines.pop()
    scan = Scanner(lines)
    ends = [first for first, _, _ in scan.headings] + [len(lines)]
    shown = [bool(text.strip()) for text in scan.visible]
    before = shown.index(True) if any(shown[: ends[0]]) else 0
    sections = [
        Section(title, first + 1, end, any(shown[last + 1 : end]))
        for (first, last, title), end in zip([(before, -1, ""), *scan.headings], ends)
    ]
    unclosed = scan.opened[0] if scan.fence or scan.in_comment else None
    return Document(lines, scan.flow, sections, unclosed)


def looks_like_row(line: str, hidden: bool) -> bool:
    text = line.lstrip(" \t<!>*+-")
    first = split_cells(text)[0]
    is_id = first.casefold() == "id" or bool(ID.fullmatch(first))
    return "|" in text and (is_id or (text[0] == "|" and not hidden))


def find_tables(flow: list[str], section: Section) -> tuple[list[Table], list[int]]:
    """Return the tables of a section and the numbers of its other lines."""
    tables, others = [], []
    number = section.start
    while number <= section.end:
        header = split_cells(flow[number - 1])
        below = flow[number] if number < section.end else ""
        if not is_delimiter(below) or len(split_cells(below)) != len(header):
            others.append(number)
            number += 1
            continue
        table = Table(number, header, [])
        number += 2
        while number <= section.end and flow[number - 1].strip():
            line = flow[number - 1]
            if BLOCK_START.match(line) or RULE.match(line):
                break
            table.rows.append((number, split_cells(line)))
            number += 1
        tables.append(table)
    return tables, others


def table_kind(header: list[str], in_source_section: bool) -> str:
    """Return coverage, proof, unknown (a probable mistake), or free."""
    if all(header.count(name) == 1 for name in COLUMNS):
        return "coverage"
    if header.count("ID") == header.count("Proof") == 1:
        return "proof"
    names = {re.sub(r"[\W_]", "", cell).casefold() for cell in header}
    similar = len(names & {name.casefold() for name in COLUMNS}) >= 3
    near_proof = "id" in names and (in_source_section or "proof" in names)
    return "unknown" if similar or near_proof else "free"


class Checker:
    def __init__(self, source: Document, coverage: Document) -> None:
        self.source = source
        self.coverage = coverage
        self.problems: list[tuple[bool, int, str, str]] = []
        self.states: Counter[str] = Counter()
        self.ids: dict[str, tuple[int, str]] = {}  # The line and state of each ID.
        self.proofs: list[tuple[int, str, str]] = []
        for document in (source, coverage):
            if document.unclosed:
                text = "this code or comment never closes and hides the rest"
                in_source = document is source
                self.add(document.unclosed, "unclosed-block", text, in_source)
        for section, owner in self.pair_sections():
            self.check_section(section, owner)
        self.check_proofs()

    def add(self, line: int, code: str, message: str, in_source: bool = False) -> None:
        self.problems.append((not in_source, line, code, message))

    def pair_sections(self) -> list[tuple[Section, Section | None]]:
        """Give each coverage section its source section, in order for each title."""
        before, *rest = self.source.sections
        if before.has_text:
            rest.insert(0, before._replace(title=BEFORE))
        expected: dict[str, list[Section]] = {}
        for section in rest:
            expected.setdefault(section.title, []).append(section)
        first, *others = self.coverage.sections
        pairs: list[tuple[Section, Section | None]] = [(first, None)]
        for section in others:
            waiting = expected.get(section.title)
            if waiting == []:
                text = f'"{section.title}" is here more times than in the source'
                self.add(section.start, "extra-heading", text)
            pairs.append((section, waiting.pop(0) if waiting else None))
        for section in (item for left in expected.values() for item in left):
            text = f'"{section.title}" has no section in the coverage file'
            self.add(section.start, "missing-heading", text, in_source=True)
        return pairs

    def check_section(self, section: Section, owner: Section | None) -> None:
        tables, others = find_tables(self.coverage.flow, section)
        has_rows = False
        for table in tables:
            kind = table_kind(table.header, owner is not None)
            has_rows = has_rows or (kind == "coverage" and bool(table.rows))
            self.check_table(table, kind, owner)
        self.check_unread_rows(others, owner is not None)
        if owner:
            self.check_content(section, owner, others, has_rows)

    def check_table(self, table: Table, kind: str, owner: Section | None) -> None:
        if kind == "unknown":
            text = f"needs the columns {', '.join(COLUMNS)}, or ID and Proof"
            self.add(table.line, "unknown-table", text)
        if kind == "proof" and owner:
            text = "put the proof table under a heading that is not in the source"
            self.add(table.line, "proof-in-source-section", text)
        for number, cells in table.rows if kind in ("coverage", "proof") else ():
            row = dict(zip(table.header, cells))
            if len(cells) != len(table.header):
                text = f"{len(cells)} cells, but the header has {len(table.header)}"
                self.add(number, "wrong-cell-count", text)
            elif kind == "proof":
                self.proofs.append((number, row["ID"], row["Proof"]))
            else:
                self.check_row(number, row, owner)

    def check_unread_rows(self, others: list[int], in_source_section: bool) -> None:
        """Report rows outside tables. Only the author's sections can hide examples."""
        last = None  # One problem for each group of lines that touch.
        for number in others:
            line = self.coverage.lines[number - 1]
            hidden = not self.coverage.flow[number - 1].strip()
            if "|" in line and last == number - 1:
                last = number
            elif looks_like_row(line, hidden) and (in_source_section or not hidden):
                text = (
                    "put this row in a table with a header, outside code and comments"
                )
                self.add(number, "unread-row", text)
                last = number

    def check_content(
        self, section: Section, owner: Section, others: list[int], has_rows: bool
    ) -> None:
        found = [(n, NOT_APPLICABLE.match(self.coverage.flow[n - 1])) for n in others]
        reasons = [(number, match[1]) for number, match in found if match]
        for number, reason in reasons:
            if has_rows:
                self.add(number, "table-and-na", "the section also has coverage rows")
            if not WORD.search(reason):
                self.add(number, "na-without-reason", "write the reason on this line")
        if owner.has_text and not has_rows and not reasons:
            text = f'"{owner.title}" needs a coverage row, or "n/a:" and a reason'
            self.add(section.start, "missing-coverage", text)

    def check_row(self, line: int, row: dict[str, str], owner: Section | None) -> None:
        ident, state = row["ID"], row["State"]
        self.states[state] += 1
        if not ID.fullmatch(ident):
            self.add(line, "bad-id", f'"{ident}" is not letters and then digits')
        if ident in self.ids:
            text = f"{ident} is already on line {self.ids[ident][0]}"
            self.add(line, "duplicate-id", text)
        elif ident:
            self.ids[ident] = (line, state)
        if not owner:
            text = "the heading above this row is not a heading of the source"
            self.add(line, "row-outside-section", text)
        self.check_line(line, row["Line"], owner)
        if state not in STATES:
            self.add(line, "bad-state", f'"{state}" is not one of {", ".join(STATES)}')
        for name in ("Practice", "Destination"):
            if not WORD.search(row[name]):
                self.add(line, "empty-cell", f"{name} has no text")

    def check_line(self, line: int, cell: str, owner: Section | None) -> None:
        total = len(self.source.lines)
        if not LINE.fullmatch(cell):
            self.add(line, "bad-line", f'"{cell[:40]}" is not one line number from 1')
        elif int(cell) > total:
            self.add(line, "line-outside-source", f"the source ends at line {total}")
        elif not self.source.lines[int(cell) - 1].strip():
            self.add(line, "empty-line", f"line {cell} of the source is empty")
        elif owner and not owner.start <= int(cell) <= owner.end:
            text = f'"{owner.title}" has the lines {owner.start} to {owner.end}'
            self.add(line, "line-outside-section", text)

    def check_proofs(self) -> None:
        proven = set()
        for line, ident, proof in self.proofs:
            if ident not in self.ids:
                self.add(line, "proof-without-row", f'no row has the ID "{ident}"')
            elif ident in proven:
                self.add(line, "duplicate-proof", f"{ident} already has a proof row")
            if not PLACE.search(proof):
                text = "write a file and a line, such as `guide.md` 38 or guide.md:38"
                self.add(line, "bad-proof", text)
            proven.add(ident)
        for ident, (line, state) in self.ids.items():
            if state in ("present", "partial") and ident not in proven:
                self.add(line, "row-without-proof", f"{ident} has no proof row")


def report(checker: Checker, source: Path, coverage: Path) -> None:
    for in_coverage, line, code, message in sorted(checker.problems):
        print(f"{coverage if in_coverage else source}:{line}: {code}: {message}")
    states = ", ".join(f"{checker.states[state]} {state}" for state in STATES)
    print(
        f"summary: {len(checker.source.sections) - 1} headings, "
        f"{sum(checker.states.values())} rows ({states}), {len(checker.problems)} problems"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="Markdown source to cover")
    parser.add_argument("coverage", type=Path, help="coverage file of that source")
    args = parser.parse_args(argv)
    documents = []
    for path in (args.source, args.coverage):
        try:
            documents.append(parse(path.read_bytes().decode("utf-8-sig")))
        except (OSError, UnicodeDecodeError) as error:
            parser.error(f"cannot read {path} as UTF-8 text: {error}")
    source, coverage = documents
    if args.source.samefile(args.coverage):
        parser.error("the source and the coverage file are the same file")
    if len(source.sections) == 1 and not source.sections[0].has_text:
        parser.error(f"{args.source} has no visible text")
    checker = Checker(source, coverage)
    sys.stdout.reconfigure(errors="backslashreplace")
    report(checker, args.source, args.coverage)
    return 1 if checker.problems else 0


if __name__ == "__main__":
    sys.exit(main())
