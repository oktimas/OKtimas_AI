"""recordlinkage integration for OKTIMAS.

recordlinkage (BSD-3-Clause) [1604] — optional Python package bridge with OKTIMAS memory.
https://github.com/J535D165/recordlinkage

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RECORDLINKAGE_AVAILABLE = False
_RECORDLINKAGE_IMPORT_ERROR = None
try:
    import recordlinkage  # type: ignore
    _RECORDLINKAGE_AVAILABLE = True
    _RECORDLINKAGE_IMPORT_ERROR = None
except BaseException as exc:
    _RECORDLINKAGE_AVAILABLE = False
    _RECORDLINKAGE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.recordlinkage")
_ENV_REQUIRED = ()


def is_recordlinkage_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RECORDLINKAGE_AVAILABLE


def recordlinkage_memory_add(text: str, namespace: str = "recordlinkage") -> str:
    """Store a note in the OKTIMAS memory layer under the recordlinkage namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def recordlinkage_memory_search(query: str, namespace: str = "recordlinkage", k: int = 3) -> list:
    """Search OKTIMAS memory for recordlinkage notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def recordlinkage_get_info() -> dict:
    """Return recordlinkage integration info for discovery/registry."""
    info = {
        "name": "recordlinkage",
        "repo": "https://github.com/J535D165/recordlinkage",
        "license": "BSD-3-Clause",
        "package": "recordlinkage",
        "available": _RECORDLINKAGE_AVAILABLE,
        "load_error": _RECORDLINKAGE_IMPORT_ERROR,
        "capabilities": [
            "is_recordlinkage_available",
            "recordlinkage_memory_add",
            "recordlinkage_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_recordlinkage_available",
    "recordlinkage_memory_add",
    "recordlinkage_memory_search",
    "recordlinkage_get_info",
]

if _RECORDLINKAGE_AVAILABLE:
    _logger.info("recordlinkage integration loaded")
else:
    _logger.debug("recordlinkage not available - no-op bridge")
