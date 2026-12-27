"""vanna integration for OKTIMAS.

vanna (MIT) [85] — optional Python package bridge with OKTIMAS memory.
https://github.com/vanna-ai/vanna

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VANNA_AVAILABLE = False
_VANNA_IMPORT_ERROR = None
try:
    import vanna  # type: ignore
    _VANNA_AVAILABLE = True
    _VANNA_IMPORT_ERROR = None
except BaseException as exc:
    _VANNA_AVAILABLE = False
    _VANNA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vanna")
_ENV_REQUIRED = ('VANNA_URL',)


def is_vanna_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VANNA_AVAILABLE


def vanna_memory_add(text: str, namespace: str = "vanna") -> str:
    """Store a note in the OKTIMAS memory layer under the vanna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vanna_memory_search(query: str, namespace: str = "vanna", k: int = 3) -> list:
    """Search OKTIMAS memory for vanna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vanna_get_info() -> dict:
    """Return vanna integration info for discovery/registry."""
    info = {
        "name": "vanna",
        "repo": "https://github.com/vanna-ai/vanna",
        "license": "MIT",
        "package": "vanna",
        "available": _VANNA_AVAILABLE,
        "load_error": _VANNA_IMPORT_ERROR,
        "capabilities": [
            "is_vanna_available",
            "vanna_memory_add",
            "vanna_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vanna_available",
    "vanna_memory_add",
    "vanna_memory_search",
    "vanna_get_info",
]

if _VANNA_AVAILABLE:
    _logger.info("vanna integration loaded")
else:
    _logger.debug("vanna not available - no-op bridge")
