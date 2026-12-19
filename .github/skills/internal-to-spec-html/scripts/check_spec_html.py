#!/usr/bin/env python3
"""Check an offline HTML spec for defects that a reader or a parser would hit.

Stdlib only. Run it on the saved spec; it exits 1 when it reports findings.
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ACTIVE_TAGS = {"script", "iframe", "object", "embed", "frame", "frameset", "applet", "base"}
VERBATIM = {"style", "script", "pre", "code"}
BLOCKS = {
    "p", "li", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "figcaption", "summary",
    "title", "text", "label", "div", "section", "ul", "ol", "table", "tr", "figure", "details",
}
TEXT_ATTRS = ("aria-label", "alt", "title")
# A reference ID such as V-08, RR-03, R-RIM-01 or D-LICENZE.
ID_TOKEN = re.compile(r"(?<![\w-])[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?![\w-])")
# An acronym with at least two capitals, such as RTO, TCO or SLA.
ACRONYM = re.compile(r"(?<![\w-])[A-Z0-9]*[A-Z][A-Z0-9]*[A-Z][A-Z0-9]*(?![\w-])")
# Units of measure read as units, not as acronyms that need a description.
UNITS = {"KB", "MB", "GB", "TB", "PB", "EB", "ZB", "KW", "MW", "GW"}
FRACTION = re.compile(r"(\d+)\D{1,8}?(\d+)\s*\((\d+)\s*%\)")


class Node:
    def __init__(self, tag: str, attrs: dict[str, str], parent: Node | None, line: int):
        self.tag, self.attrs, self.parent, self.line = tag, attrs, parent, line
        self.children: list[Node | tuple[str, int]] = []

    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())

    def ancestors(self):
        node = self
        while node is not None:
            yield node
            node = node.parent

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self) -> str:
        return "".join(c[0] if isinstance(c, tuple) else c.text() for c in self.children)

    def find(self, tag: str | None = None, cls: str | None = None):
        return [
            n for n in self.walk()
            if n is not self and (tag is None or n.tag == tag) and (cls is None or cls in n.classes())
        ]


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None, 1)
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {k: v or "" for k, v in attrs}, self.stack[-1], self.getpos()[0])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append((data, self.getpos()[0]))


def _finding(code: str, message: str, line: int) -> dict[str, Any]:
    return {"code": code, "message": message, "line": line}


def _target(href: str) -> str | None:
    return href[1:] if href.startswith("#") and len(href) > 1 else None


def _safety(root: Node) -> list[dict[str, Any]]:
    findings = []
    for node in root.walk():
        if node.tag in ACTIVE_TAGS:
            findings.append(_finding("active-content", f"<{node.tag}> element", node.line))
        for name, value in node.attrs.items():
            if name.startswith("on") or value.strip().lower().startswith("javascript:"):
                findings.append(_finding("active-content", f"active attribute {name}", node.line))
        if node.tag == "link" or ("src" in node.attrs and not node.attrs["src"].startswith(("data:", "#"))):
            findings.append(_finding("remote-resource", f"<{node.tag}> loads an external resource", node.line))
        if node.tag == "style" and re.search(r"@import|url\(\s*['\"]?(?:https?:)?//", node.text()):
            findings.append(_finding("remote-resource", "stylesheet loads an external resource", node.line))
    return findings


def _anchors(root: Node, ids: dict[str, Node]) -> list[dict[str, Any]]:
    findings, seen = [], set()
    for node in root.walk():
        node_id = node.attrs.get("id")
        if node_id is not None:
            if node_id in seen:
                findings.append(_finding("duplicate-id", f"id {node_id!r} repeats", node.line))
            seen.add(node_id)
        target = _target(node.attrs.get("href", "")) if node.tag == "a" else None
        refs = ([target] if target else []) + node.attrs.get("aria-labelledby", "").split()
        for ref in refs:
            if ref not in ids:
                findings.append(_finding("broken-anchor", f"#{ref} has no target", node.line))
    return findings


def _state(node: Node | None) -> str | None:
    states = node.find(cls="state") if node else []
    return " ".join(states[0].text().split()).casefold() if states else None


def _route(root: Node, ids: dict[str, Node]) -> list[dict[str, Any]]:
    findings = []
    for route in root.find(cls="route"):
        for link in route.find("a"):
            target = ids.get(_target(link.attrs.get("href", "")) or "")
            headings = [h for h in target.walk() if h.tag in {"h1", "h2", "h3"}] if target else []
            expected, actual = _state(link), _state(headings[0] if headings else None)
            if expected != actual:
                findings.append(_finding(
                    "route-status-mismatch",
                    f"route says {expected!r}, section heading says {actual!r}",
                    link.line,
                ))
    return findings


def _tasks(root: Node, ids: dict[str, Node], key: str) -> list[Node]:
    scopes = [ids[key]] if key in ids else []
    scopes += [n for n in root.walk() if key in n.attrs.get("aria-labelledby", "").split()]
    boxes = {id(b): b for s in scopes for b in s.walk() if b.tag == "input" and b.attrs.get("type") == "checkbox"}
    return list(boxes.values())


def _progress(root: Node, ids: dict[str, Node]) -> list[dict[str, Any]]:
    labels: list[tuple[Node, list[Node], Node | None]] = []
    for meter in root.find("progress"):
        link = next((a for a in meter.ancestors() if a.tag == "a"), None)
        key = _target(link.attrs.get("href", "")) if link else None
        if key:
            labels.append((link, _tasks(root, ids, key), meter))
    for key, node in ids.items():
        if root.find() and any(key in n.attrs.get("aria-labelledby", "").split() for n in root.walk()):
            boxes = _tasks(root, ids, key)
            if boxes:
                labels.append((node, boxes, None))
    for section in root.find("section"):
        boxes = [b for b in section.walk() if b.tag == "input" and b.attrs.get("type") == "checkbox"]
        heading = next((h for h in section.find("h2")), None)
        if boxes and heading:
            labels.append((heading, boxes, None))

    findings = []
    for label, boxes, meter in labels:
        done, total = sum("checked" in b.attrs for b in boxes), len(boxes)
        claims = []
        if meter is not None:
            claims.append((meter.attrs.get("value"), meter.attrs.get("max"), None))
        match = FRACTION.search(" ".join(label.text().split()))
        if match:
            claims.append(match.groups())
        for value, maximum, pct in claims:
            expected_pct = str(int(100 * done / total + 0.5)) if total else "0"
            if (value, maximum) != (str(done), str(total)) or (pct is not None and pct != expected_pct):
                findings.append(_finding(
                    "progress-mismatch",
                    f"claims {value}/{maximum} ({pct}%), tasks are {done}/{total} ({expected_pct}%)",
                    label.line,
                ))
    return findings


def _bare_tokens(text: str, depth: int, defined: set[str]) -> tuple[list[str], int]:
    bare = []
    tokens = sorted(
        [(m.start(), m.group(), True) for m in ID_TOKEN.finditer(text)]
        + [(m.start(), m.group(), False) for m in ACRONYM.finditer(text) if m.group() not in UNITS]
    )
    for start, token, is_id in tokens:
        inside = depth + text.count("(", 0, start) - text.count(")", 0, start) > 0
        if not inside and not (is_id and token.lower() in defined):
            bare.append(token)
    return bare, depth + text.count("(") - text.count(")")


def _terms(root: Node) -> list[dict[str, Any]]:
    findings = []

    def report(tokens: list[str], line: int) -> None:
        for token in tokens:
            findings.append(_finding(
                "unexpanded-term",
                f"{token!r} needs its full description before it, as 'description ({token})'",
                line,
            ))

    def visit(node: Node, depth: int, defined: set[str]) -> int:
        if "id" in node.attrs:
            defined = defined | {node.attrs["id"].lower()}
        for name in TEXT_ATTRS:
            if name in node.attrs and node.tag not in {"html", "abbr"}:
                report(_bare_tokens(node.attrs[name], 0, defined)[0], node.line)
        if node.tag in VERBATIM:
            return depth
        if node.tag in BLOCKS:
            depth = 0
        for child in node.children:
            if isinstance(child, tuple):
                tokens, depth = _bare_tokens(child[0], depth, defined)
                report(tokens, child[1])
            else:
                depth = visit(child, depth, defined)
        return 0 if node.tag in BLOCKS else depth

    visit(root, 0, set())
    return findings


def check_file(path: Path) -> list[dict[str, Any]]:
    builder = _Builder()
    builder.feed(Path(path).read_text(encoding="utf-8"))
    builder.close()
    root = builder.root
    ids = {}
    for node in root.walk():
        ids.setdefault(node.attrs.get("id"), node)
    ids.pop(None, None)
    findings = (
        _safety(root) + _anchors(root, ids) + _route(root, ids) + _progress(root, ids) + _terms(root)
    )
    return sorted(findings, key=lambda f: (f["line"], f["code"]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    status = 0
    for path in args.paths:
        for finding in check_file(path):
            status = 1
            print(f"{path}:{finding['line']}: {finding['code']}: {finding['message']}")
    return status


if __name__ == "__main__":
    sys.exit(main())
