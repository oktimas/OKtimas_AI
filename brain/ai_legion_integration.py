"""ai legion integration for OKTIMAS.

ai legion (MIT) [28] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eumemic/ai-legion

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_LEGION_URL',)
_AI_LEGION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_LEGION_ENDPOINT = _val
        break
_AI_LEGION_AVAILABLE = bool(_AI_LEGION_ENDPOINT)
_AI_LEGION_IMPORT_ERROR = None if _AI_LEGION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai legion adapter"
)


_logger = logging.getLogger("oktimas.ai_legion")


def is_ai_legion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_LEGION_AVAILABLE


def ai_legion_memory_add(text: str, namespace: str = "ai_legion") -> str:
    """Store a note in the OKTIMAS memory layer under the ai legion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_legion_memory_search(query: str, namespace: str = "ai_legion", k: int = 3) -> list:
    """Search OKTIMAS memory for ai legion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_legion_get_info() -> dict:
    """Return ai legion integration info for discovery/registry."""
    return {
        "name": "ai legion",
        "repo": "https://github.com/eumemic/ai-legion",
        "license": "MIT",
        "kind": "adapter",
        "available": _AI_LEGION_AVAILABLE,
        "load_error": _AI_LEGION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_legion_available",
            "ai_legion_memory_add",
            "ai_legion_memory_search",
        ],
    }


__all__ = [
    "is_ai_legion_available",
    "ai_legion_memory_add",
    "ai_legion_memory_search",
    "ai_legion_get_info",
]

if _AI_LEGION_AVAILABLE:
    _logger.info("ai legion adapter configured")
else:
    _logger.debug("ai legion adapter not configured")
