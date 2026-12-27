"""Executive AI Assistant integration for OKTIMAS.

Executive AI Assistant (unverified) [331] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/executive-ai-assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXECUTIVE_AI_ASSISTANT_URL',)
_EXECUTIVE_AI_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXECUTIVE_AI_ASSISTANT_ENDPOINT = _val
        break
_EXECUTIVE_AI_ASSISTANT_AVAILABLE = bool(_EXECUTIVE_AI_ASSISTANT_ENDPOINT)
_EXECUTIVE_AI_ASSISTANT_IMPORT_ERROR = None if _EXECUTIVE_AI_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Executive AI Assistant adapter"
)


_logger = logging.getLogger("oktimas.executive_ai_assistant")


def is_executive_ai_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXECUTIVE_AI_ASSISTANT_AVAILABLE


def executive_ai_assistant_memory_add(text: str, namespace: str = "executive_ai_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the Executive AI Assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def executive_ai_assistant_memory_search(query: str, namespace: str = "executive_ai_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for Executive AI Assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def executive_ai_assistant_get_info() -> dict:
    """Return Executive AI Assistant integration info for discovery/registry."""
    return {
        "name": "Executive AI Assistant",
        "repo": "https://github.com/langchain-ai/executive-ai-assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXECUTIVE_AI_ASSISTANT_AVAILABLE,
        "load_error": _EXECUTIVE_AI_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_executive_ai_assistant_available",
            "executive_ai_assistant_memory_add",
            "executive_ai_assistant_memory_search",
        ],
    }


__all__ = [
    "is_executive_ai_assistant_available",
    "executive_ai_assistant_memory_add",
    "executive_ai_assistant_memory_search",
    "executive_ai_assistant_get_info",
]

if _EXECUTIVE_AI_ASSISTANT_AVAILABLE:
    _logger.info("Executive AI Assistant adapter configured")
else:
    _logger.debug("Executive AI Assistant adapter not configured")
