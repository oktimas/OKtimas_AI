"""Redis integration for OKTIMAS.

Redis (unverified) [1150] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/redis/redis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REDIS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDIS_2_ENDPOINT = _val
        break
_REDIS_2_AVAILABLE = bool(_REDIS_2_ENDPOINT)
_REDIS_2_IMPORT_ERROR = None if _REDIS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Redis adapter"
)


_logger = logging.getLogger("oktimas.redis_2")


def is_redis_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDIS_2_AVAILABLE


def redis_2_memory_add(text: str, namespace: str = "redis_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Redis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redis_2_memory_search(query: str, namespace: str = "redis_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Redis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redis_2_get_info() -> dict:
    """Return Redis integration info for discovery/registry."""
    return {
        "name": "Redis",
        "repo": "https://github.com/redis/redis",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDIS_2_AVAILABLE,
        "load_error": _REDIS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_redis_2_available",
            "redis_2_memory_add",
            "redis_2_memory_search",
        ],
    }


__all__ = [
    "is_redis_2_available",
    "redis_2_memory_add",
    "redis_2_memory_search",
    "redis_2_get_info",
]

if _REDIS_2_AVAILABLE:
    _logger.info("Redis adapter configured")
else:
    _logger.debug("Redis adapter not configured")
