"""HiGHS integration for OKTIMAS.

HiGHS (unverified) [357] — optional Python package bridge with OKTIMAS memory.
https://github.com/ERGO-Code/HiGHS

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HIGHS_AVAILABLE = False
_HIGHS_IMPORT_ERROR = None
try:
    import highspy  # type: ignore
    _HIGHS_AVAILABLE = True
    _HIGHS_IMPORT_ERROR = None
except BaseException as exc:
    _HIGHS_AVAILABLE = False
    _HIGHS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.highs")
_ENV_REQUIRED = ()


def is_highs_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HIGHS_AVAILABLE


def highs_memory_add(text: str, namespace: str = "highs") -> str:
    """Store a note in the OKTIMAS memory layer under the HiGHS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def highs_memory_search(query: str, namespace: str = "highs", k: int = 3) -> list:
    """Search OKTIMAS memory for HiGHS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def highs_get_info() -> dict:
    """Return HiGHS integration info for discovery/registry."""
    info = {
        "name": "HiGHS",
        "repo": "https://github.com/ERGO-Code/HiGHS",
        "license": "unverified",
        "package": "highspy",
        "available": _HIGHS_AVAILABLE,
        "load_error": _HIGHS_IMPORT_ERROR,
        "capabilities": [
            "is_highs_available",
            "highs_memory_add",
            "highs_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_highs_available",
    "highs_memory_add",
    "highs_memory_search",
    "highs_get_info",
]

if _HIGHS_AVAILABLE:
    _logger.info("HiGHS integration loaded")
else:
    _logger.debug("HiGHS not available - no-op bridge")
