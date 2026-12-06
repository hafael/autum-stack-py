from collections import defaultdict, deque
import time
from typing import Deque, Dict

from fastapi import HTTPException, Request, status

from .config import settings
from .i18n import t


class InMemoryRateLimiter:
    """Simple sliding-window rate limiter keyed by client IP and route scope."""

    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)

    def reset(self) -> None:
        self._hits.clear()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        bucket = self._hits[key]
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= max_requests:
            retry_after = max(1, int(bucket[0] + window_seconds - now))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=t("auth.rate_limit_exceeded"),
                headers={"Retry-After": str(retry_after)},
            )

        bucket.append(now)


rate_limiter = InMemoryRateLimiter()


def rate_limit_auth(scope: str):
    """FastAPI dependency that enforces auth endpoint rate limiting."""

    def _dependency(request: Request) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        elif request.client:
            client_ip = request.client.host
        else:
            client_ip = "unknown"
        rate_limiter.check(
            key=f"{scope}:{client_ip}",
            max_requests=settings.RATE_LIMIT_AUTH_MAX_REQUESTS,
            window_seconds=settings.RATE_LIMIT_AUTH_WINDOW_SECONDS,
        )

    return _dependency
