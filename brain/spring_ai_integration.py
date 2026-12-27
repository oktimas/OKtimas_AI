"""Spring AI integration for OKTIMAS.

Spring AI (unverified) [290] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spring-projects/spring-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPRING_AI_URL',)
_SPRING_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPRING_AI_ENDPOINT = _val
        break
_SPRING_AI_AVAILABLE = bool(_SPRING_AI_ENDPOINT)
_SPRING_AI_IMPORT_ERROR = None if _SPRING_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spring AI adapter"
)


_logger = logging.getLogger("oktimas.spring_ai")


def is_spring_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPRING_AI_AVAILABLE


def spring_ai_memory_add(text: str, namespace: str = "spring_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Spring AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spring_ai_memory_search(query: str, namespace: str = "spring_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Spring AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spring_ai_get_info() -> dict:
    """Return Spring AI integration info for discovery/registry."""
    return {
        "name": "Spring AI",
        "repo": "https://github.com/spring-projects/spring-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPRING_AI_AVAILABLE,
        "load_error": _SPRING_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spring_ai_available",
            "spring_ai_memory_add",
            "spring_ai_memory_search",
        ],
    }


__all__ = [
    "is_spring_ai_available",
    "spring_ai_memory_add",
    "spring_ai_memory_search",
    "spring_ai_get_info",
]

if _SPRING_AI_AVAILABLE:
    _logger.info("Spring AI adapter configured")
else:
    _logger.debug("Spring AI adapter not configured")
