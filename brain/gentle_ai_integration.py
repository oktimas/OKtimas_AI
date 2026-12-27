"""gentle-ai integration for OKTIMAS.

gentle-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Gentleman-Programming/gentle-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENTLE_AI_URL',)
_GENTLE_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENTLE_AI_ENDPOINT = _val
        break
_GENTLE_AI_AVAILABLE = bool(_GENTLE_AI_ENDPOINT)
_GENTLE_AI_IMPORT_ERROR = None if _GENTLE_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gentle-ai adapter"
)


_logger = logging.getLogger("oktimas.gentle_ai")


def is_gentle_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENTLE_AI_AVAILABLE


def gentle_ai_memory_add(text: str, namespace: str = "gentle_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the gentle-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gentle_ai_memory_search(query: str, namespace: str = "gentle_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for gentle-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gentle_ai_get_info() -> dict:
    """Return gentle-ai integration info for discovery/registry."""
    return {
        "name": "gentle-ai",
        "repo": "https://github.com/Gentleman-Programming/gentle-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENTLE_AI_AVAILABLE,
        "load_error": _GENTLE_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gentle_ai_available",
            "gentle_ai_memory_add",
            "gentle_ai_memory_search",
        ],
    }


__all__ = [
    "is_gentle_ai_available",
    "gentle_ai_memory_add",
    "gentle_ai_memory_search",
    "gentle_ai_get_info",
]

if _GENTLE_AI_AVAILABLE:
    _logger.info("gentle-ai adapter configured")
else:
    _logger.debug("gentle-ai adapter not configured")
