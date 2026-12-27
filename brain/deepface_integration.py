"""DeepFace integration for OKTIMAS.

DeepFace (MIT) [173] — optional Python package bridge with OKTIMAS memory.
https://github.com/serengil/deepface

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEPFACE_AVAILABLE = False
_DEEPFACE_IMPORT_ERROR = None
try:
    import deepface  # type: ignore
    _DEEPFACE_AVAILABLE = True
    _DEEPFACE_IMPORT_ERROR = None
except BaseException as exc:
    _DEEPFACE_AVAILABLE = False
    _DEEPFACE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deepface")
_ENV_REQUIRED = ('DEEPFACE_URL',)


def is_deepface_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEPFACE_AVAILABLE


def deepface_memory_add(text: str, namespace: str = "deepface") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepFace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepface_memory_search(query: str, namespace: str = "deepface", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepFace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepface_get_info() -> dict:
    """Return DeepFace integration info for discovery/registry."""
    info = {
        "name": "DeepFace",
        "repo": "https://github.com/serengil/deepface",
        "license": "MIT",
        "package": "deepface",
        "available": _DEEPFACE_AVAILABLE,
        "load_error": _DEEPFACE_IMPORT_ERROR,
        "capabilities": [
            "is_deepface_available",
            "deepface_memory_add",
            "deepface_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deepface_available",
    "deepface_memory_add",
    "deepface_memory_search",
    "deepface_get_info",
]

if _DEEPFACE_AVAILABLE:
    _logger.info("DeepFace integration loaded")
else:
    _logger.debug("DeepFace not available - no-op bridge")
