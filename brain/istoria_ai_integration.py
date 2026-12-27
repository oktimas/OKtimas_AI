"""Istoria-AI integration for OKTIMAS.

Istoria-AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anaisbetts/istoria-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISTORIA_AI_URL',)
_ISTORIA_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISTORIA_AI_ENDPOINT = _val
        break
_ISTORIA_AI_AVAILABLE = bool(_ISTORIA_AI_ENDPOINT)
_ISTORIA_AI_IMPORT_ERROR = None if _ISTORIA_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Istoria-AI adapter"
)


_logger = logging.getLogger("oktimas.istoria_ai")


def is_istoria_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISTORIA_AI_AVAILABLE


def istoria_ai_memory_add(text: str, namespace: str = "istoria_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Istoria-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def istoria_ai_memory_search(query: str, namespace: str = "istoria_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Istoria-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def istoria_ai_get_info() -> dict:
    """Return Istoria-AI integration info for discovery/registry."""
    return {
        "name": "Istoria-AI",
        "repo": "https://github.com/anaisbetts/istoria-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _ISTORIA_AI_AVAILABLE,
        "load_error": _ISTORIA_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_istoria_ai_available",
            "istoria_ai_memory_add",
            "istoria_ai_memory_search",
        ],
    }


__all__ = [
    "is_istoria_ai_available",
    "istoria_ai_memory_add",
    "istoria_ai_memory_search",
    "istoria_ai_get_info",
]

if _ISTORIA_AI_AVAILABLE:
    _logger.info("Istoria-AI adapter configured")
else:
    _logger.debug("Istoria-AI adapter not configured")
