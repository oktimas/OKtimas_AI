"""Redis Vector integration for OKTIMAS.

Redis Vector (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/redisventures/redis-vl-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDIS_VECTOR_URL',)
_REDIS_VECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDIS_VECTOR_ENDPOINT = _val
        break
_REDIS_VECTOR_AVAILABLE = bool(_REDIS_VECTOR_ENDPOINT)
_REDIS_VECTOR_IMPORT_ERROR = None if _REDIS_VECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Redis Vector adapter"
)


_logger = logging.getLogger("oktimas.redis_vector")


def is_redis_vector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDIS_VECTOR_AVAILABLE


def redis_vector_memory_add(text: str, namespace: str = "redis_vector") -> str:
    """Store a note in the OKTIMAS memory layer under the Redis Vector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redis_vector_memory_search(query: str, namespace: str = "redis_vector", k: int = 3) -> list:
    """Search OKTIMAS memory for Redis Vector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redis_vector_get_info() -> dict:
    """Return Redis Vector integration info for discovery/registry."""
    return {
        "name": "Redis Vector",
        "repo": "https://github.com/redisventures/redis-vl-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDIS_VECTOR_AVAILABLE,
        "load_error": _REDIS_VECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_redis_vector_available",
            "redis_vector_memory_add",
            "redis_vector_memory_search",
        ],
    }


__all__ = [
    "is_redis_vector_available",
    "redis_vector_memory_add",
    "redis_vector_memory_search",
    "redis_vector_get_info",
]

if _REDIS_VECTOR_AVAILABLE:
    _logger.info("Redis Vector adapter configured")
else:
    _logger.debug("Redis Vector adapter not configured")
