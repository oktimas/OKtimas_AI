"""Ai-Operations-Assistant integration for OKTIMAS.

Ai-Operations-Assistant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pratapsisodiya/Ai-Operations-Assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_OPERATIONS_ASSISTANT_URL',)
_AI_OPERATIONS_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_OPERATIONS_ASSISTANT_ENDPOINT = _val
        break
_AI_OPERATIONS_ASSISTANT_AVAILABLE = bool(_AI_OPERATIONS_ASSISTANT_ENDPOINT)
_AI_OPERATIONS_ASSISTANT_IMPORT_ERROR = None if _AI_OPERATIONS_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ai-Operations-Assistant adapter"
)


_logger = logging.getLogger("oktimas.ai_operations_assistant")


def is_ai_operations_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_OPERATIONS_ASSISTANT_AVAILABLE


def ai_operations_assistant_memory_add(text: str, namespace: str = "ai_operations_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the Ai-Operations-Assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_operations_assistant_memory_search(query: str, namespace: str = "ai_operations_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for Ai-Operations-Assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_operations_assistant_get_info() -> dict:
    """Return Ai-Operations-Assistant integration info for discovery/registry."""
    return {
        "name": "Ai-Operations-Assistant",
        "repo": "https://github.com/pratapsisodiya/Ai-Operations-Assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_OPERATIONS_ASSISTANT_AVAILABLE,
        "load_error": _AI_OPERATIONS_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_operations_assistant_available",
            "ai_operations_assistant_memory_add",
            "ai_operations_assistant_memory_search",
        ],
    }


__all__ = [
    "is_ai_operations_assistant_available",
    "ai_operations_assistant_memory_add",
    "ai_operations_assistant_memory_search",
    "ai_operations_assistant_get_info",
]

if _AI_OPERATIONS_ASSISTANT_AVAILABLE:
    _logger.info("Ai-Operations-Assistant adapter configured")
else:
    _logger.debug("Ai-Operations-Assistant adapter not configured")
