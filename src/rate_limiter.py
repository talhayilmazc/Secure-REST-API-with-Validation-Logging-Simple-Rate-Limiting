
import time
from typing import Dict, Tuple


class SimpleRateLimiter:
    """Very simple in-memory rate limiter per key (e.g., client IP).

    Not suitable for production use (no persistence or shared storage),
    but good for demos, learning and small single-instance services.
    """

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        # key -> (window_start_timestamp, count)
        self._counters: Dict[str, Tuple[float, int]] = {}

    def is_allowed(self, key: str) -> bool:
        now = time.time()
        window_start, count = self._counters.get(key, (now, 0))

        # Window expired -> reset
        if now - window_start > self.window_seconds:
            window_start = now
            count = 0

        count += 1
        self._counters[key] = (window_start, count)
        return count <= self.max_requests
