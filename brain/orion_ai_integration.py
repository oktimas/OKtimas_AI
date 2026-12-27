"""Orion-AI integration for OKTIMAS.

Orion-AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marieshalini/orion-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORION_AI_URL',)
_ORION_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORION_AI_ENDPOINT = _val
        break
_ORION_AI_AVAILABLE = bool(_ORION_AI_ENDPOINT)
_ORION_AI_IMPORT_ERROR = None if _ORION_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Orion-AI adapter"
)


_logger = logging.getLogger("oktimas.orion_ai")


def is_orion_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORION_AI_AVAILABLE


def orion_ai_memory_add(text: str, namespace: str = "orion_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Orion-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orion_ai_memory_search(query: str, namespace: str = "orion_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Orion-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orion_ai_get_info() -> dict:
    """Return Orion-AI integration info for discovery/registry."""
    return {
        "name": "Orion-AI",
        "repo": "https://github.com/marieshalini/orion-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORION_AI_AVAILABLE,
        "load_error": _ORION_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orion_ai_available",
            "orion_ai_memory_add",
            "orion_ai_memory_search",
        ],
    }


__all__ = [
    "is_orion_ai_available",
    "orion_ai_memory_add",
    "orion_ai_memory_search",
    "orion_ai_get_info",
]

if _ORION_AI_AVAILABLE:
    _logger.info("Orion-AI adapter configured")
else:
    _logger.debug("Orion-AI adapter not configured")
