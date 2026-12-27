"""duo-ai integration for OKTIMAS.

duo-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VeriGu/DuoAI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DUO_AI_URL',)
_DUO_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DUO_AI_ENDPOINT = _val
        break
_DUO_AI_AVAILABLE = bool(_DUO_AI_ENDPOINT)
_DUO_AI_IMPORT_ERROR = None if _DUO_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the duo-ai adapter"
)


_logger = logging.getLogger("oktimas.duo_ai")


def is_duo_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DUO_AI_AVAILABLE


def duo_ai_memory_add(text: str, namespace: str = "duo_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the duo-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def duo_ai_memory_search(query: str, namespace: str = "duo_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for duo-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def duo_ai_get_info() -> dict:
    """Return duo-ai integration info for discovery/registry."""
    return {
        "name": "duo-ai",
        "repo": "https://github.com/VeriGu/DuoAI",
        "license": "unverified",
        "kind": "adapter",
        "available": _DUO_AI_AVAILABLE,
        "load_error": _DUO_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_duo_ai_available",
            "duo_ai_memory_add",
            "duo_ai_memory_search",
        ],
    }


__all__ = [
    "is_duo_ai_available",
    "duo_ai_memory_add",
    "duo_ai_memory_search",
    "duo_ai_get_info",
]

if _DUO_AI_AVAILABLE:
    _logger.info("duo-ai adapter configured")
else:
    _logger.debug("duo-ai adapter not configured")
