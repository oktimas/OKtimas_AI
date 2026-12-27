"""Lemon AI integration for OKTIMAS.

Lemon AI (unverified) [295] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hexdocom/lemonai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEMON_AI_URL',)
_LEMON_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEMON_AI_ENDPOINT = _val
        break
_LEMON_AI_AVAILABLE = bool(_LEMON_AI_ENDPOINT)
_LEMON_AI_IMPORT_ERROR = None if _LEMON_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lemon AI adapter"
)


_logger = logging.getLogger("oktimas.lemon_ai")


def is_lemon_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEMON_AI_AVAILABLE


def lemon_ai_memory_add(text: str, namespace: str = "lemon_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Lemon AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lemon_ai_memory_search(query: str, namespace: str = "lemon_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Lemon AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lemon_ai_get_info() -> dict:
    """Return Lemon AI integration info for discovery/registry."""
    return {
        "name": "Lemon AI",
        "repo": "https://github.com/hexdocom/lemonai",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEMON_AI_AVAILABLE,
        "load_error": _LEMON_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lemon_ai_available",
            "lemon_ai_memory_add",
            "lemon_ai_memory_search",
        ],
    }


__all__ = [
    "is_lemon_ai_available",
    "lemon_ai_memory_add",
    "lemon_ai_memory_search",
    "lemon_ai_get_info",
]

if _LEMON_AI_AVAILABLE:
    _logger.info("Lemon AI adapter configured")
else:
    _logger.debug("Lemon AI adapter not configured")
