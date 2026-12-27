"""skfolio integration for OKTIMAS.

skfolio (BSD License) [605] — optional Python package bridge with OKTIMAS memory.
https://github.com/skfolio/skfolio

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SKFOLIO_AVAILABLE = False
_SKFOLIO_IMPORT_ERROR = None
try:
    import skfolio  # type: ignore
    _SKFOLIO_AVAILABLE = True
    _SKFOLIO_IMPORT_ERROR = None
except BaseException as exc:
    _SKFOLIO_AVAILABLE = False
    _SKFOLIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.skfolio")
_ENV_REQUIRED = ()


def is_skfolio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SKFOLIO_AVAILABLE


def skfolio_memory_add(text: str, namespace: str = "skfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the skfolio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skfolio_memory_search(query: str, namespace: str = "skfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for skfolio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skfolio_get_info() -> dict:
    """Return skfolio integration info for discovery/registry."""
    info = {
        "name": "skfolio",
        "repo": "https://github.com/skfolio/skfolio",
        "license": "BSD License",
        "package": "skfolio",
        "available": _SKFOLIO_AVAILABLE,
        "load_error": _SKFOLIO_IMPORT_ERROR,
        "capabilities": [
            "is_skfolio_available",
            "skfolio_memory_add",
            "skfolio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_skfolio_available",
    "skfolio_memory_add",
    "skfolio_memory_search",
    "skfolio_get_info",
]

if _SKFOLIO_AVAILABLE:
    _logger.info("skfolio integration loaded")
else:
    _logger.debug("skfolio not available - no-op bridge")
