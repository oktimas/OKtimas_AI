"""Slither integration for OKTIMAS.

Slither (AGPL-3.0) [624] — optional Python package bridge with OKTIMAS memory.
https://github.com/crytic/slither

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SLITHER_AVAILABLE = False
_SLITHER_IMPORT_ERROR = None
try:
    import slither  # type: ignore
    _SLITHER_AVAILABLE = True
    _SLITHER_IMPORT_ERROR = None
except BaseException as exc:
    _SLITHER_AVAILABLE = False
    _SLITHER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.slither")
_ENV_REQUIRED = ()


def is_slither_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SLITHER_AVAILABLE


def slither_memory_add(text: str, namespace: str = "slither") -> str:
    """Store a note in the OKTIMAS memory layer under the Slither namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slither_memory_search(query: str, namespace: str = "slither", k: int = 3) -> list:
    """Search OKTIMAS memory for Slither notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slither_get_info() -> dict:
    """Return Slither integration info for discovery/registry."""
    info = {
        "name": "Slither",
        "repo": "https://github.com/crytic/slither",
        "license": "AGPL-3.0",
        "package": "slither-analyzer",
        "available": _SLITHER_AVAILABLE,
        "load_error": _SLITHER_IMPORT_ERROR,
        "capabilities": [
            "is_slither_available",
            "slither_memory_add",
            "slither_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_slither_available",
    "slither_memory_add",
    "slither_memory_search",
    "slither_get_info",
]

if _SLITHER_AVAILABLE:
    _logger.info("Slither integration loaded")
else:
    _logger.debug("Slither not available - no-op bridge")
