"""Reia-AI integration for OKTIMAS.

Reia-AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gautam-kumar-7590/reia-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REIA_AI_URL',)
_REIA_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REIA_AI_ENDPOINT = _val
        break
_REIA_AI_AVAILABLE = bool(_REIA_AI_ENDPOINT)
_REIA_AI_IMPORT_ERROR = None if _REIA_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reia-AI adapter"
)


_logger = logging.getLogger("oktimas.reia_ai")


def is_reia_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REIA_AI_AVAILABLE


def reia_ai_memory_add(text: str, namespace: str = "reia_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Reia-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reia_ai_memory_search(query: str, namespace: str = "reia_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Reia-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reia_ai_get_info() -> dict:
    """Return Reia-AI integration info for discovery/registry."""
    return {
        "name": "Reia-AI",
        "repo": "https://github.com/gautam-kumar-7590/reia-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _REIA_AI_AVAILABLE,
        "load_error": _REIA_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reia_ai_available",
            "reia_ai_memory_add",
            "reia_ai_memory_search",
        ],
    }


__all__ = [
    "is_reia_ai_available",
    "reia_ai_memory_add",
    "reia_ai_memory_search",
    "reia_ai_get_info",
]

if _REIA_AI_AVAILABLE:
    _logger.info("Reia-AI adapter configured")
else:
    _logger.debug("Reia-AI adapter not configured")
