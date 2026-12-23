"""Check the artifact that the example brief asks the worker to write."""

from pathlib import Path

FACTS = ("CSV export", "Python 3.9", "login timeout")

text = Path(__file__).with_name("worker-output.md").read_text(encoding="utf-8")
lines = text.splitlines()
headings = [line for line in lines if line.startswith("# ")]
bullets = [line for line in lines if line.startswith("- ")]
missing = [fact for fact in FACTS if not any(fact in bullet for bullet in bullets)]
if len(headings) != 1 or len(bullets) != len(FACTS) or missing:
    raise SystemExit(
        f"headings={len(headings)} bullets={len(bullets)} missing={missing}"
    )
print("ok")
