"""huggingface/agents-course integration for OKTIMAS.

huggingface/agents-course (unverified) [1251] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/agents-course

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTS_COURSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTS_COURSE_ENDPOINT = _val
        break
_AGENTS_COURSE_AVAILABLE = bool(_AGENTS_COURSE_ENDPOINT)
_AGENTS_COURSE_IMPORT_ERROR = None if _AGENTS_COURSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the huggingface/agents-course adapter"
)


_logger = logging.getLogger("oktimas.agents_course")


def is_agents_course_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTS_COURSE_AVAILABLE


def agents_course_memory_add(text: str, namespace: str = "agents_course") -> str:
    """Store a note in the OKTIMAS memory layer under the huggingface/agents-course namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_course_memory_search(query: str, namespace: str = "agents_course", k: int = 3) -> list:
    """Search OKTIMAS memory for huggingface/agents-course notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_course_get_info() -> dict:
    """Return huggingface/agents-course integration info for discovery/registry."""
    return {
        "name": "huggingface/agents-course",
        "repo": "https://github.com/huggingface/agents-course",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTS_COURSE_AVAILABLE,
        "load_error": _AGENTS_COURSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agents_course_available",
            "agents_course_memory_add",
            "agents_course_memory_search",
        ],
    }


__all__ = [
    "is_agents_course_available",
    "agents_course_memory_add",
    "agents_course_memory_search",
    "agents_course_get_info",
]

if _AGENTS_COURSE_AVAILABLE:
    _logger.info("huggingface/agents-course adapter configured")
else:
    _logger.debug("huggingface/agents-course adapter not configured")
