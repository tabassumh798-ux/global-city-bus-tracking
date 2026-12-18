"""In-memory rate limiter and shared Flask helpers."""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from functools import wraps
from typing import Callable

from flask import jsonify, request


class SlidingWindowRateLimiter:
    """Thread-safe sliding window rate limiter keyed by client IP and route bucket."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, max_requests: int, window_seconds: int = 60) -> tuple[bool, int]:
        now = time.time()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= max_requests:
                retry_after = max(1, int(q[0] + window_seconds - now))
                return False, retry_after
            q.append(now)
            return True, 0

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def limit_requests(bucket: str, max_per_min_fn: Callable[[], int]):
    """Decorator enforcing per-IP sliding window rate limits."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            client_ip = request.headers.get("X-Forwarded-For", request.remote_addr or "unknown").split(",")[0].strip()
            device_id = request.headers.get("X-Device-Id", "")
            key = f"{bucket}:{client_ip}:{device_id}"
            allowed, retry_after = rate_limiter.allow(key, max_per_min_fn(), 60)
            if not allowed:
                resp = jsonify({"error": "Rate limit exceeded", "retry_after_seconds": retry_after})
                resp.status_code = 429
                resp.headers["Retry-After"] = str(retry_after)
                return resp
            return fn(*args, **kwargs)

        return wrapper

    return decorator
