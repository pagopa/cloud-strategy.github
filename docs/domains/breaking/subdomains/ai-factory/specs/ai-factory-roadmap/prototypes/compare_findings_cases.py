"""Run the prototype on small repositories, one case each.

Usage: compare_findings_cases.py [TOOL ...]
A case expects a list with the start of each new finding, or a tuple with parts of
the message that explains why the comparison did not finish (exit 2).
"""

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

SCRIPT = pathlib.Path(__file__).resolve().with_name("compare_findings.py")
GIT = "git -c user.name=t -c user.email=t@t -c commit.gpgsign=false -c core.hooksPath=/dev/null"

TFLINT = 'plugin "terraform" {\n  enabled = true\n  preset  = "all"\n}\n'
TFLINT += 'rule "terraform_standard_module_structure" {\n  enabled = false\n}\n'
RUFF = '[tool.ruff]\nfix = true\nlint.select = ["F401", "E722", "B006"]\n'
YAMLLINT = "rules:\n  octal-values: {forbid-implicit-octal: true}\n"
YAMLLINT += "  anchors: {forbid-undeclared-aliases: true}\n"
JOB = "  {n}:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo "

# "lines" are the lines of the finding in the blocks a, b and c. "loses" edits one line
# and makes a different line wrong. "off" is a configuration without the rule that
# finds the "bad" text.
TOOLS = {
    "ruff": {
        "file": "m.py",
        "config": "pyproject.toml",
        "on": RUFF,
        "off": RUFF.replace('"E722", ', ""),
        "head": "import os\n\n\nprint(os.name)\n\n\n",
        "bad": "def {n}():\n    try:\n        go()\n    except:\n        stop()\n\n\n",
        "good": "def {n}():\n    try:\n        go()\n    except OSError:\n        stop()\n\n\n",
        "edit": ("    except:\n", "    except :\n"),
        "loses": ("print(os.name)", "print(1)"),
        "rule": "E722",
        "lines": (10, 17, 24),
        "lost": ["m.py:1 F401"],
        "broken": "def (\n",
        "unreadable": "ruff cannot read",
        "bad_config": "Failed to parse",
    },
    "yamllint": {
        "file": "m.yaml",
        "config": ".yamllint.yaml",
        "on": YAMLLINT,
        "off": YAMLLINT.replace("true}", "false}", 1),
        "head": "first: &x 1\nsecond: *x\n",
        "bad": "{n}:\n  id: 012\n",
        "good": "{n}:\n  id: '012'\n",
        "edit": ("012", "013"),
        "loses": ("&x ", ""),
        "rule": "octal-values",
        "lines": (4, 6, 8),
        "lost": ["m.yaml:2 anchors"],
        "broken": "a: [\n",
        "unreadable": "yamllint cannot read a file: ./z.yaml:2:1: [error] syntax error",
        "bad_config": "invalid config",
    },
    "zizmor": {
        "file": ".github/workflows/m.yml",
        "config": ".github/zizmor.yml",
        "on": "rules: {}\n",
        "off": "rules: {template-injection: {disable: true}}\n",
        "head": "on: issues\npermissions: {}\njobs:\n",
        "bad": JOB + "${{{{ github.event.issue.title }}}}\n",
        "good": JOB + "hello\n",
        "edit": ("issue.title", "issue.body"),
        # The workflow and each of the two jobs then have too many permissions.
        "loses": ("permissions: {}\n", ""),
        "rule": "template-injection",
        "lines": (7, 11, 15),
        "lost": [
            ".github/workflows/m.yml:0 excessive-permissions",
            ".github/workflows/m.yml:3 excessive-permissions",
            ".github/workflows/m.yml:7 excessive-permissions",
        ],
        "broken": "on: push\njobs: [\n",
        "unreadable": "z.yml",
        "bad_config": "configuration error",
    },
    "tflint": {
        "file": "m.tf",
        "config": ".tflint.hcl",
        "on": TFLINT,
        "off": TFLINT + 'rule "terraform_documented_outputs" {\n  enabled = false\n}\n',
        "head": 'terraform {\n  required_version = ">= 1.0"\n}\n\nvariable "v" {\n'
        '  type        = string\n  description = "v"\n}\n\nlocals {\n  l = var.v\n}\n\n'
        'output "l" {\n  description = "l"\n  value       = local.l\n}\n\n',
        "bad": 'output "{n}" {{\n  value = 1\n}}\n\n',
        "good": 'output "{n}" {{\n  description = "d"\n  value       = 1\n}}\n\n',
        "edit": ('output "a" {', 'output "a"  {'),
        "loses": ("  l = var.v", "  l = 1"),
        "rule": "terraform_documented_outputs",
        "lines": (19, 24, 28),
        "lost": ["m.tf:5 terraform_unused_declarations"],
        "broken": 'variable "x" {\n',
        "unreadable": "Unclosed configuration block",
        "bad_config": "Failed to load TFLint config",
    },
}


def common_cases(tool):
    """Yield name, base files, new files, and the expected result."""
    t = TOOLS[tool]
    name, config = t["file"], {t["config"]: t["on"]}
    other = name.replace("m.", "n.")
    bad, good = (lambda n: t["bad"].format(n=n)), (lambda n: t["good"].format(n=n))
    text = t["head"] + bad("a") + good("b")

    first, second, third = (f"{name}:{line} {t['rule']}" for line in t["lines"])
    third_renamed = third.replace("m.", "n.", 1)

    def case(title, files, want, base=None):
        return title, base or {name: text, **config}, {**config, **files}, want

    swapped = t["head"] + good("a") + bad("b")
    yield case("same text moves to another block", {name: swapped}, [second])
    yield case("only shifted lines", {name: "# title\n# more\n" + text}, [])
    loses = {name: text.replace(*t["loses"])}
    yield case("another line becomes wrong, unchanged", loses, t["lost"])
    yield case("file renamed", {other: text}, [])
    yield case(
        "file renamed, one error added", {other: text + bad("c")}, [third_renamed]
    )
    yield case("error fixed", {name: t["head"] + good("a") + good("b")}, [])
    yield case(
        "old bad line edited, known limit", {name: text.replace(*t["edit"])}, [first]
    )

    broken = {name: text, name.replace("m.", "z."): t["broken"]}
    yield case("new file cannot be parsed", broken, ("new side", t["unreadable"]))
    want = ("base side", t["unreadable"])
    yield case("base file cannot be parsed", {name: text}, want, {**broken, **config})
    yield case("tool reads no file", {"README.md": "x\n"}, (f"{tool} read no file",))
    yield case(
        "first file of its kind", {name: text}, [first], {"README.md": "x\n", **config}
    )
    off = {name: text, t["config"]: t["off"]}
    yield case("change turns the rule on", {name: text}, [], off)
    yield case("rule on and new error", {name: text + bad("c")}, [third], off)
    gone = {name: text, "README.md": "x\n"}
    yield (
        "configuration removed",
        {name: text, **config},
        gone,
        ("configuration not found",),
    )
    wrong = {name: text, t["config"]: "rules: [\n"}
    yield case("configuration not valid", wrong, (t["bad_config"],))


def special_cases(tool):
    t = TOOLS[tool]
    config = {t["config"]: t["on"]}
    if tool == "ruff":
        line = "from os import name, sep\n\nprint({})\n"
        old, new = {"m.py": line.format("sep")}, {"m.py": line.format("name")}
        yield "one line, one error fixed and one added", old, new, ["m.py:1 F401"]
        latin = {"m.py": "x = 1\n", "n.py": b'import os\nx = "\xe9\x81"\n'}
        yield (
            "file that is not UTF-8",
            {"m.py": "x = 1\n"},
            latin,
            ("new side", "valid UTF-8"),
        )
        old, new = {'"m.py': "import os\n"}, {'"m.py': "x = 1\nimport os\n"}
        yield "name with a quote", old, new, ("file name not supported",)
        old = "a = 1\rb = 1\n{}\nc = 1\n"
        new = {"m.py": old.format("import re")}
        old = {"m.py": old.format("import os")}
        yield "line end that git does not count", old, new, ("m.py", "count the lines")
        old = "def f(a=[\n    1,\n    {},\n]):\n    return a\n"
        old, new = {"m.py": old.format("2")}, {"m.py": old.format("3")}
        yield "last line of a long finding edited", old, new, ["m.py:1 B006"]
        rules = RUFF.replace('"B006"', '"C901", "D417"')
        rules += (
            'lint.mccabe.max-complexity = 1\nlint.pydocstyle.convention = "google"\n'
        )
        text = 'def f(a1, a2):\n    """Add.\n\n    Args:\n        a1: one\n    """\n'
        text += "    if a1:\n        return a2\n"
        old = {"m.py": text, t["config"]: rules}
        new = {**old, "m.py": text.replace("a1: one", "a2: two")}
        yield "one line, another message", old, new, ["m.py:1 D417"]
        new = {**old, "m.py": text + "    if a2:\n        return a1\n"}
        yield "one line, another number in the message", old, new, []
        old, new = "def f():\n    ", "pass\n\n\ndef g():\n    "
        old, new = {"m.py": old + "import os\n"}, {"m.py": old + new + "import os\n"}
        yield "header of a function added above, by definition old", old, new, []
    if tool == "yamllint":
        old = {"m.yaml": "a: 012\n", **config}
        yield (
            "file that is not UTF-8",
            old,
            {**old, "n.yaml": b"a: \xe9\x81\n"},
            (
                "new side",
                "UnicodeDecodeError",
            ),
        )
        yield (
            "hidden folder",
            old,
            {**old, ".x/n.yaml": "a: 012\n"},
            [".x/n.yaml:1 octal"],
        )
        text = "x: {}1\ny: {}2\nz: [*x, *y]\n"
        old = {"m.yaml": text.format("&x ", ""), **config}
        new = {"m.yaml": text.format("", "&y "), **config}
        yield "one line, another column", old, new, ["m.yaml:3 anchors"]
        name, text = "é m.yaml", "a: 012\n"
        new = {name: "# t\n" + text, **config}
        yield "name with a space and an accent", {name: text, **config}, new, []
        old = {"m.yaml": "text\n---\na: 1\nb: 012\n", **config}
        new = {"m.yaml": "++ x\ntext\n---\na: 1\nc: 1\nb: 012\n", **config}
        yield "added line looks like a diff header", old, new, []
        want = ("m.yaml", "count the lines")
        for title, character, code in (
            ("line end U+2028", "\u2028", "utf-8"),
            ("line end U+2029", "\u2029", "utf-8"),
            ("line end U+0085", "\x85", "utf-8"),
            # Git counts one more line, because a byte of this letter is a line end.
            ("UTF-16", "\u010a", "utf-16"),
        ):
            text = f'a: "x{character}y"\nb: 012\nc: 1\n'
            old = {"m.yaml": text.encode(code), **config}
            new = {"m.yaml": text.replace("012", "013").encode(code), **config}
            yield f"{title} in the file, bad line edited", old, new, want
        warn = {t["config"]: YAMLLINT + "  trailing-spaces: {level: warning}\n"}
        old, new = {"m.yaml": "a: 1\n", **warn}, {"m.yaml": "a: 1 \n", **warn}
        yield "warning added, yamllint exits with 0", old, new, []
        old = {"README.md": "x\n", **config}
        new = {**old, f"x/{t['config']}": "a: 012\n"}
        want = [f"x/{t['config']}:1 octal"]
        yield "file with the name of the configuration", old, new, want
    if tool == "zizmor":
        name, tail = t["file"], "permissions: {}\njobs:\n" + t["good"].format(n="a")
        old = {name: "on:\n  pull_request_target:\n" + tail, **config}
        new = {name: "on:\n  workflow_run: {workflows: [x]}\n" + tail, **config}
        yield (
            "trigger replaced, line of on: unchanged",
            old,
            new,
            [f"{name}:1 dangerous-triggers"],
        )
        text = t["head"].replace("permissions: {}\n", "")
        text += t["good"].format(n="a") + t["good"].format(n="b")
        new = {name: "name: x\n" + text.replace("on: issues", "on: [issues]"), **config}
        yield (
            "whole workflow finding, first line edited",
            {name: text, **config},
            new,
            [],
        )
        run = "      - run: |\n          echo ${{ github.event.issue.title }}\n"
        text = t["head"] + t["good"].format(n="a") + run
        new = {name: text + "          echo ${{ github.event.issue.body }}\n", **config}
        yield (
            "second error in the same script",
            {name: text, **config},
            new,
            [f"{name}:10 template"],
        )
        name = name.replace("m.yml", "no inputs collected.yml")
        text = t["head"] + t["bad"].format(n="a")
        new = {name: "# title\n" + text, **config}
        yield "file with the name of a message", {name: text, **config}, new, []
    if tool == "tflint":
        text = 'resource "aws_s3_bucket" "a" {}\n'
        old = {"m.tf": text, **config}
        yield (
            "folder finding, first line moves",
            old,
            {**old, "m.tf": "# t\n" + text},
            [],
        )
        extra = {**old, "a.tf": 'resource "aws_s3_bucket" "b" {}\n'}
        yield "folder finding, file added", old, extra, []
        other = {**old, "m.tf": text.replace("aws_s3_bucket", "random_id")}
        want = [".:0 terraform_required_providers"]
        yield "folder finding, another provider", old, other, want
        want = ["x:0 terraform_required_providers", "x:0 terraform_required_version"]
        yield "folder finding, new folder", old, {**old, "x/m.tf": text}, want
        old, new = {"x/m.tf": text, **config}, {"y/m.tf": text, **config}
        yield (
            "folder finding, folder renamed, known limit",
            old,
            new,
            [w.replace("x", "y", 1) for w in want],
        )
        old = {"m.tf": text, **config}
        hidden = {**old, ".x/m.tf": t["head"] + t["bad"].format(n="a")}
        yield "hidden folder", old, hidden, [".x/m.tf:19 terraform_documented_outputs"]
        plugin = 'plugin "no" {\n  enabled = true\n}\n'
        yield (
            "plugin not installed",
            old,
            {**old, ".tflint.hcl": TFLINT + plugin},
            ("Plugin", "not found in"),
        )
        text = (
            t["head"]
            + "// note\nlocals {\n  m = {\n    a = 1\n    a = {\n    }\n  }\n}\n"
        )
        old = {"m.tf": text, **config}
        new = {"n.tf": "# t\n" + text, **config}
        yield "message with a position, file renamed", old, new, []
        # The comment ends at the first column of the next line.
        new = {**old, "m.tf": text.replace("locals {\n  m", "locals  {\n  m")}
        yield "line after the finding edited", old, new, []
        new = {**old, "m.tf": text.replace("  }\n}\n", "    b = 1\n  }\n}\n")}
        want = ["m.tf:21 terraform_unused_declarations"]
        yield "line added inside a long finding", old, new, want
        old = {"m.tf": t["head"], t["config"]: TFLINT.replace("= false", "= true")}
        new = {**old, "m.tf": "# t\n" + t["head"]}
        yield "finding on a file that does not exist", old, new, []


def challenge_cases(tool):
    """Cases from the adversarial review. A pathlib.Path is a link. The last items are
    the Git commands before the first commit and after the change."""
    t = TOOLS[tool]
    name = t["file"]
    config = {t["config"]: t["on"]}
    text = t["head"] + t["bad"].format(n="a")
    link = name.replace("m.", "link.")
    target = pathlib.Path(os.path.relpath("text.txt", pathlib.Path(name).parent))
    old = {"text.txt": text, link: target, **config}
    new = {**old, "text.txt": text.replace(*t["edit"])}
    want = [f"{link}:{t['lines'][0]} {t['rule']}"]
    yield "link, its target edited", old, new, want
    new = {**old, "text.txt": "# title\n" + text}
    yield "link, lines of its target shifted", old, new, []
    if tool == "ruff":
        one, two = "import os\n", "import sys\n"
        for title, path in (("leaves", "/etc/hosts"), ("is broken", "x.py")):
            new = {"m.py": one, "n.py": pathlib.Path(path)}
            yield f"link that {title}", {"m.py": one}, new, ("n.py", "link")
        cell = (
            '{{"cell_type": "code", "metadata": {{}}, "source": ["{}"], "outputs": []}}'
        )
        book = '{{"cells": [{}, {}], "metadata": {{}}, "nbformat": 4, "nbformat_minor": 4}}'
        old = {"m.ipynb": book.format(cell.format("import os"), cell.format("x = 1"))}
        new = {"m.ipynb": book.format(cell.format("x = 1"), cell.format("import sys"))}
        yield "notebook", old, new, ("m.ipynb", "notebook")
        old = {"m.py": one + "x = 1\n", ".gitattributes": "*.py filter=banner\n"}
        clean = ("config", "filter.banner.clean", "grep -v '^# Generated'")
        smudge = ("config", "filter.banner.smudge", "echo '# Generated'; cat")
        new = {**old, "m.py": "# Generated\n" + two + "x = 1\n"}
        want = ["m.py:2 F401"]
        yield "filter adds a line at checkout", old, new, want, (clean, smudge)
        old, new = {"m.py": "a = 1\n" + one + "b = 2\n"}, {"m.py": "a = 2\n" + one}
        wide = (("config", "diff.interHunkContext", "9"),)
        yield "user setting joins two hunks", old, new, [], wide
        body = "".join(f"x{n} = {n}\n" for n in range(9))
        old = {f"{n}.py": one + body.replace("x", n) for n in "ab"}
        new = {f"{n}{n}.py": one + body.replace("x", n) + two for n in "ab"}
        want = ["aa.py:11 F401", "bb.py:11 F401"]
        yield "two files renamed, user settings", old, new, want, HOSTILE
        yield "two merge bases", {"m.py": one}, {"m.py": two}, ("2 common",), (), CROSS
        old = {"m.py": one}
        commit = ("-C", "sub", "commit", "-q", "--allow-empty", "-m")
        sub = (("init", "-q", "sub"), (*commit, "one"))
        yield "submodule added", old, old, ("submodule",), (), sub
    if tool == "zizmor":
        tail = "permissions: {}\njobs:\n" + t["good"].format(n="a")
        old = "on:\n  pull_request_target:\n    branches: [main]\n    types: [opened]\n"
        old += "  push: {branches: [a]}\n"
        old = {name: old + tail, **config}
        trigger = [f"{name}:1 dangerous-triggers"]
        for title, edit in (
            ("trigger type added", ("[opened]", "[opened, synchronize]")),
            ("trigger filter removed", ("    branches: [main]\n", "")),
            ("another trigger edited, known limit", ("[a]", "[b]")),
        ):
            yield title, old, {**old, name: old[name].replace(*edit)}, trigger
        new = {**old, name: "# title\n" + old[name] + "      - run: echo\n"}
        yield "lines around the trigger edited", old, new, []
        text = t["head"].replace("permissions: {}\n", "") + t["good"].format(n="a")
        old = {name: text, **config}
        new = {**old, name: text.replace("hello", "bye") + "      - run: echo\n"}
        yield "job finding, a step edited and one added", old, new, []
    if tool == "tflint":
        old = {"README.md": "x\n", **config}
        new = {**old, ".x.tf": "broken {\n"}
        yield "only a file that tflint ignores", old, new, ("tflint read no file",)
        new = {**old, "m.tf.json": '{"output": {"a": {"value": 1}}}\n'}
        want = ["m.tf.json:1 terraform_documented_outputs"]
        want.append(".:0 terraform_required_version")
        yield "file .tf.json", old, new, want
        new = {**old, "x.tf/README.md": "x\n"}
        yield "only a folder named x.tf", old, new, ("tflint read no file",)


HOSTILE = [
    ("config", *setting.split())
    for setting in (
        "color.ui always",
        "core.quotepath true",
        "diff.algorithm patience",
        "diff.colorMoved zebra",
        "diff.context 9",
        "diff.external false",
        "diff.interHunkContext 9",
        "diff.mnemonicPrefix true",
        "diff.noprefix true",
        "diff.orderFile missing",
        "diff.renameLimit 1",
        "diff.renames false",
        "diff.suppressBlankEmpty true",
    )
]
CROSS = [
    command.split()
    for command in (
        "add -A",
        "commit -qm p1",
        "tag p1",
        "checkout -q BASE",
        "commit --allow-empty -qm p2",
        "tag p2",
        "merge -q -m m p1",
        "tag -f BASE",
        "checkout -q p1",
        "merge -q -m m p2",
    )
]


def write(folder, files):
    for path, text in files.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, pathlib.Path):
            (folder / path).symlink_to(text)
        else:
            data = text if isinstance(text, bytes) else text.encode()
            (folder / path).write_bytes(data)


def git(folder, *args):
    command = [*GIT.split(), *args]
    done = subprocess.run(command, cwd=folder, check=True, capture_output=True)
    return done.stdout.decode().strip()


def compare(folder, *args, command=None, env=None):
    """Run the script with the worst global settings of a user, and as in CI."""
    # The temporary folder is in a repository that ignores all files.
    scratch = folder / ".git" / "scratch"
    if not scratch.exists():
        git(folder, "init", "-q", scratch)
        (scratch / ".gitignore").write_text("*\n")
        for _, *setting in HOSTILE:
            git(scratch, "config", *setting)
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": str(scratch / ".git" / "config"),
        "GIT_EXTERNAL_DIFF": "false",
        "TMPDIR": str(scratch),
        "GITHUB_ACTIONS": "true",
        "CI": "true",
        "FORCE_COLOR": "1",
        **(env or {}),
    }
    command = [*(command or (sys.executable, SCRIPT, folder)), *args]
    return subprocess.run(
        command, cwd=folder, capture_output=True, text=True, check=False, env=env
    )


def result(tool, base, new, before=(), after=()):
    with tempfile.TemporaryDirectory() as name:
        folder = pathlib.Path(name)
        git(folder, "init", "-q")
        write(folder, base)
        for command in (*before, ("add", "-A"), ("commit", "-qm", "base")):
            git(folder, *command)
        git(folder, "tag", "BASE")
        git(folder, "rm", "-rqf", ".")
        write(folder, new)
        for command in after:
            git(folder, *command)
        config = TOOLS[tool]["config"]
        config = ["--config", config] if config in {**base, **new} else []
        return compare(folder, "BASE", "--tool", tool, *config)


# The lines for CI, from the description of the script.
PULL_REQUEST, MERGE_GROUP, PUSH, LOCAL = (
    lines.replace("python3 compare_findings.py", '"$@"')
    .replace("--tool TOOL", "--tool ruff")
    .replace("--config FILE", "--config ruff.toml")
    for lines in re.findall(
        r"(?:^    .+\n)+", SCRIPT.read_text().split('"""')[1], re.MULTILINE
    )
)


def commit_results():
    """Two branches each remove a different last use of an import, then are merged."""
    use = "print(os.{})\n"
    text = "import os\n" + use.format("a") + "x = 1\n" * 9 + use.format("b")
    with tempfile.TemporaryDirectory() as name:
        repo = pathlib.Path(name) / "repo"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        # GitHub gives a commit by its ID, also after a force push.
        git(repo, "config", "uploadpack.allowAnySHA1InWant", "true")

        def commit(**files):
            write(repo, {f"{name}.py": text for name, text in files.items()})
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", "c")
            return git(repo, "rev-parse", "HEAD")

        def clone(commit, depth):
            """Fetch one commit, as actions/checkout does."""
            folder = pathlib.Path(tempfile.mkdtemp(dir=name))
            git(name, "init", "-q", folder)
            git(folder, "remote", "add", "origin", f"file://{repo}")
            git(folder, "fetch", "-q", f"--depth={depth}", "origin", commit)
            git(folder, "checkout", "-q", "FETCH_HEAD")
            return folder

        write(repo, {"ruff.toml": 'lint.select = ["F401"]\n'})
        fork = commit(m=text)
        git(repo, "checkout", "-qb", "change")
        head = commit(m=text.replace(use.format("a"), ""))
        git(repo, "checkout", "-q", "main")
        base = commit(m=text.replace(use.format("b"), ""), other="import re\n")
        git(repo, "merge", "-q", "-m", "m", "change")
        merge = git(repo, "rev-parse", "HEAD")
        git(repo, "checkout", "-q", fork)
        before = commit(m="import re\n" + text)
        git(repo, "checkout", "-q", fork)
        forced = commit(m="import re\nx = 1\n" + text)

        new, lost = ["m.py:1 F401"], ("commit not found",)
        yield "branch alone", compare(repo, fork, head), []
        yield "error only after the merge", compare(repo, base, merge), new
        both = [*new, "other.py:1 F401"]
        # The error of other.py is in the base branch, not in the pull request.
        yield "old base.sha, wrong base", compare(repo, fork, merge), both
        yield "force push", compare(repo, before, forced), []
        yield "base not fetched", compare(clone(merge, 1), base, merge), lost
        yield "push of a new branch", compare(repo, "0" * 40, merge), lost
        yield "empty base", compare(repo, "", merge), lost
        yield "empty head", compare(repo, base, ""), lost

        def shell(folder, lines, **env):
            command = ("sh", "-c", lines, "sh", sys.executable, SCRIPT)
            return compare(folder, command=command, env=env)

        def ci(lines, at, depth, **env):
            return shell(clone(at, depth), lines, **env)

        merged = clone(merge, 2)
        write(merged, {"m.py": "import os\nimport re\n"})
        yield "files on disk not used", compare(merged, "HEAD^1", "HEAD"), new
        git(merged, "update-ref", "refs/remotes/origin/main", base)
        yield "local", shell(merged, LOCAL), [*new, "m.py:2 F401"]
        yield "CI, pull request", ci(PULL_REQUEST, merge, 2, PR_HEAD=head), new
        for title, at, depth, sha in (
            ("another head", merge, 2, base),
            ("no parents fetched", merge, 1, head),
            ("no merge commit", head, 2, head),
            ("no event", merge, 2, ""),
        ):
            done = ci(PULL_REQUEST, at, depth, PR_HEAD=sha)
            yield f"CI, pull request, {title}", done, ()
        for title, group, sha, want in (
            ("", base, merge, new),
            (", another head", base, head, ()),
            (", no event", "", "", ()),
        ):
            done = ci(MERGE_GROUP, merge, 1, BASE_SHA=group, HEAD_SHA=sha)
            yield f"CI, merge group{title}", done, want
        yield "CI, push of several commits", ci(PUSH, merge, 1, BEFORE=fork), both
        yield "CI, force push", ci(PUSH, forced, 1, BEFORE=before), []
        for title, sha in (("new branch", "0" * 40), ("no event", "")):
            yield f"CI, push, {title}", ci(PUSH, merge, 1, BEFORE=sha), ()


def same_second_result():
    """Change a file without a change of its size, in the second of the last commit."""
    with tempfile.TemporaryDirectory() as name:
        folder = pathlib.Path(name)
        git(folder, "init", "-q")
        git(folder, "config", "core.trustctime", "false")
        file, index = folder / "m.py", folder / ".git" / "index"
        write(folder, {"m.py": "import os\nprint(os)\n"})
        os.utime(file, (10**9, 10**9))
        git(folder, "add", "-A")
        git(folder, "commit", "-qm", "c")
        write(folder, {"m.py": "import os\nprint(12)\n"})
        for path in (file, index):
            os.utime(path, (10**9, 10**9))
        return compare(folder, "HEAD")


def broken_tool_results(tool):
    """Replace the tool with a program that fails."""
    config = {TOOLS[tool]["config"]: ""}
    for title, line in (
        ("silent failure", "exit 1"),
        ("no output", "exit 0"),
        ("output of another shape", "echo null"),
        ("killed", "kill -9 $$"),
    ):
        with tempfile.TemporaryDirectory() as name:
            folder = pathlib.Path(name)
            git(folder, "init", "-q")
            write(folder, {TOOLS[tool]["file"]: "x = 1\n", **config})
            git(folder, "add", "-A")
            git(folder, "commit", "-qm", "c")
            fake = folder / ".git" / "bin" / tool
            write(folder, {fake: f"#!/bin/sh\n{line}\n"})
            fake.chmod(0o755)
            env = {"PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}"}
            args = ("HEAD", "--tool", tool, "--config", *config)
            yield title, compare(folder, *args, env=env), ("comparison failed",)


def check(done, want):
    if isinstance(want, tuple):
        return done.returncode == 2 and all(part in done.stderr for part in want)
    # The first line has the totals, the last one the number of files.
    new = done.stdout.splitlines()[1:-1]
    return (
        done.returncode == (1 if want else 0)
        and len(new) == len(want)
        and all(line.startswith(start) for line, start in zip(new, want, strict=True))
    )


def count_check():
    """No tool gives two equal findings in these cases, so check the function itself."""
    sys.dont_write_bytecode = True
    from compare_findings import new_findings

    one = ("X1", "m.py", 1, 1, 0)
    return new_findings({}, Counter({one: 1}), Counter({one: 3})) == ["m.py:1 X1"] * 2


def results(tools):
    for tool in tools:
        cases = (*common_cases(tool), *special_cases(tool), *challenge_cases(tool))
        for title, base, new, want, *commands in cases:
            yield f"{tool}: {title}", result(tool, base, new, *commands), want
        for title, done, want in broken_tool_results(tool):
            yield f"{tool}: {title}", done, want
    if "ruff" in tools:
        for title, done, want in commit_results():
            yield f"two commits: {title}", done, want
        title = "ruff: same size, in the second of the last commit"
        yield title, same_second_result(), ["m.py:1 F401"]


def main():
    tools, wrong = sys.argv[1:] or list(TOOLS), 0
    if missing := [name for name in ("git", *tools) if not shutil.which(name)]:
        print(f"not in PATH: {', '.join(missing)}", file=sys.stderr)
        return 2
    for title, done, want in results(tools):
        good = check(done, want)
        wrong += not good
        text = " ".join((done.stdout + done.stderr).split())
        text = text if len(text) < 300 else f"{text[:150]} ... {text[-140:]}"
        mark = "ok   " if good else "WRONG"
        print(f"{mark} {title} (want {want}): {text}", flush=True)
    good = count_check()
    wrong += not good
    print(f"{'ok   ' if good else 'WRONG'} same finding once before, three times after")
    print(f"{wrong} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
