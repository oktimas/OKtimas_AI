"""face_recognition integration for OKTIMAS.

face_recognition (MIT license) [174] — optional Python package bridge with OKTIMAS memory.
https://github.com/ageitgey/face_recognition

License: MIT license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FACE_RECOGNITION_AVAILABLE = False
_FACE_RECOGNITION_IMPORT_ERROR = None
try:
    import face_recognition  # type: ignore
    _FACE_RECOGNITION_AVAILABLE = True
    _FACE_RECOGNITION_IMPORT_ERROR = None
except BaseException as exc:
    _FACE_RECOGNITION_AVAILABLE = False
    _FACE_RECOGNITION_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.face_recognition")
_ENV_REQUIRED = ('FACE_RECOGNITION_URL',)


def is_face_recognition_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FACE_RECOGNITION_AVAILABLE


def face_recognition_memory_add(text: str, namespace: str = "face_recognition") -> str:
    """Store a note in the OKTIMAS memory layer under the face_recognition namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def face_recognition_memory_search(query: str, namespace: str = "face_recognition", k: int = 3) -> list:
    """Search OKTIMAS memory for face_recognition notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def face_recognition_get_info() -> dict:
    """Return face_recognition integration info for discovery/registry."""
    info = {
        "name": "face_recognition",
        "repo": "https://github.com/ageitgey/face_recognition",
        "license": "MIT license",
        "package": "face-recognition",
        "available": _FACE_RECOGNITION_AVAILABLE,
        "load_error": _FACE_RECOGNITION_IMPORT_ERROR,
        "capabilities": [
            "is_face_recognition_available",
            "face_recognition_memory_add",
            "face_recognition_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_face_recognition_available",
    "face_recognition_memory_add",
    "face_recognition_memory_search",
    "face_recognition_get_info",
]

if _FACE_RECOGNITION_AVAILABLE:
    _logger.info("face_recognition integration loaded")
else:
    _logger.debug("face_recognition not available - no-op bridge")
