"""Moirai (uni2ts) integration for OKTIMAS.

Moirai (uni2ts) (unverified) [370] — optional Python package bridge with OKTIMAS memory.
https://github.com/SalesforceAIResearch/uni2ts

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UNI2TS_AVAILABLE = False
_UNI2TS_IMPORT_ERROR = None
try:
    import uni2ts  # type: ignore
    _UNI2TS_AVAILABLE = True
    _UNI2TS_IMPORT_ERROR = None
except BaseException as exc:
    _UNI2TS_AVAILABLE = False
    _UNI2TS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uni2ts")
_ENV_REQUIRED = ()


def is_uni2ts_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UNI2TS_AVAILABLE


def uni2ts_memory_add(text: str, namespace: str = "uni2ts") -> str:
    """Store a note in the OKTIMAS memory layer under the Moirai (uni2ts) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uni2ts_memory_search(query: str, namespace: str = "uni2ts", k: int = 3) -> list:
    """Search OKTIMAS memory for Moirai (uni2ts) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uni2ts_get_info() -> dict:
    """Return Moirai (uni2ts) integration info for discovery/registry."""
    info = {
        "name": "Moirai (uni2ts)",
        "repo": "https://github.com/SalesforceAIResearch/uni2ts",
        "license": "unverified",
        "package": "uni2ts",
        "available": _UNI2TS_AVAILABLE,
        "load_error": _UNI2TS_IMPORT_ERROR,
        "capabilities": [
            "is_uni2ts_available",
            "uni2ts_memory_add",
            "uni2ts_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uni2ts_available",
    "uni2ts_memory_add",
    "uni2ts_memory_search",
    "uni2ts_get_info",
]

if _UNI2TS_AVAILABLE:
    _logger.info("Moirai (uni2ts) integration loaded")
else:
    _logger.debug("Moirai (uni2ts) not available - no-op bridge")
