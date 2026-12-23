"""Tests for the renewal dashboard handler and CLI adapter."""

import unittest
from datetime import date

from renewal_cli import renewal_line
from renewal_dashboard import renewal_payload

DUE = date(2031, 5, 20)


class DashboardTests(unittest.TestCase):
    def test_days_left_uses_supplied_date(self) -> None:
        cases = [
            ("ten days before", date(2031, 5, 10), 10),
            ("two days after", date(2031, 5, 22), -2),
        ]
        for name, evaluation_date, expected in cases:
            with self.subTest(name):
                payload = renewal_payload("R-1", DUE, evaluation_date)
                self.assertEqual(payload["days_left"], expected)


class CliTests(unittest.TestCase):
    def test_line_shows_due_date_and_days_left(self) -> None:
        line = renewal_line("R-1", DUE, date(2031, 5, 10))
        self.assertEqual(line, "R-1 due 2031-05-20 (10 days left)")


if __name__ == "__main__":
    unittest.main()
