"""statsmodels/statsmodels integration for OKTIMAS.

statsmodels/statsmodels (unverified) [1301] — optional Python package bridge with OKTIMAS memory.
https://github.com/statsmodels/statsmodels

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STATSMODELS_2_AVAILABLE = False
_STATSMODELS_2_IMPORT_ERROR = None
try:
    import statsmodels  # type: ignore
    _STATSMODELS_2_AVAILABLE = True
    _STATSMODELS_2_IMPORT_ERROR = None
except BaseException as exc:
    _STATSMODELS_2_AVAILABLE = False
    _STATSMODELS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.statsmodels_2")
_ENV_REQUIRED = ()


def is_statsmodels_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STATSMODELS_2_AVAILABLE


def statsmodels_2_memory_add(text: str, namespace: str = "statsmodels_2") -> str:
    """Store a note in the OKTIMAS memory layer under the statsmodels/statsmodels namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def statsmodels_2_memory_search(query: str, namespace: str = "statsmodels_2", k: int = 3) -> list:
    """Search OKTIMAS memory for statsmodels/statsmodels notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def statsmodels_2_get_info() -> dict:
    """Return statsmodels/statsmodels integration info for discovery/registry."""
    info = {
        "name": "statsmodels/statsmodels",
        "repo": "https://github.com/statsmodels/statsmodels",
        "license": "unverified",
        "package": "statsmodels",
        "available": _STATSMODELS_2_AVAILABLE,
        "load_error": _STATSMODELS_2_IMPORT_ERROR,
        "capabilities": [
            "is_statsmodels_2_available",
            "statsmodels_2_memory_add",
            "statsmodels_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_statsmodels_2_available",
    "statsmodels_2_memory_add",
    "statsmodels_2_memory_search",
    "statsmodels_2_get_info",
]

if _STATSMODELS_2_AVAILABLE:
    _logger.info("statsmodels/statsmodels integration loaded")
else:
    _logger.debug("statsmodels/statsmodels not available - no-op bridge")
