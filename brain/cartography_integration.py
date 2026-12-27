"""cartography integration for OKTIMAS.

cartography (unverified) [1595] — optional Python package bridge with OKTIMAS memory.
https://github.com/cartography-cncf/cartography

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CARTOGRAPHY_AVAILABLE = False
_CARTOGRAPHY_IMPORT_ERROR = None
try:
    import cartography  # type: ignore
    _CARTOGRAPHY_AVAILABLE = True
    _CARTOGRAPHY_IMPORT_ERROR = None
except BaseException as exc:
    _CARTOGRAPHY_AVAILABLE = False
    _CARTOGRAPHY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cartography")
_ENV_REQUIRED = ()


def is_cartography_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CARTOGRAPHY_AVAILABLE


def cartography_memory_add(text: str, namespace: str = "cartography") -> str:
    """Store a note in the OKTIMAS memory layer under the cartography namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cartography_memory_search(query: str, namespace: str = "cartography", k: int = 3) -> list:
    """Search OKTIMAS memory for cartography notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cartography_get_info() -> dict:
    """Return cartography integration info for discovery/registry."""
    info = {
        "name": "cartography",
        "repo": "https://github.com/cartography-cncf/cartography",
        "license": "unverified",
        "package": "cartography",
        "available": _CARTOGRAPHY_AVAILABLE,
        "load_error": _CARTOGRAPHY_IMPORT_ERROR,
        "capabilities": [
            "is_cartography_available",
            "cartography_memory_add",
            "cartography_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cartography_available",
    "cartography_memory_add",
    "cartography_memory_search",
    "cartography_get_info",
]

if _CARTOGRAPHY_AVAILABLE:
    _logger.info("cartography integration loaded")
else:
    _logger.debug("cartography not available - no-op bridge")
