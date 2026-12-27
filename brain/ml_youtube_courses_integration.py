"""ML-YouTube-Courses integration for OKTIMAS.

ML-YouTube-Courses (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dair-ai/ML-YouTube-Courses

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_YOUTUBE_COURSES_URL',)
_ML_YOUTUBE_COURSES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_YOUTUBE_COURSES_ENDPOINT = _val
        break
_ML_YOUTUBE_COURSES_AVAILABLE = bool(_ML_YOUTUBE_COURSES_ENDPOINT)
_ML_YOUTUBE_COURSES_IMPORT_ERROR = None if _ML_YOUTUBE_COURSES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ML-YouTube-Courses adapter"
)


_logger = logging.getLogger("oktimas.ml_youtube_courses")


def is_ml_youtube_courses_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_YOUTUBE_COURSES_AVAILABLE


def ml_youtube_courses_memory_add(text: str, namespace: str = "ml_youtube_courses") -> str:
    """Store a note in the OKTIMAS memory layer under the ML-YouTube-Courses namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_youtube_courses_memory_search(query: str, namespace: str = "ml_youtube_courses", k: int = 3) -> list:
    """Search OKTIMAS memory for ML-YouTube-Courses notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_youtube_courses_get_info() -> dict:
    """Return ML-YouTube-Courses integration info for discovery/registry."""
    return {
        "name": "ML-YouTube-Courses",
        "repo": "https://github.com/dair-ai/ML-YouTube-Courses",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_YOUTUBE_COURSES_AVAILABLE,
        "load_error": _ML_YOUTUBE_COURSES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_youtube_courses_available",
            "ml_youtube_courses_memory_add",
            "ml_youtube_courses_memory_search",
        ],
    }


__all__ = [
    "is_ml_youtube_courses_available",
    "ml_youtube_courses_memory_add",
    "ml_youtube_courses_memory_search",
    "ml_youtube_courses_get_info",
]

if _ML_YOUTUBE_COURSES_AVAILABLE:
    _logger.info("ML-YouTube-Courses adapter configured")
else:
    _logger.debug("ML-YouTube-Courses adapter not configured")
