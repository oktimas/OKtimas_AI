"""cheatsheets-ai integration for OKTIMAS.

cheatsheets-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kailashahirwar/cheatsheets-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHEATSHEETS_AI_URL',)
_CHEATSHEETS_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHEATSHEETS_AI_ENDPOINT = _val
        break
_CHEATSHEETS_AI_AVAILABLE = bool(_CHEATSHEETS_AI_ENDPOINT)
_CHEATSHEETS_AI_IMPORT_ERROR = None if _CHEATSHEETS_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cheatsheets-ai adapter"
)


_logger = logging.getLogger("oktimas.cheatsheets_ai")


def is_cheatsheets_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHEATSHEETS_AI_AVAILABLE


def cheatsheets_ai_memory_add(text: str, namespace: str = "cheatsheets_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the cheatsheets-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cheatsheets_ai_memory_search(query: str, namespace: str = "cheatsheets_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for cheatsheets-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cheatsheets_ai_get_info() -> dict:
    """Return cheatsheets-ai integration info for discovery/registry."""
    return {
        "name": "cheatsheets-ai",
        "repo": "https://github.com/kailashahirwar/cheatsheets-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHEATSHEETS_AI_AVAILABLE,
        "load_error": _CHEATSHEETS_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cheatsheets_ai_available",
            "cheatsheets_ai_memory_add",
            "cheatsheets_ai_memory_search",
        ],
    }


__all__ = [
    "is_cheatsheets_ai_available",
    "cheatsheets_ai_memory_add",
    "cheatsheets_ai_memory_search",
    "cheatsheets_ai_get_info",
]

if _CHEATSHEETS_AI_AVAILABLE:
    _logger.info("cheatsheets-ai adapter configured")
else:
    _logger.debug("cheatsheets-ai adapter not configured")
