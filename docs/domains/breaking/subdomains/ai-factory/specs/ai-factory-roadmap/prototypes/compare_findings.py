"""Prototype: report the findings that the base does not already have.

Usage: compare_findings.py REPO BASE [HEAD] [--tool TOOL] [--config PATH_IN_REPO]
With HEAD (CI): compare exactly these two commits.
Without HEAD (local): compare the common ancestor of BASE with the files on disk.
Exit codes: 0 no new finding, 1 new findings, 2 the comparison did not finish.

pull_request, on the default checkout with fetch-depth 2. PR_HEAD is
github.event.pull_request.head.sha. Do not use base.sha, it can be older than HEAD^1:
    [ "$(git rev-parse HEAD^2)" = "$PR_HEAD" ] || { echo "wrong merge" >&2; exit 2; }
    python3 compare_findings.py . HEAD^1 HEAD --tool TOOL --config FILE
merge_group, on the default checkout. BASE_SHA and HEAD_SHA are the values base_sha and
head_sha of github.event.merge_group:
    [ "$(git rev-parse HEAD)" = "$HEAD_SHA" ] || { echo "wrong merge" >&2; exit 2; }
    git fetch --quiet --depth=1 origin "$BASE_SHA" || exit 2
    python3 compare_findings.py . "$BASE_SHA" HEAD --tool TOOL --config FILE
push. BEFORE is github.event.before. The first push of a branch has none, and fails:
    git fetch --quiet --depth=1 origin "$BEFORE" || exit 2
    python3 compare_findings.py . "$BEFORE" HEAD --tool TOOL --config FILE
local:
    python3 compare_findings.py . origin/main --tool TOOL --config FILE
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
WHOLE = (0, 0)  # The position of a finding on a whole file or folder.
# YAML and Python tools count these as line ends, but Git does not. A NUL byte is in
# each UTF-16 file with an ASCII character. There Git counts other bytes as line ends.
OTHER_LINES = re.compile(rb"\0|\r(?!\n)|\xc2\x85|\xe2\x80[\xa8\xa9]")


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
    return out, err, done.returncode


# Each adapter returns the findings as (rule, path, start, end) and the number of files
# that the tool read. Start and end are (line, column), from 1. The end is exclusive.
# It returns only what makes the tool fail. Rules that only report need their own run.


def ruff(tree, config):
    rules = ["--config", config] if config else ["--isolated", "--select", RUFF_RULES]
    # Without --no-fix, "fix = true" in the configuration hides the fixed findings.
    # The copy has no ignored file, but a folder above it can have a .gitignore.
    options = ["--no-cache", "--no-fix", "--no-respect-gitignore"]
    command = ["ruff", "check", *options, *rules]
    out, err, _ = run(*command, "--output-format", "json", ".", cwd=tree, ok=(0, 1))
    items = json.loads(out)
    # Ruff exits with 0 when it cannot decode a file. Only a warning says it.
    if "Failed to" in err:
        raise RuntimeError(f"ruff: {err}")
    for item in items:
        if item["code"] in (None, "invalid-syntax", "E902"):
            raise RuntimeError(
                f"ruff cannot read {item['filename']}: {item['message']}"
            )
        # Ruff gives the line in the cell, the diff gives the line in the JSON text.
        if item["filename"].endswith(".ipynb"):
            raise RuntimeError(f"finding in a notebook: {item['filename']}")
    files, *_ = run(*command, "--show-files", ".", cwd=tree)
    found = []
    for item in items:
        start, end = (
            (item[key]["row"], item[key]["column"])
            for key in ("location", "end_location")
        )
        # One position can have different errors. A number can change without a new one.
        message = re.sub(r"\b\d+\b", "...", item["message"])
        found.append((f"{item['code']} {message}", item["filename"], start, end))
    # Ruff always reads this file. It must not count as a Python file.
    return found, sum(not f.endswith("/pyproject.toml") for f in files.splitlines())


def yamllint(tree, config):
    command = ["yamllint", "-c", config]
    out, err, _ = run(*command, "-f", "parsable", ".", cwd=tree, ok=(0, 1))
    # A Python traceback also exits with 1, after the findings of the other files.
    if err:
        raise RuntimeError(f"yamllint: {err[-1500:]}")
    found = []
    for line in out.splitlines():
        match = re.fullmatch(r"(.+):(\d+):(\d+): \[(\w+)\] .* \(([\w-]+)\)", line)
        if not match or match[5] == "syntax":
            raise RuntimeError(f"yamllint cannot read a file: {line}")
        start = int(match[2]), int(match[3])
        if match[4] == "error":  # With only warnings, yamllint exits with 0.
            found.append((match[5], match[1], start, start))
    files, *_ = run(*command, "--list-files", ".", cwd=tree)
    # The configuration is a YAML file too. It must not count as a file to check.
    own = pathlib.Path(*config.relative_to(tree.parent).parts[1:])
    return found, sum(pathlib.Path(f) != own for f in files.splitlines())


def zizmor(tree, config):
    out, err, code = run(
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
    if code == 3:  # Zizmor found no file to read.
        return [], 0
    found = []
    for item in json.loads(out):
        place = next(x for x in item["locations"] if x["symbolic"]["kind"] == "Primary")
        span = place["concrete"]["location"]
        start, end = (
            (span[key]["row"] + 1, span[key]["column"] + 1)
            for key in ("start_point", "end_point")
        )
        path = place["symbolic"]["key"]["Local"]["verbatim_path"]
        keys = [next(iter(k.values())) for k in place["symbolic"]["route"]["route"]]
        if not keys:
            start = end = WHOLE  # The whole workflow, not its first line.
        elif len(keys) == 2 and keys[0] == "jobs":
            end = start  # An edit in a job does not make a finding on the job new.
        found.append((item["ident"], path, start, end))
    return found, len(re.findall(r" completed \S", err))


def tflint(tree, config):
    # TFLint ignores the names that start with a dot.
    patterns = ("[!.]*.tf", "[!.]*.tf.json")
    files = [p for x in patterns for p in tree.rglob(x) if p.is_file()]
    found = []
    # One run for each folder, because --recursive skips hidden folders.
    for folder in sorted({p.parent.relative_to(tree) for p in files}):
        command = ("tflint", f"--chdir={folder}", f"--config={config}", "--format=json")
        out, *_ = run(*command, cwd=tree, ok=(0, 2))
        for item in json.loads(out)["issues"]:
            name, path = item["rule"]["name"], item["range"]["filename"]
            start, end = (
                (item["range"][key]["line"], item["range"][key]["column"])
                for key in ("start", "end")
            )
            if name in TFLINT_FOLDER_RULES:
                path, start, end = folder, WHOLE, WHOLE
            elif end == WHOLE:
                start = WHOLE
            # A message can have a position, such as "first defined at m.tf:11,5-6".
            message = re.sub(r"\S+:\d+,\d+-\d+", "...", item["message"])
            found.append((f"{name} {message}", path, start, end))
    return found, len(files)


TOOLS = {"ruff": ruff, "yamllint": yamllint, "zizmor": zizmor, "tflint": tflint}


def commits(repo, base, head):
    if head is None:
        out, *_ = run("git", "merge-base", "--all", base, "HEAD", cwd=repo, ok=(0, 1))
        if len(out.split()) != 1:
            count = len(out.split())
            raise RuntimeError(f"{count} common ancestors of {base} and HEAD, 1 needed")
        return out.strip(), None
    for name in (base, head):
        command = ("git", "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}")
        if not run(*command, cwd=repo, ok=(0, 1, 128))[0]:
            raise RuntimeError(f"commit not found: '{name}'")
    return base, head


def export(repo, tmp, base, head):
    """Write the base and the new files to two folders, without changing REPO."""
    objects, *_ = run("git", "rev-parse", "--git-path", "objects", cwd=repo)
    (tmp / "objects").mkdir()
    env = os.environ | {
        "GIT_INDEX_FILE": str(tmp / "index"),
        "GIT_OBJECT_DIRECTORY": str(tmp / "objects"),
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(repo / objects.strip()),
    }
    if head is None:
        index, *_ = run("git", "rev-parse", "--git-path", "index", cwd=repo)
        # Git needs the time of the index to see a change in the second of its last write.
        shutil.copy2(repo / index.strip(), tmp / "index")
        run("git", "add", "-A", cwd=repo, env=env)
        head = run("git", "write-tree", cwd=repo, env=env)[0].strip()
    submodules = []
    for name, tree in (("new", head), ("base", base)):
        (tmp / name).mkdir()
        run("git", "read-tree", tree, cwd=repo, env=env)
        run("git", "checkout-index", "-a", f"--prefix={tmp / name}/", cwd=repo, env=env)
        copy_link_targets(tmp / name)
        entries, *_ = run("git", "ls-tree", "-r", tree, cwd=repo, env=env)
        submodules.append([x for x in entries.splitlines() if x.startswith("160000")])
    if submodules[0] != submodules[1]:
        raise RuntimeError("a submodule changed, its files are not compared")


def copy_link_targets(tree):
    """Replace each link to a file, because the tools read the text of its target."""
    for link in [p for p in tree.rglob("*") if p.is_symlink()]:
        target = link.resolve()
        if not target.exists() or not target.is_relative_to(tree):
            path = link.relative_to(tree)
            raise RuntimeError(f"link is broken or leaves the repository: {path}")
        if target.is_file():
            link.unlink()
            shutil.copy(target, link)


def line_map(tmp):
    """Return new path -> (old path, hunks), from the same files that the tools read."""
    # No Git setting or attribute driver of the user or the repository applies here.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CEILING_DIRECTORIES": str(tmp.parent),
    }
    options = "--no-index --no-prefix --text -M -U0 --inter-hunk-context=0 base new"
    command = ("git", "-c", "core.quotepath=off", "diff", *options.split())
    out, *_ = run(*command, cwd=tmp, env=env, ok=(0, 1))
    files, old, new, body = {}, None, None, 0
    for line in out.split("\n"):
        if body and line[:1] in "+-":
            body -= 1  # A changed line can look like a header, such as "+++ x".
        elif re.match(r'(rename from|rename to|---|\+\+\+) "', line):
            raise RuntimeError(f"file name not supported: {line}")
        elif line.startswith("rename from "):
            old = line.removeprefix("rename from base/")
        elif line.startswith("rename to "):
            files[line.removeprefix("rename to new/")] = (old, [])
        elif line.startswith("--- "):
            old = line.removeprefix("--- base/").rstrip("\t")
        elif line.startswith("+++ "):
            new = line.removeprefix("+++ new/").rstrip("\t")
            files.setdefault(new, (old, []))
        elif match := re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line):
            removed, start, added = (int(x) if x else 1 for x in match.groups())
            files[new][1].append((removed, start, added))
            body = removed + added
    return files


def old_position(files, path, row, more):
    """Return the old path and line, or None if a line of the finding changed."""
    old, hunks = files.get(path, (path, []))
    shift = 0
    for removed, start, added in hunks:
        if added and start <= row + more and row < start + added:
            return None
        # Without added lines, the removed lines were after "start".
        if row >= start + (added or 1):
            shift += removed - added
    return old, row + shift


def scan(tool, tree, config):
    try:
        found, read = TOOLS[tool](tree, config)
    except RuntimeError as error:
        raise RuntimeError(f"{tree.name} side: {error}") from error
    counts = collections.Counter()
    for rule, path, start, end in found:
        path = os.path.relpath(tree / path, tree)
        if start != WHOLE and OTHER_LINES.search((tree / path).read_bytes()):
            raise RuntimeError(f"Git and {tool} count the lines differently: {path}")
        # An end in column 1 does not include that line.
        more = max(0, end[0] - start[0] - (end[1] == 1))
        counts[rule, path, *start, more] += 1
    return counts, read


def new_findings(files, before, after):
    new = []
    for (rule, path, row, column, more), count in sorted(after.items()):
        position = old_position(files, path, row, more)
        old = before[(rule, *position, column, more)] if position else 0
        new += [f"{path}:{row} {rule}"] * (count - old)
    return new


def compare(repo, base, head, tool, config):
    repo = pathlib.Path(run("git", "rev-parse", "--show-toplevel", cwd=repo)[0].strip())
    base, head = commits(repo, base, head)
    with tempfile.TemporaryDirectory() as name:
        tmp = pathlib.Path(name).resolve()
        export(repo, tmp, base, head)
        files = line_map(tmp)
        # Both sides use the configuration of the change.
        rules = tmp / "new" / config if config else None
        if rules and not rules.is_file():
            raise RuntimeError(f"configuration not found: {config}")
        if tool == "tflint":
            run("tflint", "--init", f"--config={rules}", cwd=tmp)
        before, read_before = scan(tool, tmp / "base", rules)
        after, read_after = scan(tool, tmp / "new", rules)
    if not read_after:
        raise RuntimeError(f"{tool} read no file")
    new = new_findings(files, before, after)
    print(f"before {before.total()}, after {after.total()}, new {len(new)}")
    print(*new, f"{tool} read {read_before} files before, {read_after} after", sep="\n")
    return 1 if new else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo")
    parser.add_argument("base")
    parser.add_argument("head", nargs="?")
    parser.add_argument("--tool", choices=TOOLS, default="ruff")
    parser.add_argument("--config", help="path in the repository")
    args = parser.parse_args()
    if not args.config and args.tool in ("tflint", "yamllint"):
        parser.error(f"--config is required for {args.tool}")
    try:
        return compare(args.repo, args.base, args.head, args.tool, args.config)
    except Exception as error:  # A crash of Python exits with 1, as new findings.
        print(f"comparison failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
