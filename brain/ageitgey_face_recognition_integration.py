"""face_recognition integration for OKTIMAS.

face_recognition (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ageitgey/face_recognition

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGEITGEY_FACE_RECOGNITION_URL',)
_AGEITGEY_FACE_RECOGNITION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGEITGEY_FACE_RECOGNITION_ENDPOINT = _val
        break
_AGEITGEY_FACE_RECOGNITION_AVAILABLE = bool(_AGEITGEY_FACE_RECOGNITION_ENDPOINT)
_AGEITGEY_FACE_RECOGNITION_IMPORT_ERROR = None if _AGEITGEY_FACE_RECOGNITION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the face_recognition adapter"
)


_logger = logging.getLogger("oktimas.ageitgey_face_recognition")


def is_ageitgey_face_recognition_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGEITGEY_FACE_RECOGNITION_AVAILABLE


def ageitgey_face_recognition_memory_add(text: str, namespace: str = "ageitgey_face_recognition") -> str:
    """Store a note in the OKTIMAS memory layer under the face_recognition namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ageitgey_face_recognition_memory_search(query: str, namespace: str = "ageitgey_face_recognition", k: int = 3) -> list:
    """Search OKTIMAS memory for face_recognition notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ageitgey_face_recognition_get_info() -> dict:
    """Return face_recognition integration info for discovery/registry."""
    return {
        "name": "face_recognition",
        "repo": "https://github.com/ageitgey/face_recognition",
        "license": "MIT",
        "kind": "adapter",
        "available": _AGEITGEY_FACE_RECOGNITION_AVAILABLE,
        "load_error": _AGEITGEY_FACE_RECOGNITION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ageitgey_face_recognition_available",
            "ageitgey_face_recognition_memory_add",
            "ageitgey_face_recognition_memory_search",
        ],
    }


__all__ = [
    "is_ageitgey_face_recognition_available",
    "ageitgey_face_recognition_memory_add",
    "ageitgey_face_recognition_memory_search",
    "ageitgey_face_recognition_get_info",
]

if _AGEITGEY_FACE_RECOGNITION_AVAILABLE:
    _logger.info("face_recognition adapter configured")
else:
    _logger.debug("face_recognition adapter not configured")
