"""zilliztech/GPTCache integration for OKTIMAS.

zilliztech/GPTCache (MIT) [1669] — optional Python package bridge with OKTIMAS memory.
https://github.com/zilliztech/GPTCache

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GPTCACHE_AVAILABLE = False
_GPTCACHE_IMPORT_ERROR = None
try:
    import gptcache  # type: ignore
    _GPTCACHE_AVAILABLE = True
    _GPTCACHE_IMPORT_ERROR = None
except Exception as exc:
    _GPTCACHE_AVAILABLE = False
    _GPTCACHE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gptcache")
_ENV_REQUIRED = ()


def is_gptcache_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GPTCACHE_AVAILABLE


def gptcache_memory_add(text: str, namespace: str = "gptcache") -> str:
    """Store a note in the OKTIMAS memory layer under the zilliztech/GPTCache namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptcache_memory_search(query: str, namespace: str = "gptcache", k: int = 3) -> list:
    """Search OKTIMAS memory for zilliztech/GPTCache notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptcache_get_info() -> dict:
    """Return zilliztech/GPTCache integration info for discovery/registry."""
    info = {
        "name": "zilliztech/GPTCache",
        "repo": "https://github.com/zilliztech/GPTCache",
        "license": "MIT",
        "package": "gptcache",
        "available": _GPTCACHE_AVAILABLE,
        "load_error": _GPTCACHE_IMPORT_ERROR,
        "capabilities": [
            "is_gptcache_available",
            "gptcache_memory_add",
            "gptcache_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gptcache_available",
    "gptcache_memory_add",
    "gptcache_memory_search",
    "gptcache_get_info",
]

if _GPTCACHE_AVAILABLE:
    _logger.info("zilliztech/GPTCache integration loaded")
else:
    _logger.debug("zilliztech/GPTCache not available - no-op bridge")
