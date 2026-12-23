"""Sizes such as 10KB or 2GB, as a number of bytes."""

FACTORS = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}


def parse_size(text: str) -> int:
    for unit in ("KB", "MB", "GB", "B"):
        if text.endswith(unit):
            return int(text.removesuffix(unit)) * FACTORS[unit]
    raise ValueError(f"unknown unit in {text!r}")
