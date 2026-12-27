"""Snapchat AI integration for OKTIMAS.

Snapchat AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snapchat/snapchat-ai-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SNAPCHAT_AI_URL',)
_SNAPCHAT_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SNAPCHAT_AI_ENDPOINT = _val
        break
_SNAPCHAT_AI_AVAILABLE = bool(_SNAPCHAT_AI_ENDPOINT)
_SNAPCHAT_AI_IMPORT_ERROR = None if _SNAPCHAT_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Snapchat AI adapter"
)


_logger = logging.getLogger("oktimas.snapchat_ai")


def is_snapchat_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SNAPCHAT_AI_AVAILABLE


def snapchat_ai_memory_add(text: str, namespace: str = "snapchat_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Snapchat AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snapchat_ai_memory_search(query: str, namespace: str = "snapchat_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Snapchat AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snapchat_ai_get_info() -> dict:
    """Return Snapchat AI integration info for discovery/registry."""
    return {
        "name": "Snapchat AI",
        "repo": "https://github.com/snapchat/snapchat-ai-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SNAPCHAT_AI_AVAILABLE,
        "load_error": _SNAPCHAT_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_snapchat_ai_available",
            "snapchat_ai_memory_add",
            "snapchat_ai_memory_search",
        ],
    }


__all__ = [
    "is_snapchat_ai_available",
    "snapchat_ai_memory_add",
    "snapchat_ai_memory_search",
    "snapchat_ai_get_info",
]

if _SNAPCHAT_AI_AVAILABLE:
    _logger.info("Snapchat AI adapter configured")
else:
    _logger.debug("Snapchat AI adapter not configured")
