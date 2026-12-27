"""napari integration for OKTIMAS.

napari (unverified) [1024] — optional Python package bridge with OKTIMAS memory.
https://github.com/napari/napari

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NAPARI_AVAILABLE = False
_NAPARI_IMPORT_ERROR = None
try:
    import napari  # type: ignore
    _NAPARI_AVAILABLE = True
    _NAPARI_IMPORT_ERROR = None
except BaseException as exc:
    _NAPARI_AVAILABLE = False
    _NAPARI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.napari")
_ENV_REQUIRED = ()


def is_napari_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NAPARI_AVAILABLE


def napari_memory_add(text: str, namespace: str = "napari") -> str:
    """Store a note in the OKTIMAS memory layer under the napari namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def napari_memory_search(query: str, namespace: str = "napari", k: int = 3) -> list:
    """Search OKTIMAS memory for napari notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def napari_get_info() -> dict:
    """Return napari integration info for discovery/registry."""
    info = {
        "name": "napari",
        "repo": "https://github.com/napari/napari",
        "license": "unverified",
        "package": "napari",
        "available": _NAPARI_AVAILABLE,
        "load_error": _NAPARI_IMPORT_ERROR,
        "capabilities": [
            "is_napari_available",
            "napari_memory_add",
            "napari_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_napari_available",
    "napari_memory_add",
    "napari_memory_search",
    "napari_get_info",
]

if _NAPARI_AVAILABLE:
    _logger.info("napari integration loaded")
else:
    _logger.debug("napari not available - no-op bridge")
