"""microsoft/torchgeo integration for OKTIMAS.

microsoft/torchgeo (unverified) [1288] — optional Python package bridge with OKTIMAS memory.
https://github.com/torchgeo/torchgeo

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TORCHGEO_2_AVAILABLE = False
_TORCHGEO_2_IMPORT_ERROR = None
try:
    import torchgeo  # type: ignore
    _TORCHGEO_2_AVAILABLE = True
    _TORCHGEO_2_IMPORT_ERROR = None
except BaseException as exc:
    _TORCHGEO_2_AVAILABLE = False
    _TORCHGEO_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.torchgeo_2")
_ENV_REQUIRED = ()


def is_torchgeo_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TORCHGEO_2_AVAILABLE


def torchgeo_2_memory_add(text: str, namespace: str = "torchgeo_2") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/torchgeo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def torchgeo_2_memory_search(query: str, namespace: str = "torchgeo_2", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/torchgeo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def torchgeo_2_get_info() -> dict:
    """Return microsoft/torchgeo integration info for discovery/registry."""
    info = {
        "name": "microsoft/torchgeo",
        "repo": "https://github.com/torchgeo/torchgeo",
        "license": "unverified",
        "package": "torchgeo",
        "available": _TORCHGEO_2_AVAILABLE,
        "load_error": _TORCHGEO_2_IMPORT_ERROR,
        "capabilities": [
            "is_torchgeo_2_available",
            "torchgeo_2_memory_add",
            "torchgeo_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_torchgeo_2_available",
    "torchgeo_2_memory_add",
    "torchgeo_2_memory_search",
    "torchgeo_2_get_info",
]

if _TORCHGEO_2_AVAILABLE:
    _logger.info("microsoft/torchgeo integration loaded")
else:
    _logger.debug("microsoft/torchgeo not available - no-op bridge")
