"""topics/ai-tutor integration for OKTIMAS.

topics/ai-tutor (unverified) [1230] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/topics/ai-tutor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AI_TUTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_TUTOR_ENDPOINT = _val
        break
_AI_TUTOR_AVAILABLE = bool(_AI_TUTOR_ENDPOINT)
_AI_TUTOR_IMPORT_ERROR = None if _AI_TUTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the topics/ai-tutor adapter"
)


_logger = logging.getLogger("oktimas.ai_tutor")


def is_ai_tutor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_TUTOR_AVAILABLE


def ai_tutor_memory_add(text: str, namespace: str = "ai_tutor") -> str:
    """Store a note in the OKTIMAS memory layer under the topics/ai-tutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_tutor_memory_search(query: str, namespace: str = "ai_tutor", k: int = 3) -> list:
    """Search OKTIMAS memory for topics/ai-tutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_tutor_get_info() -> dict:
    """Return topics/ai-tutor integration info for discovery/registry."""
    return {
        "name": "topics/ai-tutor",
        "repo": "https://github.com/topics/ai-tutor",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_TUTOR_AVAILABLE,
        "load_error": _AI_TUTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_tutor_available",
            "ai_tutor_memory_add",
            "ai_tutor_memory_search",
        ],
    }


__all__ = [
    "is_ai_tutor_available",
    "ai_tutor_memory_add",
    "ai_tutor_memory_search",
    "ai_tutor_get_info",
]

if _AI_TUTOR_AVAILABLE:
    _logger.info("topics/ai-tutor adapter configured")
else:
    _logger.debug("topics/ai-tutor adapter not configured")
