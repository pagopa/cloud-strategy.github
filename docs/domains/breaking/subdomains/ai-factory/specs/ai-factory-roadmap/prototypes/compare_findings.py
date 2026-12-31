"""Prototype: report the findings that the base branch does not already have.

Usage: compare_findings.py REPO BASE [--tool TOOL] [--config PATH_IN_REPO]
Exit codes: 0 no new finding, 1 new findings, 2 the comparison did not finish.
"""

import argparse
import collections
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RUFF_RULES = "F401,E722,B006"
# These rules concern the whole folder. TFLint reports them on a file or a line
# that can change when another file is added.
TFLINT_FOLDER_RULES = {"terraform_required_version", "terraform_required_providers"}


def run(*args, cwd, ok=(0,), env=None):
    done = subprocess.run(args, cwd=cwd, env=env, capture_output=True, check=False)
    out, err = (
        done.stdout.decode(errors="replace"),
        done.stderr.decode(errors="replace"),
    )
    if done.returncode not in ok:
        command = " ".join(map(str, args[:3]))
        raise RuntimeError(
            f"{command}: exit {done.returncode}\n{out[-1500:]}{err[-1500:]}"
        )
    return out, err


# Each adapter returns the findings as (rule, path, line, column) and the number of
# files that the tool read. Line 0 means the whole file or folder.


def ruff(tree, config):
    rules = ["--config", config] if config else ["--isolated", "--select", RUFF_RULES]
    # Without --no-fix, "fix = true" in the configuration hides the fixed findings.
    command = ["ruff", "check", "--no-cache", "--no-fix", *rules]
    out, err = run(*command, "--output-format", "json", ".", cwd=tree, ok=(0, 1))
    items = json.loads(out)
    # Ruff exits with 0 when it cannot decode a file. Only a warning says it.
    if "Failed to" in err:
        raise RuntimeError(f"ruff: {err}")
    for item in items:
        if item["code"] in (None, "invalid-syntax", "E902"):
            raise RuntimeError(
                f"ruff cannot read {item['filename']}: {item['message']}"
            )
    files, _ = run(*command, "--show-files", ".", cwd=tree)
    return [
        (i["code"], i["filename"], i["location"]["row"], i["location"]["column"])
        for i in items
    ], len(files.splitlines())


def yamllint(tree, config):
    command = ["yamllint", "-c", config]
    out, err = run(*command, "-f", "parsable", ".", cwd=tree, ok=(0, 1))
    # A Python traceback also exits with 1, after the findings of the other files.
    if err:
        raise RuntimeError(f"yamllint: {err[-1500:]}")
    found = []
    for line in out.splitlines():
        match = re.fullmatch(r"(.+):(\d+):(\d+): \[\w+\] .* \(([\w-]+)\)", line)
        if not match or match[4] == "syntax":
            raise RuntimeError(f"yamllint cannot read a file: {line}")
        found.append((match[4], match[1], int(match[2]), int(match[3])))
    files, _ = run(*command, "--list-files", ".", cwd=tree)
    # The configuration is a YAML file too. It must not count as a file to check.
    return found, sum(not f.endswith(f"/{config.name}") for f in files.splitlines())


def zizmor(tree, config):
    out, err = run(
        "zizmor",
        "--offline",
        "--min-confidence=medium",
        "--strict-collection",
        "--collect=all",
        *(["--config", config] if config else ["--no-config"]),
        "--format=json",
        ".",
        cwd=tree,
        ok=(0, 3, 11, 12, 13, 14),
    )
    if "no inputs collected" in err:
        return [], 0
    found = []
    for item in json.loads(out):
        place = next(x for x in item["locations"] if x["symbolic"]["kind"] == "Primary")
        start = place["concrete"]["location"]["start_point"]
        # The note tells apart two triggers that share the line of "on:".
        rule = f"{item['ident']} {place['symbolic']['annotation']}"
        path = place["symbolic"]["key"]["Local"]["verbatim_path"]
        # An empty route means the whole workflow, not its first line.
        line, column = start["row"] + 1, start["column"] + 1
        if not place["symbolic"]["route"]["route"]:
            line, column = 0, 0
        found.append((rule, path, line, column))
    return found, len(re.findall(r" completed \S", err))


def tflint(tree, config):
    run("tflint", "--init", f"--config={config}", cwd=tree)
    files = [p for p in tree.rglob("*") if p.name.endswith((".tf", ".tf.json"))]
    found = []
    # One run for each folder, because --recursive skips hidden folders.
    for folder in sorted({p.parent.relative_to(tree) for p in files}):
        command = ("tflint", f"--chdir={folder}", f"--config={config}", "--format=json")
        out, _ = run(*command, cwd=tree, ok=(0, 2))
        for item in json.loads(out)["issues"]:
            name, place, start = (
                item["rule"]["name"],
                item["range"],
                item["range"]["start"],
            )
            path, line, column = place["filename"], start["line"], start["column"]
            if name in TFLINT_FOLDER_RULES:
                path, line, column = folder, 0, 0
            elif place["end"]["line"] == 0:
                line, column = 0, 0
            found.append((f"{name} {item['message']}", path, line, column))
    return found, len(files)


TOOLS = {"ruff": ruff, "yamllint": yamllint, "zizmor": zizmor, "tflint": tflint}


def export(repo, tmp, base):
    """Write the base and the current files to two folders. Return the current tree."""
    index, _ = run("git", "rev-parse", "--git-path", "index", cwd=repo)
    objects, _ = run("git", "rev-parse", "--git-path", "objects", cwd=repo)
    shutil.copy(repo / index.strip(), tmp / "index")
    (tmp / "objects").mkdir()
    # The private index and object folder keep the repository unchanged.
    env = os.environ | {
        "GIT_INDEX_FILE": str(tmp / "index"),
        "GIT_OBJECT_DIRECTORY": str(tmp / "objects"),
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(repo / objects.strip()),
    }
    run("git", "add", "-A", cwd=repo, env=env)
    current = run("git", "write-tree", cwd=repo, env=env)[0].strip()
    for name, tree in (("new", current), ("base", base)):
        (tmp / name).mkdir()
        run("git", "read-tree", tree, cwd=repo, env=env)
        run("git", "checkout-index", "-a", f"--prefix={tmp / name}/", cwd=repo, env=env)
    return line_map(repo, base, current, env)


def line_map(repo, base, current, env):
    """Return new path -> (old path, hunks)."""
    options = "--no-ext-diff --no-textconv --no-color --text -M -U0"
    prefixes = ("--src-prefix=a/", "--dst-prefix=b/")
    command = ("git", "-c", "core.quotepath=off", "diff", *options.split(), *prefixes)
    out, _ = run(*command, base, current, cwd=repo, env=env)
    files, old, new, body = {}, None, None, 0
    for line in out.split("\n"):
        if body and line[:1] in "+-":
            body -= 1  # A changed line can look like a header, such as "--- x".
        elif line.startswith("rename from "):
            old = line[12:]
        elif line.startswith("rename to "):
            new = line[10:]
            files[new] = (old, [])
        elif line.startswith(('--- "', '+++ "')):
            raise RuntimeError(f"file name not supported: {line}")
        elif line.startswith("--- "):
            old = line[6:].rstrip("\t")
        elif line.startswith("+++ "):
            new = line[6:].rstrip("\t")
            files.setdefault(new, (old, []))
        elif match := re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line):
            a, b, c, d = (int(x) if x else 1 for x in match.groups())
            files[new][1].append((a, b, c, d))
            body = b + d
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


def scan(tool, tree, config):
    try:
        found, read = TOOLS[tool](tree, config)
    except RuntimeError as error:
        raise RuntimeError(f"{tree.name} side: {error}") from error
    return collections.Counter(
        (rule, os.path.relpath(tree / path, tree), row, column)
        for rule, path, row, column in found
    ), read


def compare(repo, base, tool, config):
    repo = pathlib.Path(run("git", "rev-parse", "--show-toplevel", cwd=repo)[0].strip())
    base = run("git", "merge-base", base, "HEAD", cwd=repo)[0].strip()
    with tempfile.TemporaryDirectory() as name:
        tmp = pathlib.Path(name).resolve()
        files = export(repo, tmp, base)
        # Both sides use the configuration of the change.
        rules = tmp / "new" / config if config else None
        if rules and not rules.is_file():
            raise RuntimeError(f"configuration not found: {config}")
        before, read_before = scan(tool, tmp / "base", rules)
        after, read_after = scan(tool, tmp / "new", rules)
    if not read_after:
        raise RuntimeError(f"{tool} read no file")
    new = []
    for (rule, path, row, column), count in sorted(after.items()):
        position = old_position(files, path, row)
        if position is None or before[(rule, *position, column)] < count:
            new.append(f"{path}:{row} {rule}")
    print(
        f"before {before.total()}, after {after.total()}, new {len(new)}",
        *new,
        sep="\n",
    )
    print(f"{tool} read {read_before} files before, {read_after} after")
    return 1 if new else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo")
    parser.add_argument("base")
    parser.add_argument("--tool", choices=TOOLS, default="ruff")
    parser.add_argument("--config", help="path in the repository")
    args = parser.parse_args()
    if not args.config and args.tool in ("tflint", "yamllint"):
        parser.error(f"--config is required for {args.tool}")
    try:
        return compare(args.repo, args.base, args.tool, args.config)
    except (RuntimeError, OSError, ValueError, LookupError) as error:
        print(f"comparison failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
