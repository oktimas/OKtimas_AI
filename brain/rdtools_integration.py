"""rdtools integration for OKTIMAS.

rdtools (MIT) [833] — optional Python package bridge with OKTIMAS memory.
https://github.com/NatLabRockies/rdtools

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RDTOOLS_AVAILABLE = False
_RDTOOLS_IMPORT_ERROR = None
try:
    import rdtools  # type: ignore
    _RDTOOLS_AVAILABLE = True
    _RDTOOLS_IMPORT_ERROR = None
except BaseException as exc:
    _RDTOOLS_AVAILABLE = False
    _RDTOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rdtools")
_ENV_REQUIRED = ()


def is_rdtools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RDTOOLS_AVAILABLE


def rdtools_memory_add(text: str, namespace: str = "rdtools") -> str:
    """Store a note in the OKTIMAS memory layer under the rdtools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rdtools_memory_search(query: str, namespace: str = "rdtools", k: int = 3) -> list:
    """Search OKTIMAS memory for rdtools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rdtools_get_info() -> dict:
    """Return rdtools integration info for discovery/registry."""
    info = {
        "name": "rdtools",
        "repo": "https://github.com/NatLabRockies/rdtools",
        "license": "MIT",
        "package": "rdtools",
        "available": _RDTOOLS_AVAILABLE,
        "load_error": _RDTOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_rdtools_available",
            "rdtools_memory_add",
            "rdtools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rdtools_available",
    "rdtools_memory_add",
    "rdtools_memory_search",
    "rdtools_get_info",
]

if _RDTOOLS_AVAILABLE:
    _logger.info("rdtools integration loaded")
else:
    _logger.debug("rdtools not available - no-op bridge")
