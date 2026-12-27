"""Hashnode AI integration for OKTIMAS.

Hashnode AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashnode/hashnode-ai-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASHNODE_AI_URL',)
_HASHNODE_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HASHNODE_AI_ENDPOINT = _val
        break
_HASHNODE_AI_AVAILABLE = bool(_HASHNODE_AI_ENDPOINT)
_HASHNODE_AI_IMPORT_ERROR = None if _HASHNODE_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hashnode AI adapter"
)


_logger = logging.getLogger("oktimas.hashnode_ai")


def is_hashnode_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HASHNODE_AI_AVAILABLE


def hashnode_ai_memory_add(text: str, namespace: str = "hashnode_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Hashnode AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hashnode_ai_memory_search(query: str, namespace: str = "hashnode_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Hashnode AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hashnode_ai_get_info() -> dict:
    """Return Hashnode AI integration info for discovery/registry."""
    return {
        "name": "Hashnode AI",
        "repo": "https://github.com/hashnode/hashnode-ai-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _HASHNODE_AI_AVAILABLE,
        "load_error": _HASHNODE_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hashnode_ai_available",
            "hashnode_ai_memory_add",
            "hashnode_ai_memory_search",
        ],
    }


__all__ = [
    "is_hashnode_ai_available",
    "hashnode_ai_memory_add",
    "hashnode_ai_memory_search",
    "hashnode_ai_get_info",
]

if _HASHNODE_AI_AVAILABLE:
    _logger.info("Hashnode AI adapter configured")
else:
    _logger.debug("Hashnode AI adapter not configured")
