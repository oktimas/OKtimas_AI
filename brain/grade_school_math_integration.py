"""Grade School Math integration for OKTIMAS.

Grade School Math (unverified) [1058] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/grade-school-math

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GRADE_SCHOOL_MATH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRADE_SCHOOL_MATH_ENDPOINT = _val
        break
_GRADE_SCHOOL_MATH_AVAILABLE = bool(_GRADE_SCHOOL_MATH_ENDPOINT)
_GRADE_SCHOOL_MATH_IMPORT_ERROR = None if _GRADE_SCHOOL_MATH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grade School Math adapter"
)


_logger = logging.getLogger("oktimas.grade_school_math")


def is_grade_school_math_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRADE_SCHOOL_MATH_AVAILABLE


def grade_school_math_memory_add(text: str, namespace: str = "grade_school_math") -> str:
    """Store a note in the OKTIMAS memory layer under the Grade School Math namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grade_school_math_memory_search(query: str, namespace: str = "grade_school_math", k: int = 3) -> list:
    """Search OKTIMAS memory for Grade School Math notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grade_school_math_get_info() -> dict:
    """Return Grade School Math integration info for discovery/registry."""
    return {
        "name": "Grade School Math",
        "repo": "https://github.com/openai/grade-school-math",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRADE_SCHOOL_MATH_AVAILABLE,
        "load_error": _GRADE_SCHOOL_MATH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grade_school_math_available",
            "grade_school_math_memory_add",
            "grade_school_math_memory_search",
        ],
    }


__all__ = [
    "is_grade_school_math_available",
    "grade_school_math_memory_add",
    "grade_school_math_memory_search",
    "grade_school_math_get_info",
]

if _GRADE_SCHOOL_MATH_AVAILABLE:
    _logger.info("Grade School Math adapter configured")
else:
    _logger.debug("Grade School Math adapter not configured")
