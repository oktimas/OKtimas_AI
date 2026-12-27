"""Token-bucket rate limiting for OKTIMAS tools (security skill).

A single process-wide limiter guards expensive or sensitive tools; every call
returns an honest verdict (`allowed`, `remaining`, `retry_after_s`) instead of
silently throttling.  Thread-safe, no third-party dependency, monotonic clock.

    LIMITER.allow("web_search", cost=1)
    { "allowed": True, "remaining": 19.0, "retry_after_s": 0.0 }

    tool_rate_limit(action="check", key="web_search", cost=2)
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Any, Dict

__all__ = ["TokenBucket", "RateLimiter", "LIMITER", "tool_rate_limit"]


@dataclass
class TokenBucket:
    capacity: float
    refill_per_s: float
    tokens: float = -1.0
    last: float = 0.0

    def __post_init__(self) -> None:
        if self.tokens < 0:
            self.tokens = self.capacity
        if not self.last:
            self.last = time.monotonic()

    def _refill(self, now: float) -> None:
        elapsed = max(0.0, now - self.last)
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_per_s)
        self.last = now

    def take(self, cost: float = 1.0) -> Dict[str, Any]:
        now = time.monotonic()
        self._refill(now)
        if cost <= 0:
            return {"allowed": False, "error": "cost must be > 0",
                    "remaining": round(self.tokens, 2), "retry_after_s": 0.0}
        if self.tokens >= cost:
            self.tokens -= cost
            return {"allowed": True, "remaining": round(self.tokens, 2),
                    "retry_after_s": 0.0}
        need = cost - self.tokens
        wait = need / self.refill_per_s if self.refill_per_s > 0 else float("inf")
        return {"allowed": False, "remaining": round(self.tokens, 2),
                "retry_after_s": round(min(wait, 3600.0), 3)}


class RateLimiter:
    def __init__(self, capacity: float = 20.0, refill_per_s: float = 2.0) -> None:
        self.capacity = float(capacity)
        self.refill_per_s = float(refill_per_s)
        self._buckets: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def bucket(self, key: str, capacity: float | None = None,
               refill_per_s: float | None = None) -> TokenBucket:
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = TokenBucket(
                    capacity=float(capacity if capacity is not None else self.capacity),
                    refill_per_s=float(refill_per_s if refill_per_s is not None
                                       else self.refill_per_s))
                self._buckets[key] = bucket
            return bucket

    def allow(self, key: str, cost: float = 1.0, capacity: float | None = None,
              refill_per_s: float | None = None) -> Dict[str, Any]:
        bucket = self.bucket(key, capacity, refill_per_s)
        with self._lock:
            verdict = bucket.take(cost)
        verdict["key"] = key
        return verdict

    def status(self) -> Dict[str, Any]:
        with self._lock:
            return {"ok": True, "buckets": {
                key: {"capacity": b.capacity, "refill_per_s": b.refill_per_s,
                      "tokens": round(b.tokens, 2)} for key, b in self._buckets.items()}}


LIMITER = RateLimiter()


def tool_rate_limit(action: str = "status", key: str = "default", cost: float = 1.0,
                    capacity: float | None = None,
                    refill_per_s: float | None = None) -> Dict[str, Any]:
    """Registry entry: status | check <key> | reset."""
    act = str(action or "status").strip().lower()
    if act == "status":
        return LIMITER.status()
    if act == "check":
        return {"ok": True, **LIMITER.allow(key, cost=cost, capacity=capacity,
                                            refill_per_s=refill_per_s)}
    if act == "reset":
        with LIMITER._lock:  # noqa: SLF001 - intentional, documented global reset
            LIMITER._buckets.pop(key, None)
        return {"ok": True, "reset": key}
    return {"ok": False, "error": "action: status | check | reset"}
