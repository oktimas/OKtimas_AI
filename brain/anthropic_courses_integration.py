"""Anthropic Courses integration for OKTIMAS.

Anthropic Courses (unverified) [348] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/courses

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTHROPIC_COURSES_DIR',)
_ANTHROPIC_COURSES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPIC_COURSES_ENDPOINT = _val
        break
_ANTHROPIC_COURSES_AVAILABLE = bool(_ANTHROPIC_COURSES_ENDPOINT)
_ANTHROPIC_COURSES_IMPORT_ERROR = None if _ANTHROPIC_COURSES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Anthropic Courses adapter"
)


_logger = logging.getLogger("oktimas.anthropic_courses")


def is_anthropic_courses_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPIC_COURSES_AVAILABLE


def anthropic_courses_memory_add(text: str, namespace: str = "anthropic_courses") -> str:
    """Store a note in the OKTIMAS memory layer under the Anthropic Courses namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_courses_memory_search(query: str, namespace: str = "anthropic_courses", k: int = 3) -> list:
    """Search OKTIMAS memory for Anthropic Courses notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_courses_get_info() -> dict:
    """Return Anthropic Courses integration info for discovery/registry."""
    return {
        "name": "Anthropic Courses",
        "repo": "https://github.com/anthropics/courses",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANTHROPIC_COURSES_AVAILABLE,
        "load_error": _ANTHROPIC_COURSES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropic_courses_available",
            "anthropic_courses_memory_add",
            "anthropic_courses_memory_search",
        ],
    }


__all__ = [
    "is_anthropic_courses_available",
    "anthropic_courses_memory_add",
    "anthropic_courses_memory_search",
    "anthropic_courses_get_info",
]

if _ANTHROPIC_COURSES_AVAILABLE:
    _logger.info("Anthropic Courses adapter configured")
else:
    _logger.debug("Anthropic Courses adapter not configured")
