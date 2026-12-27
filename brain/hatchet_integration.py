"""Hatchet integration for OKTIMAS.

Hatchet (MIT) [1148] — optional Python package bridge with OKTIMAS memory.
https://github.com/hatchet-dev/hatchet

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HATCHET_AVAILABLE = False
_HATCHET_IMPORT_ERROR = None
try:
    import hatchet_sdk  # type: ignore
    _HATCHET_AVAILABLE = True
    _HATCHET_IMPORT_ERROR = None
except BaseException as exc:
    _HATCHET_AVAILABLE = False
    _HATCHET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.hatchet")
_ENV_REQUIRED = ()


def is_hatchet_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HATCHET_AVAILABLE


def hatchet_memory_add(text: str, namespace: str = "hatchet") -> str:
    """Store a note in the OKTIMAS memory layer under the Hatchet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hatchet_memory_search(query: str, namespace: str = "hatchet", k: int = 3) -> list:
    """Search OKTIMAS memory for Hatchet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hatchet_get_info() -> dict:
    """Return Hatchet integration info for discovery/registry."""
    info = {
        "name": "Hatchet",
        "repo": "https://github.com/hatchet-dev/hatchet",
        "license": "MIT",
        "package": "hatchet-sdk",
        "available": _HATCHET_AVAILABLE,
        "load_error": _HATCHET_IMPORT_ERROR,
        "capabilities": [
            "is_hatchet_available",
            "hatchet_memory_add",
            "hatchet_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_hatchet_available",
    "hatchet_memory_add",
    "hatchet_memory_search",
    "hatchet_get_info",
]

if _HATCHET_AVAILABLE:
    _logger.info("Hatchet integration loaded")
else:
    _logger.debug("Hatchet not available - no-op bridge")
