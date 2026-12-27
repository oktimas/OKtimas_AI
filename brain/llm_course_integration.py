"""llm-course integration for OKTIMAS.

llm-course (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlabonne/llm-course

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_COURSE_URL',)
_LLM_COURSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_COURSE_ENDPOINT = _val
        break
_LLM_COURSE_AVAILABLE = bool(_LLM_COURSE_ENDPOINT)
_LLM_COURSE_IMPORT_ERROR = None if _LLM_COURSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm-course adapter"
)


_logger = logging.getLogger("oktimas.llm_course")


def is_llm_course_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_COURSE_AVAILABLE


def llm_course_memory_add(text: str, namespace: str = "llm_course") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-course namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_course_memory_search(query: str, namespace: str = "llm_course", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-course notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_course_get_info() -> dict:
    """Return llm-course integration info for discovery/registry."""
    return {
        "name": "llm-course",
        "repo": "https://github.com/mlabonne/llm-course",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_COURSE_AVAILABLE,
        "load_error": _LLM_COURSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_course_available",
            "llm_course_memory_add",
            "llm_course_memory_search",
        ],
    }


__all__ = [
    "is_llm_course_available",
    "llm_course_memory_add",
    "llm_course_memory_search",
    "llm_course_get_info",
]

if _LLM_COURSE_AVAILABLE:
    _logger.info("llm-course adapter configured")
else:
    _logger.debug("llm-course adapter not configured")
