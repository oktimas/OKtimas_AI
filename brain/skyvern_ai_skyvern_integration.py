"""skyvern integration for OKTIMAS.

skyvern (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/skyvern-ai/skyvern

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKYVERN_AI_SKYVERN_URL',)
_SKYVERN_AI_SKYVERN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKYVERN_AI_SKYVERN_ENDPOINT = _val
        break
_SKYVERN_AI_SKYVERN_AVAILABLE = bool(_SKYVERN_AI_SKYVERN_ENDPOINT)
_SKYVERN_AI_SKYVERN_IMPORT_ERROR = None if _SKYVERN_AI_SKYVERN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skyvern adapter"
)


_logger = logging.getLogger("oktimas.skyvern_ai_skyvern")


def is_skyvern_ai_skyvern_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKYVERN_AI_SKYVERN_AVAILABLE


def skyvern_ai_skyvern_memory_add(text: str, namespace: str = "skyvern_ai_skyvern") -> str:
    """Store a note in the OKTIMAS memory layer under the skyvern namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skyvern_ai_skyvern_memory_search(query: str, namespace: str = "skyvern_ai_skyvern", k: int = 3) -> list:
    """Search OKTIMAS memory for skyvern notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skyvern_ai_skyvern_get_info() -> dict:
    """Return skyvern integration info for discovery/registry."""
    return {
        "name": "skyvern",
        "repo": "https://github.com/skyvern-ai/skyvern",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _SKYVERN_AI_SKYVERN_AVAILABLE,
        "load_error": _SKYVERN_AI_SKYVERN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skyvern_ai_skyvern_available",
            "skyvern_ai_skyvern_memory_add",
            "skyvern_ai_skyvern_memory_search",
        ],
    }


__all__ = [
    "is_skyvern_ai_skyvern_available",
    "skyvern_ai_skyvern_memory_add",
    "skyvern_ai_skyvern_memory_search",
    "skyvern_ai_skyvern_get_info",
]

if _SKYVERN_AI_SKYVERN_AVAILABLE:
    _logger.info("skyvern adapter configured")
else:
    _logger.debug("skyvern adapter not configured")
