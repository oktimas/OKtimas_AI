"""InsightFace integration for OKTIMAS.

InsightFace (unverified) [172] — optional Python package bridge with OKTIMAS memory.
https://github.com/deepinsight/insightface

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INSIGHTFACE_AVAILABLE = False
_INSIGHTFACE_IMPORT_ERROR = None
try:
    import insightface  # type: ignore
    _INSIGHTFACE_AVAILABLE = True
    _INSIGHTFACE_IMPORT_ERROR = None
except BaseException as exc:
    _INSIGHTFACE_AVAILABLE = False
    _INSIGHTFACE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.insightface")
_ENV_REQUIRED = ('INSIGHTFACE_URL',)


def is_insightface_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INSIGHTFACE_AVAILABLE


def insightface_memory_add(text: str, namespace: str = "insightface") -> str:
    """Store a note in the OKTIMAS memory layer under the InsightFace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def insightface_memory_search(query: str, namespace: str = "insightface", k: int = 3) -> list:
    """Search OKTIMAS memory for InsightFace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def insightface_get_info() -> dict:
    """Return InsightFace integration info for discovery/registry."""
    info = {
        "name": "InsightFace",
        "repo": "https://github.com/deepinsight/insightface",
        "license": "unverified",
        "package": "insightface",
        "available": _INSIGHTFACE_AVAILABLE,
        "load_error": _INSIGHTFACE_IMPORT_ERROR,
        "capabilities": [
            "is_insightface_available",
            "insightface_memory_add",
            "insightface_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_insightface_available",
    "insightface_memory_add",
    "insightface_memory_search",
    "insightface_get_info",
]

if _INSIGHTFACE_AVAILABLE:
    _logger.info("InsightFace integration loaded")
else:
    _logger.debug("InsightFace not available - no-op bridge")
