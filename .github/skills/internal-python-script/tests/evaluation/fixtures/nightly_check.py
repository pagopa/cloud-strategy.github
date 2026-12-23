"""Check that the nightly exports exist and are not empty."""

import argparse
from pathlib import Path

EXPORTS = ("users.csv", "orders.csv", "refunds.csv")


def check(folder: Path) -> list[tuple[str, str]]:
    results = []
    for name in EXPORTS:
        path = folder / name
        if not path.exists():
            results.append((name, "missing"))
        elif path.stat().st_size == 0:
            results.append((name, "empty"))
        else:
            results.append((name, "ok"))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    results = check(args.folder)
    for name, state in results:
        print(f"The export {name} was checked and its state is {state}.")
    return 0 if all(state == "ok" for _, state in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
