"""Orkas integration for OKTIMAS.

Orkas (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/orkas-ai/orkas

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORKAS_AI_ORKAS_URL',)
_ORKAS_AI_ORKAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORKAS_AI_ORKAS_ENDPOINT = _val
        break
_ORKAS_AI_ORKAS_AVAILABLE = bool(_ORKAS_AI_ORKAS_ENDPOINT)
_ORKAS_AI_ORKAS_IMPORT_ERROR = None if _ORKAS_AI_ORKAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Orkas adapter"
)


_logger = logging.getLogger("oktimas.orkas_ai_orkas")


def is_orkas_ai_orkas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORKAS_AI_ORKAS_AVAILABLE


def orkas_ai_orkas_memory_add(text: str, namespace: str = "orkas_ai_orkas") -> str:
    """Store a note in the OKTIMAS memory layer under the Orkas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orkas_ai_orkas_memory_search(query: str, namespace: str = "orkas_ai_orkas", k: int = 3) -> list:
    """Search OKTIMAS memory for Orkas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orkas_ai_orkas_get_info() -> dict:
    """Return Orkas integration info for discovery/registry."""
    return {
        "name": "Orkas",
        "repo": "https://github.com/orkas-ai/orkas",
        "license": "MIT",
        "kind": "adapter",
        "available": _ORKAS_AI_ORKAS_AVAILABLE,
        "load_error": _ORKAS_AI_ORKAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orkas_ai_orkas_available",
            "orkas_ai_orkas_memory_add",
            "orkas_ai_orkas_memory_search",
        ],
    }


__all__ = [
    "is_orkas_ai_orkas_available",
    "orkas_ai_orkas_memory_add",
    "orkas_ai_orkas_memory_search",
    "orkas_ai_orkas_get_info",
]

if _ORKAS_AI_ORKAS_AVAILABLE:
    _logger.info("Orkas adapter configured")
else:
    _logger.debug("Orkas adapter not configured")
