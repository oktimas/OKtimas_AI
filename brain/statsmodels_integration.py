"""statsmodels integration for OKTIMAS.

statsmodels (BSD-3-Clause) [B318] — optional Python package bridge with OKTIMAS memory.
https://github.com/statsmodels/statsmodels

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STATSMODELS_AVAILABLE = False
_STATSMODELS_IMPORT_ERROR = None
try:
    import statsmodels  # type: ignore
    _STATSMODELS_AVAILABLE = True
    _STATSMODELS_IMPORT_ERROR = None
except Exception as exc:
    _STATSMODELS_AVAILABLE = False
    _STATSMODELS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.statsmodels")
_ENV_REQUIRED = ()


def is_statsmodels_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STATSMODELS_AVAILABLE


def statsmodels_memory_add(text: str, namespace: str = "statsmodels") -> str:
    """Store a note in the OKTIMAS memory layer under the statsmodels namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def statsmodels_memory_search(query: str, namespace: str = "statsmodels", k: int = 3) -> list:
    """Search OKTIMAS memory for statsmodels notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def statsmodels_get_info() -> dict:
    """Return statsmodels integration info for discovery/registry."""
    info = {
        "name": "statsmodels",
        "repo": "https://github.com/statsmodels/statsmodels",
        "license": "BSD-3-Clause",
        "package": "statsmodels",
        "available": _STATSMODELS_AVAILABLE,
        "load_error": _STATSMODELS_IMPORT_ERROR,
        "capabilities": [
            "is_statsmodels_available",
            "statsmodels_memory_add",
            "statsmodels_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_statsmodels_available",
    "statsmodels_memory_add",
    "statsmodels_memory_search",
    "statsmodels_get_info",
]

if _STATSMODELS_AVAILABLE:
    _logger.info("statsmodels integration loaded")
else:
    _logger.debug("statsmodels not available - no-op bridge")
