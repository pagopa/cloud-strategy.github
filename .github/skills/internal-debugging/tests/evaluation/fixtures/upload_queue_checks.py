"""Checks for the upload queue."""

import unittest
from collections.abc import Sequence
from unittest import mock

import upload_queue


class SendAllTests(unittest.TestCase):
    def test_sends_every_item(self) -> None:
        received: list[str] = []

        def send(batch: Sequence[str]) -> None:
            received.extend(batch)

        items = [f"item-{number}" for number in range(120)]
        self.assertEqual(upload_queue.send_all(items, send), 120)
        self.assertEqual(received, items)

    def test_pause_between_batches(self) -> None:
        with mock.patch("time.sleep") as pause:
            upload_queue.send_all(["item"] * 120, lambda batch: None)
        self.assertEqual(pause.call_count, 3)


if __name__ == "__main__":
    unittest.main()
