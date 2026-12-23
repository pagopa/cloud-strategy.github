"""Package CLI for subscription renewals."""

import argparse
from collections.abc import Sequence
from datetime import date


def renewal_line(renewal_id: str, due_date: date, evaluation_date: date) -> str:
    """Return the console line for one renewal."""
    days_left = (due_date - evaluation_date).days
    return f"{renewal_id} due {due_date.isoformat()} ({days_left} days left)"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Show one renewal.")
    parser.add_argument("renewal_id")
    parser.add_argument("--due", type=date.fromisoformat, required=True)
    parser.add_argument("--as-of", type=date.fromisoformat, required=True)
    args = parser.parse_args(argv)
    print(renewal_line(args.renewal_id, args.due, args.as_of))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
