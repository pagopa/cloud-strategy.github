"""Run the prototype on small repositories, one case each.

Usage: compare_findings_cases.py [TOOL ...]
"""

import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
GIT = "git -c user.name=t -c user.email=t@t -c commit.gpgsign=false -c core.hooksPath=/dev/null"
FAILS = "exit 2"

TFLINT = 'plugin "terraform" {\n  enabled = true\n  preset  = "all"\n}\n'
TFLINT += 'rule "terraform_standard_module_structure" {\n  enabled = false\n}\n'
YAMLLINT = "rules:\n  octal-values: {forbid-implicit-octal: true}\n"
YAMLLINT += "  anchors: {forbid-undeclared-aliases: true}\n"
JOB = "  {n}:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo "

# "loses" edits one line and makes a different line wrong. "off" is a configuration
# without the rule that finds the "bad" text.
TOOLS = {
    "ruff": {
        "file": "m.py",
        "config": None,
        "head": "import os\n\n\nprint(os.name)\n\n\n",
        "bad": "def {n}():\n    try:\n        go()\n    except:\n        stop()\n\n\n",
        "good": "def {n}():\n    try:\n        go()\n    except OSError:\n        stop()\n\n\n",
        "edit": ("    except:\n", "    except :\n"),
        "loses": ("print(os.name)", "print(1)"),
        "broken": "def (\n",
    },
    "yamllint": {
        "file": "m.yaml",
        "config": ".yamllint.yaml",
        "on": YAMLLINT,
        "off": YAMLLINT.replace("true}", "false}", 1),
        "head": "first: &x 1\nsecond: *x\n",
        "bad": "{n}:\n  id: 012\n",
        "good": "{n}:\n  id: '012'\n",
        "edit": ("id: 012", "id:  012"),
        "loses": ("&x ", ""),
        "broken": "a: [\n",
    },
    "zizmor": {
        "file": ".github/workflows/m.yml",
        "config": ".github/zizmor.yml",
        "on": "rules: {}\n",
        "off": "rules: {template-injection: {disable: true}}\n",
        "head": "on: issues\npermissions: {}\njobs:\n",
        "bad": JOB + "${{{{ github.event.issue.title }}}}\n",
        "good": JOB + "hello\n",
        "edit": ("echo ${{", "echo  ${{"),
        # The workflow and each of the two jobs then have too many permissions.
        "loses": ("permissions: {}\n", ""),
        "loses_new": 3,
        "broken": "on: push\njobs: [\n",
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
        "broken": 'variable "x" {\n',
    },
}


def common_cases(tool):
    """Yield name, base files, new files, and the expected result."""
    t = TOOLS[tool]
    name, config = t["file"], {t["config"]: t["on"]} if t["config"] else {}
    other = name.replace("m.", "n.")
    bad, good = (lambda n: t["bad"].format(n=n)), (lambda n: t["good"].format(n=n))
    text = t["head"] + bad("a") + good("b")

    def case(title, files, want, base=None):
        return title, base or {name: text, **config}, {**config, **files}, want

    swapped = t["head"] + good("a") + bad("b")
    yield case("same text moves to another block", {name: swapped}, 1)
    yield case("only shifted lines", {name: "# title\n# more\n" + text}, 0)
    loses = {name: text.replace(*t["loses"])}
    yield case("another line becomes wrong, unchanged", loses, t.get("loses_new", 1))
    yield case("file renamed", {other: text}, 0)
    yield case("file renamed, one error added", {other: text + bad("c")}, 1)
    yield case("error fixed", {name: t["head"] + good("a") + good("b")}, 0)
    yield case("old bad line edited, known limit", {name: text.replace(*t["edit"])}, 1)

    broken = {name: text, name.replace("m.", "z."): t["broken"]}
    yield case("new file cannot be parsed", broken, FAILS)
    yield case("base file cannot be parsed", {name: text}, FAILS, {**broken, **config})
    yield case("tool reads no file", {"README.md": "x\n"}, FAILS)
    yield case(
        "first file of its kind", {name: text}, 1, {"README.md": "x\n", **config}
    )
    if config:
        off = {name: text, t["config"]: t["off"]}
        yield case("change turns the rule on", {name: text}, 0, off)
        yield case("rule on and new error", {name: text + bad("c")}, 1, off)
        gone = {name: text, "README.md": "x\n"}
        yield "configuration removed", {name: text, **config}, gone, FAILS
        wrong = {name: text, t["config"]: "rules: [\n"}
        yield case("configuration not valid", wrong, FAILS)


def special_cases(tool):
    t = TOOLS[tool]
    config = {t["config"]: t["on"]} if t["config"] else {}
    if tool == "ruff":
        line = "from os import name, sep\n\nprint({})\n"
        old, new = {"m.py": line.format("sep")}, {"m.py": line.format("name")}
        yield "one line, one error fixed and one added", old, new, 1
        latin = {"m.py": "x = 1\n", "n.py": b'import os\nx = "\xe9\x81"\n'}
        yield "file that is not UTF-8", {"m.py": "x = 1\n"}, latin, FAILS
    if tool == "yamllint":
        old = {"m.yaml": "a: 012\n", **config}
        yield "file that is not UTF-8", old, {**old, "n.yaml": b"a: \xe9\x81\n"}, FAILS
        yield "hidden folder", old, {**old, ".x/n.yaml": "a: 012\n"}, 1
        name, text = "é m.yaml", "a: 012\n"
        new = {name: "# t\n" + text, **config}
        yield "name with a space and an accent", {name: text, **config}, new, 0
        old = {"m.yaml": "text\n---\na: 1\nb: 012\n", **config}
        new = {"m.yaml": "++ x\ntext\n---\na: 1\nc: 1\nb: 012\n", **config}
        yield "added line looks like a diff header", old, new, 0
    if tool == "zizmor":
        name, tail = t["file"], "permissions: {}\njobs:\n" + t["good"].format(n="a")
        old = {name: "on:\n  pull_request_target:\n" + tail, **config}
        new = {name: "on:\n  workflow_run: {workflows: [x]}\n" + tail, **config}
        yield "trigger replaced, line of on: unchanged", old, new, 1
        text = t["head"].replace("permissions: {}\n", "")
        text += t["good"].format(n="a") + t["good"].format(n="b")
        new = {name: "name: x\n" + text.replace("on: issues", "on: [issues]"), **config}
        yield (
            "whole workflow finding, first line edited",
            {name: text, **config},
            new,
            0,
        )
        run = "      - run: |\n          echo ${{ github.event.issue.title }}\n"
        text = t["head"] + t["good"].format(n="a") + run
        new = {name: text + "          echo ${{ github.event.issue.body }}\n", **config}
        yield "second error in the same script", {name: text, **config}, new, 1
    if tool == "tflint":
        text = 'resource "aws_s3_bucket" "a" {}\n'
        old = {"m.tf": text, **config}
        yield (
            "folder finding, first line moves",
            old,
            {**old, "m.tf": "# t\n" + text},
            0,
        )
        extra = {**old, "a.tf": 'resource "aws_s3_bucket" "b" {}\n'}
        yield "folder finding, file added", old, extra, 0
        yield "folder finding, new folder", old, {**old, "x/m.tf": text}, 2
        old, new = {"x/m.tf": text, **config}, {"y/m.tf": text, **config}
        yield "folder finding, folder renamed, known limit", old, new, 2
        old = {"m.tf": text, **config}
        hidden = {**old, ".x/m.tf": t["head"] + t["bad"].format(n="a")}
        yield "hidden folder", old, hidden, 1
        plugin = 'plugin "no" {\n  enabled = true\n}\n'
        yield (
            "plugin not installed",
            old,
            {**old, ".tflint.hcl": TFLINT + plugin},
            FAILS,
        )


def write(folder, files):
    for path, text in files.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(text if isinstance(text, bytes) else text.encode())


def result(tool, base, new):
    with tempfile.TemporaryDirectory() as name:
        folder = pathlib.Path(name)

        def git(*args):
            subprocess.run(
                [*GIT.split(), *args], cwd=name, check=True, capture_output=True
            )

        git("init", "-q")
        write(folder, base)
        git("add", "-A")
        git("commit", "-qm", "base")
        git("rm", "-rqf", ".")
        write(folder, new)
        command = [sys.executable, HERE / "compare_findings.py", name, "HEAD"]
        command += ["--tool", tool]
        if TOOLS[tool]["config"]:
            command += ["--config", TOOLS[tool]["config"]]
        out = subprocess.run(command, capture_output=True, text=True, check=False)
    if out.returncode == 2:
        return FAILS, " ".join(out.stderr.split())[:160]
    first, *rest = out.stdout.splitlines()
    count = int(first.rsplit(" ", 1)[1])
    if out.returncode != (1 if count else 0):
        return f"exit {out.returncode}", out.stderr[-300:]
    return count, "; ".join([first, *rest])


def main():
    wrong = 0
    for tool in sys.argv[1:] or TOOLS:
        for title, base, new, want in (*common_cases(tool), *special_cases(tool)):
            got, detail = result(tool, base, new)
            wrong += got != want
            mark = "ok   " if got == want else "WRONG"
            print(f"{mark} {tool}: {title} (want {want}): {detail}", flush=True)
    print(f"{wrong} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
