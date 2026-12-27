"""OpenCLIP integration for OKTIMAS.

OpenCLIP (MIT) [906] — optional Python package bridge with OKTIMAS memory.
https://github.com/mlfoundations/open_clip

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPEN_CLIP_AVAILABLE = False
_OPEN_CLIP_IMPORT_ERROR = None
try:
    import open_clip  # type: ignore
    _OPEN_CLIP_AVAILABLE = True
    _OPEN_CLIP_IMPORT_ERROR = None
except BaseException as exc:
    _OPEN_CLIP_AVAILABLE = False
    _OPEN_CLIP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.open_clip")
_ENV_REQUIRED = ()


def is_open_clip_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPEN_CLIP_AVAILABLE


def open_clip_memory_add(text: str, namespace: str = "open_clip") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCLIP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_clip_memory_search(query: str, namespace: str = "open_clip", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCLIP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_clip_get_info() -> dict:
    """Return OpenCLIP integration info for discovery/registry."""
    info = {
        "name": "OpenCLIP",
        "repo": "https://github.com/mlfoundations/open_clip",
        "license": "MIT",
        "package": "open-clip-torch",
        "available": _OPEN_CLIP_AVAILABLE,
        "load_error": _OPEN_CLIP_IMPORT_ERROR,
        "capabilities": [
            "is_open_clip_available",
            "open_clip_memory_add",
            "open_clip_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_open_clip_available",
    "open_clip_memory_add",
    "open_clip_memory_search",
    "open_clip_get_info",
]

if _OPEN_CLIP_AVAILABLE:
    _logger.info("OpenCLIP integration loaded")
else:
    _logger.debug("OpenCLIP not available - no-op bridge")
