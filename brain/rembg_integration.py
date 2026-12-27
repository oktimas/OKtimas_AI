"""rembg integration for OKTIMAS.

rembg (MIT) [927] — optional Python package bridge with OKTIMAS memory.
https://github.com/danielgatis/rembg

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REMBG_AVAILABLE = False
_REMBG_IMPORT_ERROR = None
try:
    import rembg  # type: ignore
    _REMBG_AVAILABLE = True
    _REMBG_IMPORT_ERROR = None
except BaseException as exc:
    _REMBG_AVAILABLE = False
    _REMBG_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rembg")
_ENV_REQUIRED = ()


def is_rembg_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REMBG_AVAILABLE


def rembg_memory_add(text: str, namespace: str = "rembg") -> str:
    """Store a note in the OKTIMAS memory layer under the rembg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rembg_memory_search(query: str, namespace: str = "rembg", k: int = 3) -> list:
    """Search OKTIMAS memory for rembg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rembg_get_info() -> dict:
    """Return rembg integration info for discovery/registry."""
    info = {
        "name": "rembg",
        "repo": "https://github.com/danielgatis/rembg",
        "license": "MIT",
        "package": "rembg",
        "available": _REMBG_AVAILABLE,
        "load_error": _REMBG_IMPORT_ERROR,
        "capabilities": [
            "is_rembg_available",
            "rembg_memory_add",
            "rembg_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rembg_available",
    "rembg_memory_add",
    "rembg_memory_search",
    "rembg_get_info",
]

if _REMBG_AVAILABLE:
    _logger.info("rembg integration loaded")
else:
    _logger.debug("rembg not available - no-op bridge")
