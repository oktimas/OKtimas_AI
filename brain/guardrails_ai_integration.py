"""Guardrails AI integration for OKTIMAS.

Guardrails AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guardrails ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GUARDRAILS_AI_URL',)
_GUARDRAILS_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUARDRAILS_AI_ENDPOINT = _val
        break
_GUARDRAILS_AI_AVAILABLE = bool(_GUARDRAILS_AI_ENDPOINT)
_GUARDRAILS_AI_IMPORT_ERROR = None if _GUARDRAILS_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Guardrails AI adapter"
)


_logger = logging.getLogger("oktimas.guardrails_ai")


def is_guardrails_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUARDRAILS_AI_AVAILABLE


def guardrails_ai_memory_add(text: str, namespace: str = "guardrails_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Guardrails AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def guardrails_ai_memory_search(query: str, namespace: str = "guardrails_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Guardrails AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def guardrails_ai_get_info() -> dict:
    """Return Guardrails AI integration info for discovery/registry."""
    return {
        "name": "Guardrails AI",
        "repo": "https://github.com/guardrails ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUARDRAILS_AI_AVAILABLE,
        "load_error": _GUARDRAILS_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_guardrails_ai_available",
            "guardrails_ai_memory_add",
            "guardrails_ai_memory_search",
        ],
    }


__all__ = [
    "is_guardrails_ai_available",
    "guardrails_ai_memory_add",
    "guardrails_ai_memory_search",
    "guardrails_ai_get_info",
]

if _GUARDRAILS_AI_AVAILABLE:
    _logger.info("Guardrails AI adapter configured")
else:
    _logger.debug("Guardrails AI adapter not configured")
