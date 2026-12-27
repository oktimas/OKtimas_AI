"""anthropic-courses integration for OKTIMAS.

anthropic-courses (unverified) [1524] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/courses

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COURSES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COURSES_ENDPOINT = _val
        break
_COURSES_AVAILABLE = bool(_COURSES_ENDPOINT)
_COURSES_IMPORT_ERROR = None if _COURSES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anthropic-courses adapter"
)


_logger = logging.getLogger("oktimas.courses")


def is_courses_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COURSES_AVAILABLE


def courses_memory_add(text: str, namespace: str = "courses") -> str:
    """Store a note in the OKTIMAS memory layer under the anthropic-courses namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def courses_memory_search(query: str, namespace: str = "courses", k: int = 3) -> list:
    """Search OKTIMAS memory for anthropic-courses notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def courses_get_info() -> dict:
    """Return anthropic-courses integration info for discovery/registry."""
    return {
        "name": "anthropic-courses",
        "repo": "https://github.com/anthropics/courses",
        "license": "unverified",
        "kind": "adapter",
        "available": _COURSES_AVAILABLE,
        "load_error": _COURSES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_courses_available",
            "courses_memory_add",
            "courses_memory_search",
        ],
    }


__all__ = [
    "is_courses_available",
    "courses_memory_add",
    "courses_memory_search",
    "courses_get_info",
]

if _COURSES_AVAILABLE:
    _logger.info("anthropic-courses adapter configured")
else:
    _logger.debug("anthropic-courses adapter not configured")
