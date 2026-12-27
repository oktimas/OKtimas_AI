"""AI-Trader integration for OKTIMAS.

AI-Trader (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/AI-Trader

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_TRADER_URL',)
_AI_TRADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_TRADER_ENDPOINT = _val
        break
_AI_TRADER_AVAILABLE = bool(_AI_TRADER_ENDPOINT)
_AI_TRADER_IMPORT_ERROR = None if _AI_TRADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Trader adapter"
)


_logger = logging.getLogger("oktimas.ai_trader")


def is_ai_trader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_TRADER_AVAILABLE


def ai_trader_memory_add(text: str, namespace: str = "ai_trader") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Trader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_trader_memory_search(query: str, namespace: str = "ai_trader", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Trader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_trader_get_info() -> dict:
    """Return AI-Trader integration info for discovery/registry."""
    return {
        "name": "AI-Trader",
        "repo": "https://github.com/HKUDS/AI-Trader",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_TRADER_AVAILABLE,
        "load_error": _AI_TRADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_trader_available",
            "ai_trader_memory_add",
            "ai_trader_memory_search",
        ],
    }


__all__ = [
    "is_ai_trader_available",
    "ai_trader_memory_add",
    "ai_trader_memory_search",
    "ai_trader_get_info",
]

if _AI_TRADER_AVAILABLE:
    _logger.info("AI-Trader adapter configured")
else:
    _logger.debug("AI-Trader adapter not configured")
