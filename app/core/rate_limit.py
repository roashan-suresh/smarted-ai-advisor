# Rate limiter — sliding window, in-memory, per IP address
# Limits each IP to LIMIT messages per WINDOW seconds
#
# Note: with multiple Gunicorn workers each worker tracks independently,
# so the effective limit across all workers is LIMIT × num_workers.
# This is still sufficient to block bots. Redis would be needed for
# a strict global limit — overkill for current scale.

import time
from collections import defaultdict
from threading import Lock

LIMIT = 5    # max messages per IP per worker (4 workers × 5 = 20 effective per minute)
WINDOW = 60  # per 60 seconds

_store: dict[str, list[float]] = defaultdict(list)
_lock = Lock()


def is_rate_limited(ip: str) -> bool:
    """
    Return True if this IP has exceeded the rate limit.
    Automatically cleans up timestamps outside the current window.
    """
    now = time.time()
    cutoff = now - WINDOW

    with _lock:
        # Drop timestamps that are outside the sliding window
        _store[ip] = [t for t in _store[ip] if t > cutoff]

        if len(_store[ip]) >= LIMIT:
            return True

        _store[ip].append(now)
        return False
