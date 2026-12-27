"""NiBabel integration for OKTIMAS.

NiBabel (unverified) [940] — optional Python package bridge with OKTIMAS memory.
https://github.com/nipy/nibabel

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NIBABEL_AVAILABLE = False
_NIBABEL_IMPORT_ERROR = None
try:
    import nibabel  # type: ignore
    _NIBABEL_AVAILABLE = True
    _NIBABEL_IMPORT_ERROR = None
except BaseException as exc:
    _NIBABEL_AVAILABLE = False
    _NIBABEL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nibabel")
_ENV_REQUIRED = ()


def is_nibabel_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NIBABEL_AVAILABLE


def nibabel_memory_add(text: str, namespace: str = "nibabel") -> str:
    """Store a note in the OKTIMAS memory layer under the NiBabel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nibabel_memory_search(query: str, namespace: str = "nibabel", k: int = 3) -> list:
    """Search OKTIMAS memory for NiBabel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nibabel_get_info() -> dict:
    """Return NiBabel integration info for discovery/registry."""
    info = {
        "name": "NiBabel",
        "repo": "https://github.com/nipy/nibabel",
        "license": "unverified",
        "package": "nibabel",
        "available": _NIBABEL_AVAILABLE,
        "load_error": _NIBABEL_IMPORT_ERROR,
        "capabilities": [
            "is_nibabel_available",
            "nibabel_memory_add",
            "nibabel_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nibabel_available",
    "nibabel_memory_add",
    "nibabel_memory_search",
    "nibabel_get_info",
]

if _NIBABEL_AVAILABLE:
    _logger.info("NiBabel integration loaded")
else:
    _logger.debug("NiBabel not available - no-op bridge")
