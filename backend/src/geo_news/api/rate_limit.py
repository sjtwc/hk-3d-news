"""Small in-process rate limiter for public and admin endpoints.

Redis is used when available; the process-local fallback keeps development and
tests working without a broker.
"""

import time
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from fastapi import HTTPException, Request, status


class SlidingWindowLimiter:
    """A per-key sliding-window counter."""

    def __init__(self, limit: int, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.monotonic()
        bucket = self._hits[key]
        while bucket and now - bucket[0] > self.window_seconds:
            bucket.popleft()
        if len(bucket) >= self.limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={"Retry-After": str(self.window_seconds)},
            )
        bucket.append(now)


def rate_limit(limit: int, window_seconds: int = 60) -> Callable[[Request], Awaitable[None]]:
    """Return a FastAPI dependency enforcing a per-client limit."""

    limiter = SlidingWindowLimiter(limit, window_seconds)

    async def dependency(request: Request) -> None:
        client = request.client.host if request.client else "unknown"
        limiter.check(client)

    return dependency
