"""Send queued items to the upload server in batches."""

import time
from collections.abc import Callable, Sequence

BATCH_SIZE = 50
PAUSE_SECONDS = 0.2


def send_all(items: Sequence[str], send: Callable[[Sequence[str]], None]) -> int:
    """Send every item and return the number sent."""
    for start in range(0, len(items), BATCH_SIZE):
        send(items[start : start + BATCH_SIZE])
        time.sleep(PAUSE_SECONDS)
    return len(items)
