"""RedisVL integration for OKTIMAS.

RedisVL (MIT License) [242] — optional Python package bridge with OKTIMAS memory.
https://github.com/redis/redis-vl-python

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REDISVL_AVAILABLE = False
_REDISVL_IMPORT_ERROR = None
try:
    import redisvl  # type: ignore
    _REDISVL_AVAILABLE = True
    _REDISVL_IMPORT_ERROR = None
except BaseException as exc:
    _REDISVL_AVAILABLE = False
    _REDISVL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.redisvl")
_ENV_REQUIRED = ('REDISVL_URL',)


def is_redisvl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REDISVL_AVAILABLE


def redisvl_memory_add(text: str, namespace: str = "redisvl") -> str:
    """Store a note in the OKTIMAS memory layer under the RedisVL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redisvl_memory_search(query: str, namespace: str = "redisvl", k: int = 3) -> list:
    """Search OKTIMAS memory for RedisVL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redisvl_get_info() -> dict:
    """Return RedisVL integration info for discovery/registry."""
    info = {
        "name": "RedisVL",
        "repo": "https://github.com/redis/redis-vl-python",
        "license": "MIT License",
        "package": "redisvl",
        "available": _REDISVL_AVAILABLE,
        "load_error": _REDISVL_IMPORT_ERROR,
        "capabilities": [
            "is_redisvl_available",
            "redisvl_memory_add",
            "redisvl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_redisvl_available",
    "redisvl_memory_add",
    "redisvl_memory_search",
    "redisvl_get_info",
]

if _REDISVL_AVAILABLE:
    _logger.info("RedisVL integration loaded")
else:
    _logger.debug("RedisVL not available - no-op bridge")
