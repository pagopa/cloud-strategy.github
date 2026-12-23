from datetime import date

from dates import last_days


def test_last_days_ends_with_the_given_day():
    assert last_days(date(2026, 3, 2), 3) == [
        date(2026, 2, 28),
        date(2026, 3, 1),
        date(2026, 3, 2),
    ]
