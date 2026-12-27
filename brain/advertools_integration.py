"""eliasdabbas/advertools integration for OKTIMAS.

eliasdabbas/advertools (MIT) [1657] — optional Python package bridge with OKTIMAS memory.
https://github.com/eliasdabbas/advertools

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ADVERTOOLS_AVAILABLE = False
_ADVERTOOLS_IMPORT_ERROR = None
try:
    import advertools  # type: ignore
    _ADVERTOOLS_AVAILABLE = True
    _ADVERTOOLS_IMPORT_ERROR = None
except Exception as exc:
    _ADVERTOOLS_AVAILABLE = False
    _ADVERTOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.advertools")
_ENV_REQUIRED = ()


def is_advertools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ADVERTOOLS_AVAILABLE


def advertools_memory_add(text: str, namespace: str = "advertools") -> str:
    """Store a note in the OKTIMAS memory layer under the eliasdabbas/advertools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def advertools_memory_search(query: str, namespace: str = "advertools", k: int = 3) -> list:
    """Search OKTIMAS memory for eliasdabbas/advertools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def advertools_get_info() -> dict:
    """Return eliasdabbas/advertools integration info for discovery/registry."""
    info = {
        "name": "eliasdabbas/advertools",
        "repo": "https://github.com/eliasdabbas/advertools",
        "license": "MIT",
        "package": "advertools",
        "available": _ADVERTOOLS_AVAILABLE,
        "load_error": _ADVERTOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_advertools_available",
            "advertools_memory_add",
            "advertools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_advertools_available",
    "advertools_memory_add",
    "advertools_memory_search",
    "advertools_get_info",
]

if _ADVERTOOLS_AVAILABLE:
    _logger.info("eliasdabbas/advertools integration loaded")
else:
    _logger.debug("eliasdabbas/advertools not available - no-op bridge")
