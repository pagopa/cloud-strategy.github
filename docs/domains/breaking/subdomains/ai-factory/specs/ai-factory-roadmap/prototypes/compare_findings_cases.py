"""Run the prototype on small repositories, one case each."""

import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
BAD = "def {n}():\n    try:\n        go()\n    except:\n        stop()\n\n\n"
GOOD = "def {n}():\n    try:\n        go()\n    except OSError:\n        stop()\n\n\n"
BASE = "import os\n\n\nprint(os.name)\n\n\n" + BAD.format(n="a") + GOOD.format(n="b")

CASES = {
    "same text moves to another function (want 1)": {
        "m.py": BASE.replace(BAD.format(n="a"), GOOD.format(n="a")).replace(
            GOOD.format(n="b"), BAD.format(n="b")
        )
    },
    "only shifted lines (want 0)": {"m.py": "# title\n# more\n" + BASE},
    "import becomes unused, its line unchanged (want 1)": {
        "m.py": BASE.replace("print(os.name)", "print(1)")
    },
    "file renamed (want 0)": {"n.py": BASE},
    "file renamed, one error added (want 1)": {"n.py": BASE + BAD.format(n="c")},
    "error fixed (want 0)": {
        "m.py": BASE.replace(BAD.format(n="a"), GOOD.format(n="a"))
    },
    "old bad line reformatted (want 0, known limit)": {
        "m.py": BASE.replace("    except:\n", "    except :\n")
    },
}

for name, files in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:

        def git(*args):
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=t",
                    "-c",
                    "user.email=t@t",
                    "-c",
                    "commit.gpgsign=false",
                    "-c",
                    "core.hooksPath=/dev/null",
                    *args,
                ],
                cwd=tmp,
                check=True,
                capture_output=True,
            )

        git("init", "-q")
        (pathlib.Path(tmp) / "m.py").write_text(BASE)
        git("add", "-A")
        git("commit", "-qm", "base")
        (pathlib.Path(tmp) / "m.py").unlink()
        for path, text in files.items():
            (pathlib.Path(tmp) / path).write_text(text)
        git("add", "-A", "-N")
        git("add", "-A")
        out = subprocess.run(
            [sys.executable, HERE / "compare_findings.py", tmp, "HEAD"],
            capture_output=True,
            text=True, check=False,
        )
        print(f"{name}: {out.stdout.strip()}{out.stderr.strip()[-300:]}")
