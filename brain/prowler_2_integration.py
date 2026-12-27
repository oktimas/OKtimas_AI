"""prowler integration for OKTIMAS.

prowler (unverified) [1591] — optional Python package bridge with OKTIMAS memory.
https://github.com/prowler-cloud/prowler

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PROWLER_2_AVAILABLE = False
_PROWLER_2_IMPORT_ERROR = None
try:
    import prowler  # type: ignore
    _PROWLER_2_AVAILABLE = True
    _PROWLER_2_IMPORT_ERROR = None
except BaseException as exc:
    _PROWLER_2_AVAILABLE = False
    _PROWLER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.prowler_2")
_ENV_REQUIRED = ()


def is_prowler_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PROWLER_2_AVAILABLE


def prowler_2_memory_add(text: str, namespace: str = "prowler_2") -> str:
    """Store a note in the OKTIMAS memory layer under the prowler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prowler_2_memory_search(query: str, namespace: str = "prowler_2", k: int = 3) -> list:
    """Search OKTIMAS memory for prowler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prowler_2_get_info() -> dict:
    """Return prowler integration info for discovery/registry."""
    info = {
        "name": "prowler",
        "repo": "https://github.com/prowler-cloud/prowler",
        "license": "unverified",
        "package": "prowler",
        "available": _PROWLER_2_AVAILABLE,
        "load_error": _PROWLER_2_IMPORT_ERROR,
        "capabilities": [
            "is_prowler_2_available",
            "prowler_2_memory_add",
            "prowler_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_prowler_2_available",
    "prowler_2_memory_add",
    "prowler_2_memory_search",
    "prowler_2_get_info",
]

if _PROWLER_2_AVAILABLE:
    _logger.info("prowler integration loaded")
else:
    _logger.debug("prowler not available - no-op bridge")
