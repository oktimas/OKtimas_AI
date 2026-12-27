"""GFPGAN integration for OKTIMAS.

GFPGAN (Apache License Version 2.0) [929] — optional Python package bridge with OKTIMAS memory.
https://github.com/TencentARC/GFPGAN

License: Apache License Version 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GFPGAN_AVAILABLE = False
_GFPGAN_IMPORT_ERROR = None
try:
    import gfpgan  # type: ignore
    _GFPGAN_AVAILABLE = True
    _GFPGAN_IMPORT_ERROR = None
except BaseException as exc:
    _GFPGAN_AVAILABLE = False
    _GFPGAN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gfpgan")
_ENV_REQUIRED = ()


def is_gfpgan_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GFPGAN_AVAILABLE


def gfpgan_memory_add(text: str, namespace: str = "gfpgan") -> str:
    """Store a note in the OKTIMAS memory layer under the GFPGAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gfpgan_memory_search(query: str, namespace: str = "gfpgan", k: int = 3) -> list:
    """Search OKTIMAS memory for GFPGAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gfpgan_get_info() -> dict:
    """Return GFPGAN integration info for discovery/registry."""
    info = {
        "name": "GFPGAN",
        "repo": "https://github.com/TencentARC/GFPGAN",
        "license": "Apache License Version 2.0",
        "package": "gfpgan",
        "available": _GFPGAN_AVAILABLE,
        "load_error": _GFPGAN_IMPORT_ERROR,
        "capabilities": [
            "is_gfpgan_available",
            "gfpgan_memory_add",
            "gfpgan_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gfpgan_available",
    "gfpgan_memory_add",
    "gfpgan_memory_search",
    "gfpgan_get_info",
]

if _GFPGAN_AVAILABLE:
    _logger.info("GFPGAN integration loaded")
else:
    _logger.debug("GFPGAN not available - no-op bridge")
