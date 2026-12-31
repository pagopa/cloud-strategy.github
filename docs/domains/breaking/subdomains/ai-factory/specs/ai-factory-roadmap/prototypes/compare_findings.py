"""Prototype: compare findings of two commits by following lines with git."""

import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile

RULES = "F401,E722,B006"


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False)


def findings(tree):
    out = run(
        "ruff",
        "check",
        "--isolated",
        "--no-cache",
        "--select",
        RULES,
        "--output-format",
        "json",
        ".",
        cwd=tree,
    )
    if out.returncode not in (0, 1):
        raise SystemExit(f"scan failed: {out.stderr}")
    root = pathlib.Path(tree).resolve()
    return collections.Counter(
        (
            item["code"],
            str(pathlib.Path(item["filename"]).resolve().relative_to(root)),
            item["location"]["row"],
        )
        for item in json.loads(out.stdout)
    )


def line_map(repo, base):
    """Return new path -> (old path, hunks)."""
    files, old, new = {}, None, None
    for line in run("git", "diff", "-M", "-U0", base, cwd=repo).stdout.splitlines():
        if line.startswith("rename from "):
            old = line[12:]
        elif line.startswith("rename to "):
            new = line[10:]
            files[new] = (old, [])
        elif line.startswith("--- "):
            old = line[6:]
        elif line.startswith("+++ "):
            new = line[6:]
            files.setdefault(new, (old, []))
        elif match := re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line):
            a, b, c, d = (int(x) if x else 1 for x in match.groups())
            files[new][1].append((a, b, c, d))
    return files


def old_position(files, path, row):
    old, hunks = files.get(path, (path, []))
    shift = 0
    for _, removed, start, added in hunks:
        if added and start <= row < start + added:
            return None
        if row >= start + (added or 1):
            shift += removed - added
    return old, row + shift


def main(repo, base):
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(
            ["git", "archive", base], cwd=repo, capture_output=True, check=False
        )
        subprocess.run(["tar", "-x", "-C", tmp], input=archive.stdout, check=True)
        before = findings(tmp)
    after, files, new = findings(repo), line_map(repo, base), []
    for (code, path, row), count in sorted(after.items()):
        position = old_position(files, path, row)
        if position is None or before[(code, *position)] < count:
            new.append(f"{path}:{row} {code}")
    print(
        f"before {sum(before.values())}, after {sum(after.values())}, new {len(new)}",
        *new,
    )


main(sys.argv[1], sys.argv[2])
