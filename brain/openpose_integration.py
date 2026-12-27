"""OpenPose integration for OKTIMAS.

OpenPose (unverified) [902] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CMU-Perceptual-Computing-Lab/openpose

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENPOSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPOSE_ENDPOINT = _val
        break
_OPENPOSE_AVAILABLE = bool(_OPENPOSE_ENDPOINT)
_OPENPOSE_IMPORT_ERROR = None if _OPENPOSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenPose adapter"
)


_logger = logging.getLogger("oktimas.openpose")


def is_openpose_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPOSE_AVAILABLE


def openpose_memory_add(text: str, namespace: str = "openpose") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenPose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpose_memory_search(query: str, namespace: str = "openpose", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenPose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpose_get_info() -> dict:
    """Return OpenPose integration info for discovery/registry."""
    return {
        "name": "OpenPose",
        "repo": "https://github.com/CMU-Perceptual-Computing-Lab/openpose",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPOSE_AVAILABLE,
        "load_error": _OPENPOSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpose_available",
            "openpose_memory_add",
            "openpose_memory_search",
        ],
    }


__all__ = [
    "is_openpose_available",
    "openpose_memory_add",
    "openpose_memory_search",
    "openpose_get_info",
]

if _OPENPOSE_AVAILABLE:
    _logger.info("OpenPose adapter configured")
else:
    _logger.debug("OpenPose adapter not configured")
