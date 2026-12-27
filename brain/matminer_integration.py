"""matminer integration for OKTIMAS.

matminer (unverified) [992] — optional Python package bridge with OKTIMAS memory.
https://github.com/hackingmaterials/matminer

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MATMINER_AVAILABLE = False
_MATMINER_IMPORT_ERROR = None
try:
    import matminer  # type: ignore
    _MATMINER_AVAILABLE = True
    _MATMINER_IMPORT_ERROR = None
except BaseException as exc:
    _MATMINER_AVAILABLE = False
    _MATMINER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.matminer")
_ENV_REQUIRED = ()


def is_matminer_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MATMINER_AVAILABLE


def matminer_memory_add(text: str, namespace: str = "matminer") -> str:
    """Store a note in the OKTIMAS memory layer under the matminer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def matminer_memory_search(query: str, namespace: str = "matminer", k: int = 3) -> list:
    """Search OKTIMAS memory for matminer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def matminer_get_info() -> dict:
    """Return matminer integration info for discovery/registry."""
    info = {
        "name": "matminer",
        "repo": "https://github.com/hackingmaterials/matminer",
        "license": "unverified",
        "package": "matminer",
        "available": _MATMINER_AVAILABLE,
        "load_error": _MATMINER_IMPORT_ERROR,
        "capabilities": [
            "is_matminer_available",
            "matminer_memory_add",
            "matminer_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_matminer_available",
    "matminer_memory_add",
    "matminer_memory_search",
    "matminer_get_info",
]

if _MATMINER_AVAILABLE:
    _logger.info("matminer integration loaded")
else:
    _logger.debug("matminer not available - no-op bridge")
