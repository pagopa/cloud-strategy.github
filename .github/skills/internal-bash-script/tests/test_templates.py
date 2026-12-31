"""Run the published templates and check what an operator observes."""

import os
import re
import shutil
import signal
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1]
DASH = shutil.which("dash")
PRELUDE = """usage() { printf '%s\\n' 'Usage: ./tool.sh'; }
log_error() { printf '%s\\n' "$*" >&2; }
"""
# Reports readiness itself: a signal sent between fork and exec would be lost.
WAITING_CHILD = """import signal, sys, time
signal.signal(signal.SIGINT, signal.SIG_DFL)
print(sys.argv[1], flush=True)
time.sleep(30)
"""


def template(heading: str) -> str:
    text = (BUNDLE / "references/templates.md").read_text(encoding="utf-8")
    match = re.search(
        rf"^## {re.escape(heading)}\n\n```\w+\n(.*?)```", text, re.DOTALL | re.MULTILINE
    )
    assert match, heading
    return match.group(1)


def environment(tmp_path: Path) -> dict[str, str]:
    return {
        "PATH": os.defpath,
        "HOME": str(tmp_path),
        "TMPDIR": str(tmp_path),
        "LC_ALL": "C",
    }


@pytest.mark.parametrize(
    ("heading", "interpreter", "prelude"),
    [
        ("Bash Minimal Template", "/bin/bash", ""),
        ("POSIX sh Minimal Template", "/bin/sh", ""),
        ("Bash Argument Parsing Pattern", "/bin/bash", PRELUDE),
        ("POSIX sh Argument Parsing Pattern", "/bin/sh", PRELUDE),
    ],
)
@pytest.mark.parametrize(
    ("argument", "status", "stream", "silent"),
    [("--help", 0, "stdout", "stderr"), ("--unknown", 1, "stderr", "stdout")],
)
def test_usage_reaches_the_stream_its_reader_expects(
    tmp_path: Path,
    heading: str,
    interpreter: str,
    prelude: str,
    argument: str,
    status: int,
    stream: str,
    silent: str,
) -> None:
    script = tmp_path / "tool.sh"
    script.write_text(prelude + template(heading), encoding="utf-8")

    result = subprocess.run(
        [interpreter, str(script), argument],
        cwd=tmp_path,
        env=environment(tmp_path),
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    assert result.returncode == status, result.stderr
    assert "Usage" in getattr(result, stream)
    assert getattr(result, silent) == ""


@pytest.mark.skipif(DASH is None, reason="dash is not installed")
@pytest.mark.parametrize("status", [0, 3])
def test_posix_cleanup_keeps_the_exit_status(tmp_path: Path, status: int) -> None:
    script = tmp_path / "tool.sh"
    script.write_text(
        f"set -eu\n{template('POSIX sh Cleanup Helper')}"
        f"printf '%s\\n' \"$TMP_DIR\"\nexit {status}\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [str(DASH), str(script)],
        env=environment(tmp_path),
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    assert result.returncode == status, result.stderr
    assert not Path(result.stdout.strip()).exists()


@pytest.mark.skipif(DASH is None, reason="dash is not installed")
@pytest.mark.parametrize(
    ("sent", "status"),
    [(signal.SIGHUP, 129), (signal.SIGINT, 130), (signal.SIGTERM, 143)],
)
def test_posix_cleanup_runs_after_a_signal(
    tmp_path: Path, sent: signal.Signals, status: int
) -> None:
    script = tmp_path / "tool.sh"
    script.write_text(
        f"set -eu\n{template('POSIX sh Cleanup Helper')}"
        '"$PYTHON" -c "$WAITING_CHILD" "$TMP_DIR"\n',
        encoding="utf-8",
    )

    # A background test runner can hand down an ignored SIGINT.
    with subprocess.Popen(
        [str(DASH), str(script)],
        env=environment(tmp_path)
        | {"PYTHON": sys.executable, "WAITING_CHILD": WAITING_CHILD},
        stdout=subprocess.PIPE,
        text=True,
        start_new_session=True,
        preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL),
    ) as process:
        assert process.stdout is not None
        temporary = Path(process.stdout.readline().strip())
        assert temporary.is_dir()
        os.killpg(process.pid, sent)
        returncode = process.wait(timeout=10)

    assert not temporary.exists()
    assert returncode == status


def run_excerpt(tmp_path: Path, body: str, secret: str) -> str:
    (tmp_path / "body").write_text(body, encoding="utf-8")
    script = tmp_path / "tool.sh"
    script.write_text(
        f"set -euo pipefail\n{template('Bash Bounded Excerpt')}"
        "print_excerpt body \"$SECRET\"\nprintf '%s\\n' after\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        ["/bin/bash", str(script)],
        cwd=tmp_path,
        env=environment(tmp_path) | {"SECRET": secret},
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_excerpt_counts_what_a_large_body_hides(tmp_path: Path) -> None:
    output = run_excerpt(tmp_path, "x" * 1_000_000, "s3cret")

    assert output == f"{'x' * 500}\n… omitted 999500 bytes\nafter\n"


def test_excerpt_leaves_a_short_body_whole(tmp_path: Path) -> None:
    assert run_excerpt(tmp_path, "not found", "s3cret") == "not found\nafter\n"


@pytest.mark.parametrize("position", [0, 497])
def test_excerpt_hides_a_secret_even_at_the_cut(tmp_path: Path, position: int) -> None:
    body = "x" * position + "s3cret*[a]" + "y" * 600

    output = run_excerpt(tmp_path, body, "s3cret*[a]")

    assert "s3c" not in output
    assert "omitted" in output


def test_excerpt_hides_a_partial_secret_after_other_redactions(tmp_path: Path) -> None:
    secret = "T" + "k" * 39
    body = secret * 3 + "y" * 410 + secret + "z" * 600

    assert "Tk" not in run_excerpt(tmp_path, body, secret)


@pytest.mark.parametrize(
    ("body", "secret", "expected"),
    [
        pytest.param(
            "s3cret " * 70 + "FAILED",
            "s3cret",
            "[redacted] " * 70 + "FAILED\n",
            id="redaction-grows-the-text",
        ),
        pytest.param(
            "k" * 40 + "y" * 480,
            "k" * 40,
            "[redacted]" + "y" * 460 + "\n… omitted 20 bytes\n",
            id="redaction-shrinks-the-text",
        ),
        pytest.param(
            "q" * 3000,
            "q" * 2000,
            "*" * 500 + "\n… omitted 2500 bytes\n",
            id="secret-longer-than-the-excerpt",
        ),
        pytest.param("xyz\n", "xyz\n", "[redacted]\n", id="secret-ends-with-newline"),
        pytest.param("a[b]c", "a[b]c", "[redacted]\n", id="glob-characters"),
        pytest.param("a\x02b", "a\x02b", "[redacted]\n", id="control-byte"),
        pytest.param(
            "\0".join("log s3cret end"), "s3cret", "log [redacted] end\n", id="utf-16"
        ),
        pytest.param("***\n", "xyz", "***\n", id="stars-are-not-a-secret"),
    ],
)
def test_excerpt_shows_exactly_the_first_500_bytes(
    tmp_path: Path, body: str, secret: str, expected: str
) -> None:
    assert run_excerpt(tmp_path, body, secret) == f"{expected}after\n"
