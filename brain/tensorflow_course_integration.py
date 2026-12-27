"""TensorFlow-Course integration for OKTIMAS.

TensorFlow-Course (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/instillai/TensorFlow-Course

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENSORFLOW_COURSE_URL',)
_TENSORFLOW_COURSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENSORFLOW_COURSE_ENDPOINT = _val
        break
_TENSORFLOW_COURSE_AVAILABLE = bool(_TENSORFLOW_COURSE_ENDPOINT)
_TENSORFLOW_COURSE_IMPORT_ERROR = None if _TENSORFLOW_COURSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TensorFlow-Course adapter"
)


_logger = logging.getLogger("oktimas.tensorflow_course")


def is_tensorflow_course_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENSORFLOW_COURSE_AVAILABLE


def tensorflow_course_memory_add(text: str, namespace: str = "tensorflow_course") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorFlow-Course namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorflow_course_memory_search(query: str, namespace: str = "tensorflow_course", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorFlow-Course notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorflow_course_get_info() -> dict:
    """Return TensorFlow-Course integration info for discovery/registry."""
    return {
        "name": "TensorFlow-Course",
        "repo": "https://github.com/instillai/TensorFlow-Course",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENSORFLOW_COURSE_AVAILABLE,
        "load_error": _TENSORFLOW_COURSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tensorflow_course_available",
            "tensorflow_course_memory_add",
            "tensorflow_course_memory_search",
        ],
    }


__all__ = [
    "is_tensorflow_course_available",
    "tensorflow_course_memory_add",
    "tensorflow_course_memory_search",
    "tensorflow_course_get_info",
]

if _TENSORFLOW_COURSE_AVAILABLE:
    _logger.info("TensorFlow-Course adapter configured")
else:
    _logger.debug("TensorFlow-Course adapter not configured")
