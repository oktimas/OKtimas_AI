"""Symbiotic-AI integration for OKTIMAS.

Symbiotic-AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lout33/symbiotic-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYMBIOTIC_AI_URL',)
_SYMBIOTIC_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYMBIOTIC_AI_ENDPOINT = _val
        break
_SYMBIOTIC_AI_AVAILABLE = bool(_SYMBIOTIC_AI_ENDPOINT)
_SYMBIOTIC_AI_IMPORT_ERROR = None if _SYMBIOTIC_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Symbiotic-AI adapter"
)


_logger = logging.getLogger("oktimas.symbiotic_ai")


def is_symbiotic_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYMBIOTIC_AI_AVAILABLE


def symbiotic_ai_memory_add(text: str, namespace: str = "symbiotic_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Symbiotic-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def symbiotic_ai_memory_search(query: str, namespace: str = "symbiotic_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Symbiotic-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def symbiotic_ai_get_info() -> dict:
    """Return Symbiotic-AI integration info for discovery/registry."""
    return {
        "name": "Symbiotic-AI",
        "repo": "https://github.com/lout33/symbiotic-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYMBIOTIC_AI_AVAILABLE,
        "load_error": _SYMBIOTIC_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_symbiotic_ai_available",
            "symbiotic_ai_memory_add",
            "symbiotic_ai_memory_search",
        ],
    }


__all__ = [
    "is_symbiotic_ai_available",
    "symbiotic_ai_memory_add",
    "symbiotic_ai_memory_search",
    "symbiotic_ai_get_info",
]

if _SYMBIOTIC_AI_AVAILABLE:
    _logger.info("Symbiotic-AI adapter configured")
else:
    _logger.debug("Symbiotic-AI adapter not configured")
