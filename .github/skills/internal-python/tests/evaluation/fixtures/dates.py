"""Date helpers."""

from datetime import date, timedelta


def last_days(end: date, count: int) -> list[date]:
    """Return the last `count` days up to `end`, oldest first."""
    return [end - timedelta(days=offset) for offset in range(count, 0, -1)]
