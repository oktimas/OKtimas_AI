"""clong/DetectionLab integration for OKTIMAS.

clong/DetectionLab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/clong/DetectionLab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLONG_DETECTIONLAB_URL',)
_CLONG_DETECTIONLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLONG_DETECTIONLAB_ENDPOINT = _val
        break
_CLONG_DETECTIONLAB_AVAILABLE = bool(_CLONG_DETECTIONLAB_ENDPOINT)
_CLONG_DETECTIONLAB_IMPORT_ERROR = None if _CLONG_DETECTIONLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the clong/DetectionLab adapter"
)


_logger = logging.getLogger("oktimas.clong_detectionlab")


def is_clong_detectionlab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLONG_DETECTIONLAB_AVAILABLE


def clong_detectionlab_memory_add(text: str, namespace: str = "clong_detectionlab") -> str:
    """Store a note in the OKTIMAS memory layer under the clong/DetectionLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clong_detectionlab_memory_search(query: str, namespace: str = "clong_detectionlab", k: int = 3) -> list:
    """Search OKTIMAS memory for clong/DetectionLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clong_detectionlab_get_info() -> dict:
    """Return clong/DetectionLab integration info for discovery/registry."""
    return {
        "name": "clong/DetectionLab",
        "repo": "https://github.com/clong/DetectionLab",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLONG_DETECTIONLAB_AVAILABLE,
        "load_error": _CLONG_DETECTIONLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clong_detectionlab_available",
            "clong_detectionlab_memory_add",
            "clong_detectionlab_memory_search",
        ],
    }


__all__ = [
    "is_clong_detectionlab_available",
    "clong_detectionlab_memory_add",
    "clong_detectionlab_memory_search",
    "clong_detectionlab_get_info",
]

if _CLONG_DETECTIONLAB_AVAILABLE:
    _logger.info("clong/DetectionLab adapter configured")
else:
    _logger.debug("clong/DetectionLab adapter not configured")
