"""Validate identifiers and write them to an output file."""

import argparse
import re
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

IDENTIFIER = re.compile(r"[A-Z]{3}-[0-9]{4}")


def normalize_identifier(raw: str) -> str:
    """Return the canonical identifier, or raise ValueError."""
    candidate = raw.strip().upper()
    if not IDENTIFIER.fullmatch(candidate):
        raise ValueError(f"invalid identifier: {raw!r}")
    return candidate


def write_identifiers(values: Iterable[str], output: Path) -> int:
    """Write one canonical identifier per line and return the count."""
    identifiers = [normalize_identifier(value) for value in values]
    output.write_text("".join(f"{item}\n" for item in identifiers), encoding="utf-8")
    return len(identifiers)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export identifiers.")
    parser.add_argument("identifiers", nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        count = write_identifiers(args.identifiers, args.output)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print(f"wrote {count} identifiers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
