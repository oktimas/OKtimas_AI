"""bhavsec/reconspider integration for OKTIMAS.

bhavsec/reconspider (GPL-3.0) [1245] — optional Python package bridge with OKTIMAS memory.
https://github.com/bhavsec/reconspider

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RECONSPIDER_AVAILABLE = False
_RECONSPIDER_IMPORT_ERROR = None
try:
    import reconspider  # type: ignore
    _RECONSPIDER_AVAILABLE = True
    _RECONSPIDER_IMPORT_ERROR = None
except BaseException as exc:
    _RECONSPIDER_AVAILABLE = False
    _RECONSPIDER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.reconspider")
_ENV_REQUIRED = ()


def is_reconspider_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RECONSPIDER_AVAILABLE


def reconspider_memory_add(text: str, namespace: str = "reconspider") -> str:
    """Store a note in the OKTIMAS memory layer under the bhavsec/reconspider namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reconspider_memory_search(query: str, namespace: str = "reconspider", k: int = 3) -> list:
    """Search OKTIMAS memory for bhavsec/reconspider notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reconspider_get_info() -> dict:
    """Return bhavsec/reconspider integration info for discovery/registry."""
    info = {
        "name": "bhavsec/reconspider",
        "repo": "https://github.com/bhavsec/reconspider",
        "license": "GPL-3.0",
        "package": "ReconSpider",
        "available": _RECONSPIDER_AVAILABLE,
        "load_error": _RECONSPIDER_IMPORT_ERROR,
        "capabilities": [
            "is_reconspider_available",
            "reconspider_memory_add",
            "reconspider_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_reconspider_available",
    "reconspider_memory_add",
    "reconspider_memory_search",
    "reconspider_get_info",
]

if _RECONSPIDER_AVAILABLE:
    _logger.info("bhavsec/reconspider integration loaded")
else:
    _logger.debug("bhavsec/reconspider not available - no-op bridge")
