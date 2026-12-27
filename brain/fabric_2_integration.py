"""Fabric integration for OKTIMAS.

Fabric (BSD) [340] — optional Python package bridge with OKTIMAS memory.
https://github.com/danielmiessler/Fabric

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FABRIC_2_AVAILABLE = False
_FABRIC_2_IMPORT_ERROR = None
try:
    import fabric  # type: ignore
    _FABRIC_2_AVAILABLE = True
    _FABRIC_2_IMPORT_ERROR = None
except BaseException as exc:
    _FABRIC_2_AVAILABLE = False
    _FABRIC_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fabric_2")
_ENV_REQUIRED = ('FABRIC_2_URL',)


def is_fabric_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FABRIC_2_AVAILABLE


def fabric_2_memory_add(text: str, namespace: str = "fabric_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Fabric namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fabric_2_memory_search(query: str, namespace: str = "fabric_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Fabric notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fabric_2_get_info() -> dict:
    """Return Fabric integration info for discovery/registry."""
    info = {
        "name": "Fabric",
        "repo": "https://github.com/danielmiessler/Fabric",
        "license": "BSD",
        "package": "fabric",
        "available": _FABRIC_2_AVAILABLE,
        "load_error": _FABRIC_2_IMPORT_ERROR,
        "capabilities": [
            "is_fabric_2_available",
            "fabric_2_memory_add",
            "fabric_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fabric_2_available",
    "fabric_2_memory_add",
    "fabric_2_memory_search",
    "fabric_2_get_info",
]

if _FABRIC_2_AVAILABLE:
    _logger.info("Fabric integration loaded")
else:
    _logger.debug("Fabric not available - no-op bridge")
