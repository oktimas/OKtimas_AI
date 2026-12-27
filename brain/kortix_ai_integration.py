"""kortix-ai integration for OKTIMAS.

kortix-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snazerros/https-github.com-kortix-ai-suna

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KORTIX_AI_URL',)
_KORTIX_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KORTIX_AI_ENDPOINT = _val
        break
_KORTIX_AI_AVAILABLE = bool(_KORTIX_AI_ENDPOINT)
_KORTIX_AI_IMPORT_ERROR = None if _KORTIX_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kortix-ai adapter"
)


_logger = logging.getLogger("oktimas.kortix_ai")


def is_kortix_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KORTIX_AI_AVAILABLE


def kortix_ai_memory_add(text: str, namespace: str = "kortix_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the kortix-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kortix_ai_memory_search(query: str, namespace: str = "kortix_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for kortix-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kortix_ai_get_info() -> dict:
    """Return kortix-ai integration info for discovery/registry."""
    return {
        "name": "kortix-ai",
        "repo": "https://github.com/snazerros/https-github.com-kortix-ai-suna",
        "license": "unverified",
        "kind": "adapter",
        "available": _KORTIX_AI_AVAILABLE,
        "load_error": _KORTIX_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kortix_ai_available",
            "kortix_ai_memory_add",
            "kortix_ai_memory_search",
        ],
    }


__all__ = [
    "is_kortix_ai_available",
    "kortix_ai_memory_add",
    "kortix_ai_memory_search",
    "kortix_ai_get_info",
]

if _KORTIX_AI_AVAILABLE:
    _logger.info("kortix-ai adapter configured")
else:
    _logger.debug("kortix-ai adapter not configured")
