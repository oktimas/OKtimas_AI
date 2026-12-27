"""ai-workforce integration for OKTIMAS.

ai-workforce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/devlar-technologies/ai-workforce

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_WORKFORCE_URL',)
_AI_WORKFORCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_WORKFORCE_ENDPOINT = _val
        break
_AI_WORKFORCE_AVAILABLE = bool(_AI_WORKFORCE_ENDPOINT)
_AI_WORKFORCE_IMPORT_ERROR = None if _AI_WORKFORCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-workforce adapter"
)


_logger = logging.getLogger("oktimas.ai_workforce")


def is_ai_workforce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_WORKFORCE_AVAILABLE


def ai_workforce_memory_add(text: str, namespace: str = "ai_workforce") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-workforce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_workforce_memory_search(query: str, namespace: str = "ai_workforce", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-workforce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_workforce_get_info() -> dict:
    """Return ai-workforce integration info for discovery/registry."""
    return {
        "name": "ai-workforce",
        "repo": "https://github.com/devlar-technologies/ai-workforce",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_WORKFORCE_AVAILABLE,
        "load_error": _AI_WORKFORCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_workforce_available",
            "ai_workforce_memory_add",
            "ai_workforce_memory_search",
        ],
    }


__all__ = [
    "is_ai_workforce_available",
    "ai_workforce_memory_add",
    "ai_workforce_memory_search",
    "ai_workforce_get_info",
]

if _AI_WORKFORCE_AVAILABLE:
    _logger.info("ai-workforce adapter configured")
else:
    _logger.debug("ai-workforce adapter not configured")
