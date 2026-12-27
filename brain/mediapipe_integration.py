"""MediaPipe integration for OKTIMAS.

MediaPipe (Apache-2.0) [B169] — optional Python package bridge with OKTIMAS memory.
https://github.com/google-ai-edge/mediapipe

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MEDIAPIPE_AVAILABLE = False
_MEDIAPIPE_IMPORT_ERROR = None
try:
    import mediapipe  # type: ignore
    _MEDIAPIPE_AVAILABLE = True
    _MEDIAPIPE_IMPORT_ERROR = None
except Exception as exc:
    _MEDIAPIPE_AVAILABLE = False
    _MEDIAPIPE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mediapipe")
_ENV_REQUIRED = ()


def is_mediapipe_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MEDIAPIPE_AVAILABLE


def mediapipe_memory_add(text: str, namespace: str = "mediapipe") -> str:
    """Store a note in the OKTIMAS memory layer under the MediaPipe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mediapipe_memory_search(query: str, namespace: str = "mediapipe", k: int = 3) -> list:
    """Search OKTIMAS memory for MediaPipe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mediapipe_get_info() -> dict:
    """Return MediaPipe integration info for discovery/registry."""
    info = {
        "name": "MediaPipe",
        "repo": "https://github.com/google-ai-edge/mediapipe",
        "license": "Apache-2.0",
        "package": "mediapipe",
        "available": _MEDIAPIPE_AVAILABLE,
        "load_error": _MEDIAPIPE_IMPORT_ERROR,
        "capabilities": [
            "is_mediapipe_available",
            "mediapipe_memory_add",
            "mediapipe_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mediapipe_available",
    "mediapipe_memory_add",
    "mediapipe_memory_search",
    "mediapipe_get_info",
]

if _MEDIAPIPE_AVAILABLE:
    _logger.info("MediaPipe integration loaded")
else:
    _logger.debug("MediaPipe not available - no-op bridge")
