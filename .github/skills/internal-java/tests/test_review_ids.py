"""Check that each defect ID in the review reference names one row."""

import re
from collections import Counter
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "references/review-anti-patterns.md"


def test_defect_ids_stay_distinct_when_case_is_ignored() -> None:
    rows = re.findall(r"^\| ([A-Z]+-\w+) \|", REFERENCE.read_text("utf-8"), re.MULTILINE)
    assert rows
    repeated = [key for key, n in Counter(row.upper() for row in rows).items() if n > 1]
    assert repeated == []
