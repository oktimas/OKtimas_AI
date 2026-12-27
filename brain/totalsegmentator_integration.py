"""TotalSegmentator integration for OKTIMAS.

TotalSegmentator (Apache 2.0) [936] — optional Python package bridge with OKTIMAS memory.
https://github.com/wasserth/TotalSegmentator

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TOTALSEGMENTATOR_AVAILABLE = False
_TOTALSEGMENTATOR_IMPORT_ERROR = None
try:
    import totalsegmentator  # type: ignore
    _TOTALSEGMENTATOR_AVAILABLE = True
    _TOTALSEGMENTATOR_IMPORT_ERROR = None
except BaseException as exc:
    _TOTALSEGMENTATOR_AVAILABLE = False
    _TOTALSEGMENTATOR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.totalsegmentator")
_ENV_REQUIRED = ()


def is_totalsegmentator_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TOTALSEGMENTATOR_AVAILABLE


def totalsegmentator_memory_add(text: str, namespace: str = "totalsegmentator") -> str:
    """Store a note in the OKTIMAS memory layer under the TotalSegmentator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def totalsegmentator_memory_search(query: str, namespace: str = "totalsegmentator", k: int = 3) -> list:
    """Search OKTIMAS memory for TotalSegmentator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def totalsegmentator_get_info() -> dict:
    """Return TotalSegmentator integration info for discovery/registry."""
    info = {
        "name": "TotalSegmentator",
        "repo": "https://github.com/wasserth/TotalSegmentator",
        "license": "Apache 2.0",
        "package": "TotalSegmentator",
        "available": _TOTALSEGMENTATOR_AVAILABLE,
        "load_error": _TOTALSEGMENTATOR_IMPORT_ERROR,
        "capabilities": [
            "is_totalsegmentator_available",
            "totalsegmentator_memory_add",
            "totalsegmentator_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_totalsegmentator_available",
    "totalsegmentator_memory_add",
    "totalsegmentator_memory_search",
    "totalsegmentator_get_info",
]

if _TOTALSEGMENTATOR_AVAILABLE:
    _logger.info("TotalSegmentator integration loaded")
else:
    _logger.debug("TotalSegmentator not available - no-op bridge")
